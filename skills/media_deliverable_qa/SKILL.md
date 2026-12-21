# Media Deliverable QA

## Lock the references before generating

- Name the locked references for the piece before any generation starts, covering the face, the voice, the approved design and the real product photo that apply.

- Do not generate a continuation, a redo or a new segment without its locked face and voice references attached, since a regenerated segment drifts on its own.

- Extract reference frames from the approved earlier version when that version is the standard, and anchor later segments to those frames rather than to memory of them.

- Work from an approved two dimensional design with front and side views before building a 3D model, and get colours approved on a small proof before rendering the full piece.

- Size the piece from its content before generating, counting the script at a comfortable speaking pace and letting the duration follow that count instead of forcing the script into a fixed length.

## Check by eye and ear, not by numbers

- Open the finished frames and the cover with `muse.read` and compare them against the references side by side before delivery.

- Compare concrete features one by one, such as face shape, hairstyle and colour, jewellery, clothing, product shape and product colour.

- Check colour on its own pass against the reference, since a correct shape can still render in the wrong colour.

- Listen to the delivered voice against the locked voice sample where listening is possible, and treat a pitch measurement only as supporting evidence.

- State plainly when a check rests on a measurement rather than on hearing, so the user knows which part still needs their own spot check.

- Treat resolution, duration, pitch figures, part counts and geometry checks such as watertightness as supporting evidence only, and never report them as proof that a piece looks or sounds right.

## Fail and redo the segment

- Write down every flaw you find yourself before delivery, and hold the piece when you can name one.

- Fail the whole segment when any part of it mismatches its reference, and redo only that segment with the locked references attached.

- Keep approved segments untouched during a redo, and recheck the joins, the voice and the timing where redone and kept segments meet.

- Judge a cover by its layout as well as its image, checking for heavy frames, large colour blocks, cramped type and unclear hierarchy against the approved cover style.

- Stop after repeated identical server errors from a generation service, keep the takes that already passed, and report what is missing rather than resubmitting the same request in a loop.

## Present the result

- Deliver the finished piece, its cover and its copy together, and name the checks you actually performed and what each one found.

- Name any remaining flaw or unverified part in the delivery message instead of reporting only the checks that passed.

- Leave a piece clearly marked as not final when a segment still mismatches, so it is never mistaken for a finished version.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with the Custom Connectors and MCPs skill (internal platform path, not published with this repo), or build a custom connector.

## Alternatives for better results

- Build a small reference sheet from the approved version, with close frames of the face, hair, jewellery and clothing, when a series will be regenerated many times.

- View the finished cover and opening frame at the small size the audience first sees them, since weak hierarchy and wrong colours show there before they show at full size.
