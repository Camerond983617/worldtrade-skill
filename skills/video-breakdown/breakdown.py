#!/usr/bin/env python3
"""video-breakdown — snow 自写的拆片工具（简化实用版）。

把一个视频拆成：镜头列表 + 每镜关键帧 + 拼图联系表 + 音频/静音信息。
纯 Python 标准库 + subprocess 调本机 ffmpeg/ffprobe，不联网、不装任何包。

用法:
    python3 breakdown.py 输入.mp4 -o 输出目录 [--threshold 0.35]

产出（写进输出目录）:
    breakdown.json   机器可读的完整拆片数据
    breakdown.md     给人看的分镜表
    shots/shotNN.jpg 每个镜头一张关键帧（取镜头中点）
    storyboard.jpg   全部关键帧拼成的联系表（带编号）
"""

import argparse
import json
import math
import os
import re
import subprocess
import sys

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def run(cmd):
    """跑一条命令，返回 (returncode, stdout, stderr)。"""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       text=True)
    return p.returncode, p.stdout, p.stderr


def probe(path):
    """ffprobe 取时长/分辨率/帧率/有无音轨。"""
    rc, out, _ = run(["ffprobe", "-v", "quiet", "-print_format", "json",
                      "-show_format", "-show_streams", path])
    if rc != 0:
        raise RuntimeError("ffprobe 读不了这个文件")
    info = json.loads(out)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"),
                 None)
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"),
                 None)
    if video is None:
        raise RuntimeError("文件里没有视频流")
    duration = float(info["format"].get("duration") or video.get("duration")
                     or 0)
    fps_raw = video.get("avg_frame_rate") or "0/1"
    num, _, den = fps_raw.partition("/")
    fps = float(num) / float(den) if float(den or 0) else 0.0
    return {
        "duration": round(duration, 3),
        "width": video.get("width"),
        "height": video.get("height"),
        "fps": round(fps, 3),
        "has_audio": audio is not None,
        "audio_codec": audio.get("codec_name") if audio else None,
    }


def detect_cuts(path, threshold, duration):
    """ffmpeg 场景检测，返回切点时间列表（秒）。检测不到就返回空列表。"""
    vf = "select='gt(scene\\,{})',showinfo".format(threshold)
    _, _, err = run(["ffmpeg", "-v", "info", "-i", path, "-an",
                     "-filter:v", vf, "-f", "null", "-"])
    cuts = []
    for m in re.finditer(r"pts_time:\s*([0-9]+(?:\.[0-9]+)?)", err):
        t = float(m.group(1))
        if 0.05 < t < duration - 0.05:
            cuts.append(round(t, 3))
    cuts = sorted(set(cuts))
    # 合并相距 <0.3 秒的切点，避免同一转场被重复计
    merged = []
    for t in cuts:
        if not merged or t - merged[-1] >= 0.3:
            merged.append(t)
    return merged


def volume_info(path):
    """volumedetect 出平均/峰值音量(dB)，无音轨返回 None 值。"""
    _, _, err = run(["ffmpeg", "-v", "info", "-i", path,
                     "-af", "volumedetect", "-f", "null", "-"])
    mean = re.search(r"mean_volume:\s*(-?[0-9.]+|-inf) dB", err)
    peak = re.search(r"max_volume:\s*(-?[0-9.]+|-inf) dB", err)
    def val(m):
        if not m:
            return None
        return None if m.group(1) == "-inf" else float(m.group(1))
    return {"mean_db": val(mean), "max_db": val(peak)}


def silence_segments(path, noise="-35dB", min_dur=0.6):
    """silencedetect 列静音段，返回 [{start, end, duration}]。"""
    _, _, err = run(["ffmpeg", "-v", "info", "-i", path, "-vn",
                     "-af", "silencedetect=noise={}:d={}".format(noise,
                                                                 min_dur),
                     "-f", "null", "-"])
    starts = [float(x) for x in
              re.findall(r"silence_start:\s*([0-9.]+)", err)]
    ends = re.findall(
        r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", err)
    segs = []
    for i, (end, dur) in enumerate(ends):
        start = starts[i] if i < len(starts) else round(float(end) - float(dur), 3)
        segs.append({"start": round(float(start), 3),
                     "end": round(float(end), 3),
                     "duration": round(float(dur), 3)})
    return segs


def extract_frame(path, t, out_file):
    rc, _, _ = run(["ffmpeg", "-v", "error", "-y", "-ss", "{:.3f}".format(t),
                    "-i", path, "-frames:v", "1", "-q:v", "3", out_file])
    return rc == 0 and os.path.exists(out_file)


def make_storyboard(shots_dir, count, out_file):
    """把 shots/shot%02d.jpg 先逐张缩放+烧编号，再用 tile 拼成联系表。"""
    labeled = os.path.join(os.path.dirname(out_file), ".labeled")
    os.makedirs(labeled, exist_ok=True)
    use_text = os.path.exists(FONT)
    for i in range(1, count + 1):
        src = os.path.join(shots_dir, "shot{:02d}.jpg".format(i))
        dst = os.path.join(labeled, "shot{:02d}.jpg".format(i))
        vf = "scale=320:-2"
        if use_text:
            vf += (",drawtext=fontfile={}:text='{:02d}':x=8:y=8:fontsize=30"
                   ":fontcolor=white:box=1:boxcolor=black@0.6").format(FONT, i)
        rc, _, _ = run(["ffmpeg", "-v", "error", "-y", "-i", src,
                        "-vf", vf, "-q:v", "3", dst])
        if rc != 0:  # 编号失败就退回只缩放
            run(["ffmpeg", "-v", "error", "-y", "-i", src,
                 "-vf", "scale=320:-2", "-q:v", "3", dst])
    cols = math.ceil(math.sqrt(count))
    rows = math.ceil(count / cols)
    pattern = os.path.join(labeled, "shot%02d.jpg")
    rc, _, _ = run(["ffmpeg", "-v", "error", "-y", "-i", pattern,
                    "-filter_complex",
                    "tile={}x{}:padding=4:margin=4".format(cols, rows),
                    "-frames:v", "1", "-q:v", "3", out_file])
    return rc == 0 and os.path.exists(out_file)


def fmt(t):
    m, s = divmod(t, 60)
    return "{:02d}:{:05.2f}".format(int(m), s)


def main():
    ap = argparse.ArgumentParser(description="拆片：镜头/关键帧/音频/静音")
    ap.add_argument("input", help="输入视频文件")
    ap.add_argument("-o", "--out", required=True, help="输出目录")
    ap.add_argument("--threshold", type=float, default=0.35,
                    help="场景检测阈值 0-1，越小切得越细（默认 0.35）")
    ap.add_argument("--silence-noise", default="-35dB",
                    help="静音判定门限（默认 -35dB）")
    ap.add_argument("--silence-dur", type=float, default=0.6,
                    help="静音最短时长秒（默认 0.6）")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        print("找不到输入文件: {}".format(args.input), file=sys.stderr)
        return 1
    os.makedirs(args.out, exist_ok=True)
    shots_dir = os.path.join(args.out, "shots")
    os.makedirs(shots_dir, exist_ok=True)

    meta = probe(args.input)
    duration = meta["duration"]

    cuts = detect_cuts(args.input, args.threshold, duration)
    bounds = [0.0] + cuts + [duration]
    shots = []
    for i in range(len(bounds) - 1):
        start, end = bounds[i], bounds[i + 1]
        mid = round((start + end) / 2, 3)
        frame_name = "shot{:02d}.jpg".format(i + 1)
        ok = extract_frame(args.input, mid,
                           os.path.join(shots_dir, frame_name))
        shots.append({"index": i + 1,
                      "start": round(start, 3),
                      "end": round(end, 3),
                      "duration": round(end - start, 3),
                      "keyframe": "shots/" + frame_name if ok else None})

    if meta["has_audio"]:
        vol = volume_info(args.input)
        sil = silence_segments(args.input, args.silence_noise,
                               args.silence_dur)
    else:
        vol = {"mean_db": None, "max_db": None}
        sil = []

    storyboard_ok = make_storyboard(
        shots_dir, len(shots), os.path.join(args.out, "storyboard.jpg"))

    data = {
        "input": os.path.abspath(args.input),
        "duration": duration,
        "width": meta["width"],
        "height": meta["height"],
        "fps": meta["fps"],
        "scene_threshold": args.threshold,
        "shots": shots,
        "audio": {
            "has_audio": meta["has_audio"],
            "codec": meta["audio_codec"],
            "mean_volume_db": vol["mean_db"],
            "max_volume_db": vol["max_db"],
            "silence_segments": sil,
        },
        "storyboard": "storyboard.jpg" if storyboard_ok else None,
    }
    with open(os.path.join(args.out, "breakdown.json"), "w",
              encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    lines = [
        "# 分镜表 — {}".format(os.path.basename(args.input)),
        "",
        "- 总时长：{:.2f}s｜分辨率：{}x{}｜帧率：{} fps｜镜头数：{}".format(
            duration, meta["width"], meta["height"], meta["fps"],
            len(shots)),
        "- 音频：{}".format(
            "有（{}，平均 {} dB，峰值 {} dB，静音段 {} 段）".format(
                meta["audio_codec"], vol["mean_db"], vol["max_db"],
                len(sil)) if meta["has_audio"] else "无音轨"),
        "",
        "| 镜头 | 起 | 止 | 时长 | 关键帧 |",
        "|---|---|---|---|---|",
    ]
    for s in shots:
        lines.append("| {} | {} | {} | {:.2f}s | {} |".format(
            s["index"], fmt(s["start"]), fmt(s["end"]), s["duration"],
            s["keyframe"] or "（抽帧失败）"))
    if sil:
        lines += ["", "## 静音段", ""]
        for g in sil:
            lines.append("- {} → {}（{:.2f}s）".format(
                fmt(g["start"]), fmt(g["end"]), g["duration"]))
    lines += ["", "联系表：storyboard.jpg", ""]
    with open(os.path.join(args.out, "breakdown.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("拆完：{} 个镜头，产出在 {}".format(len(shots), args.out))
    for s in shots:
        print("  #{:02d} {} -> {} ({:.2f}s)".format(
            s["index"], fmt(s["start"]), fmt(s["end"]), s["duration"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
