# The map editor tutorial's tools

The film of 2027-01-01, its Scripts chapters made again the same day for the simpler editor (the [log](../../logs/2027-01-01-map-editor-tutorial.md)): a village with a quest made in the
editor, then played. The scripts work in `/tmp/film` and use a scratch copy of `obsidian-edition` in `/tmp/mod`.

| Tool | What it does |
| --- | --- |
| `clips.py NAME` | One chapter in the editor, step by step, with its captions. Each starts from the map the one before left. |
| `film.py`, `drv.py` | What the chapters are made of: a pointer that glides, clicks, typing, captions, close-ups and speed marks. |
| `go.sh NAME`, `filmall.sh NAME ...` | Run a chapter (fast, or filmed with `FILM=1`), and film several in turn. |
| `game.sh`, `scene.sh`, `fight.sh`, `loot.sh`, `play.py`, `lips.py` | The finished map played and filmed on Recompiled at 1920x1080. |
| `compose.py clip\|card NAME ...` | A chapter with its caption strip, and its title card. It takes out the waits: the picture stands still no longer than the caption needs to be read. |
| `scenes.py open\|blankwalk\|play\|end` | The shots from the game with their captions, the title and the end card. |
| `join.sh OUT CRF`, `join_music.py` | The whole film with the games' music, in four parts at once. CRF 39.3 keeps 10.5 minutes under 20 MB. |
| `pace.py NAME ...` | How long each caption stays and how many letters a second that asks for. Keep it under 14. |
| `blank.sh load\|start\|walk` | The map begun with Start blank, walked on Recompiled. |
| `dry-well.json` | The map itself: put it in `areas/sl/` to play it. Never leave it there for a commit. |

To move the map's chest (object 1564), change its place in both lists of the map's file, `objects` and `actors`. Changed in one only,
the map is left out of the game without a word from `start_recomp.sh`, and the jump to it ends the game: print `areas.LEFT_OUT` (2027-01-01).
