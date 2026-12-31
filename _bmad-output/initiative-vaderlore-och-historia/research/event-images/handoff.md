# Event images (story 6.5): handoff, 2026-12-30

Goal: freely available pictures (paintings, sketches, photos) on the event pages,
with links to the source, e.g. Wikimedia Commons.

Branch `story/6-5-event-images` (worktree `.claude/worktrees/story-6-4`). Local only:
push and merge only when the owner asks. No reviewer agents. Scripts read the data.

## Decided by the owner ("proceed", 2026-12-30)
- A script finds candidates and licences (Commons API).
- The owner picks each picture from a gallery page; the first suggestion is preselected.
- Claude writes Swedish caption and alt text, for chosen pictures only.
- Resized copies go into the site, with creator, licence and a link under each.
- Zanzibar 1872: the Illustrated London News sketch (1 June 1872) from
  https://www.pdavis.nl/Storm.htm, or the same picture on Commons if it is there.

## Where it stands
1. `uv run --with httpx python tools/event-images/candidates.py <this folder>`
   writes `candidates.json` and `pick.html`. It saves after every event, so run it
   again to continue a stopped run. Wikimedia rate-limits it.
2. Send `pick.html` to the owner. The answer is `event:choice` pairs (0 = no picture),
   numbered as in the page (events in date order, as in `candidates.json`).
3. Then: download, show on the event pages (`src/vaderlore/site.py`), model the
   picture in the graph, add tests.

## Update 13:15
`candidates.json` and `pick.html` are done and sent to the owner (84 events). No candidate
for 15: 8, 13, 16, 17, 19, 20, 22, 27, 29, 42, 45, 48, 61, 76, 77. Search these by other
words (mostly older Swedish events). Then wait for the owner's choices.

The push of 6.4 to `main` (run 52805714370) was still waiting for a GitHub runner at
13:15: check `gh run list` and then https://vader.vejdemo.se/.

## Update: pictures added
The owner chose (`choices.txt`); 75 pictures are on the event pages (`captions.json`,
`src/vaderlore/eventimg/`, `graph/images/events.ttl`). No picture for events 13, 17, 27, 29,
31, 42, 61, 76, 84 (numbering of `pick.html`). Pushed, merged and live on 2026-12-31, with captions smaller and in italics.

Later on 2026-12-31: six more pictures (81 in all). No picture for events 27, 31 and 76 (27 and 76 by owner decision).
