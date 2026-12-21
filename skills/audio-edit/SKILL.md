# Audio Edit（视频音频后期）

来源：按 X 帖 @cy666cy666 2026-12-04 推荐、AgentArea 上 Wanfeng1028 的 audio-edit skill 的公开说明整理（MIT），2026-12-18 蔡头批准安装。本技能只是一套本机 FFmpeg 命令配方，不运行任何第三方代码、不需要 API Key、不需要 GPU。

## 干什么
给已经有配音的视频做音频后期，只动音频、画面原样复制（-c:v copy），输出 AAC：
- 音量标准化：loudnorm 到 -16 LUFS / -1.5 dBTP（短视频平台常用响度）
- 人声压缩：acompressor 让口播音量更稳
- 降噪：afftdn 去背景噪音和电流声
- 加背景音乐并自动避让：sidechaincompress，人声出现时音乐自动压低（ducking）

## 常用命令

### 1. 只做响度标准化（最常用）
```bash
ffmpeg -i in.mp4 -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k out.mp4
```

### 2. 标准化 + 轻降噪 + 压缩（口播片默认配方）
```bash
ffmpeg -i in.mp4 -c:v copy -af afftdn=nf=-25,acompressor=threshold=-18dB:ratio=3:attack=20:release=200,loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k out.mp4
```

### 3. 加背景音乐并自动压低（ducking）
```bash
ffmpeg -i in.mp4 -i music.mp3 -filter_complex "[1:a]volume=0.35[mus];[0:a][mus]sidechaincompress=threshold=0.02:ratio=8:attack=50:release=400[duck];[0:a][duck]amix=inputs=2:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[out]" -map 0:v -map "[out]" -c:v copy -c:a aac -b:a 192k out.mp4
```

### 4. 查音量（处理前后各查一次，用数据说话）
```bash
ffmpeg -i in.mp4 -af volumedetect -f null /dev/null
```

## 使用规矩
- 处理前先 volumedetect 查一遍，处理后再查一遍，两个数都报给蔡头，不凭感觉说「好了」。
- 原文件永远保留，输出写新文件名（加 _audioedit 后缀），不覆盖原片。
- 降噪 afftdn 力度保守，口播发闷或变形就退回只做第 1 条配方。
- 与语言无关，中文口播同样适用。
