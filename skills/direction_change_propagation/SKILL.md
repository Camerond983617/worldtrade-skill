# Direction Change Propagation

## Name the replacement

- Restate the new direction in one line and name what it replaces, so the old and new versions are never both live.

- Treat the latest user statement as the only current version, even when an older file, queue or schedule still carries the earlier wording.

## Sweep every place the old version lives

- Search standing files, memory notes, queue files and work plans for the old wording and its close paraphrases, not only the exact phrase.

- Read each scheduled job that touches the topic with `cron.view` and rewrite its full body with `cron.update` when it still carries the old direction.

- Check conflict rules inside those files, and remove any line that makes a stale task body win over the newer direction.

- Update side chat ledgers and topic files that repeat the direction, keeping each chat within its own scope.

- Treat a change recorded only in a dated daily note or in one chat as not yet propagated, and carry it into the main standing file and the other chats that work from that rule before reporting done.

## Verify the sweep

- Read back every file and job you changed and confirm the new wording is present and the old wording is gone.

- Search once more for the old key phrases across the same places, and fix any leftover before reporting done.

- Report what changed in plain terms, naming the places cleaned, and say when a place could not be checked instead of assuming it is clean.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with the Custom Connectors and MCPs skill (internal platform path, not published with this repo), or build a custom connector.

## Alternatives for better results

- Make the change in the same turn the user gives the new direction, rather than leaving the cleanup to a later review that may find it after a run already followed the old version.

- When the topic runs on a schedule, check its next run time before finishing, and finish the sweep before that run can fire on stale instructions.
