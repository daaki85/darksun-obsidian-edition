# The Grey Isles' award lines with a level-up due (2026-12-23)

Under test: PR 1378 (the lone "Goodbye." taken off four talk lines that give experience), alone and with the
click-wait PR 1380 merged on top (a local merge; CHANGELOG conflict only). Save `temple-saved`, DOSBox, autosave
and quick save off. Each line reached by `startat.py` and its flags set with `gameflags.py`; a level-up made due by
`sheetedit.py 0 level1=4` (Cromwell's Preserver level one under his XP). Memory edits only; nothing saved.

| Line | Flags | Where |
|---|---|---|
| Matriarch's signet ("A year, and it was not him...") | `n178=8` (Patriarch unmasked) | `startat.py 24 87 49`, she is 3 squares north |
| Shaman's relic ("That thing wore our chief's face...") | `n178=16` (Dirssa unmasked), set before arriving | `startat.py 16 83 48` |
| Kivssan ("Show my tribe what it is...") | `n189=1` (Met the Druid) and `gameclock.py +22` BEFORE `startat.py 16 44 28` | answers 1, 1, 1, 1 |
| Old Watcher ("With giants!...") | `n152=8 n175=64` (Stone stirred, Met the brother) | `startat.py 22 91 67`, answers 1, 1 |

## What was seen

- **Base (obsidian-edition, "Goodbye." still there)**, signet line: the line and "The party gains 4,000 experience
  points!" share one box under the narration icon and wait for a click; then the level-up (dice log: "Cromwell gains a
  level") and the "Goodbye." menu. The words were not lost here: the award's own message waits. What the change
  tidies is the empty "Goodbye." step.
  ![before](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/ec0c5fd579fee0acdd6042a0bf8fec2055b61bb3/pr-isles-xp-lines/before-signet.png)
- **1378 alone**: the same box and wait, then the talk ends with no menu; CHOOSE A SPELL after the click.
- **1378 with 1380**, all four lines: the line alone with the speaker's portrait, a click, the narration ("The party
  gains ..."), a click, then CHOOSE A SPELL. Nothing wiped.
  ![signet](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/ec0c5fd579fee0acdd6042a0bf8fec2055b61bb3/pr-isles-xp-lines/after-signet.png)
  ![relic](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/ec0c5fd579fee0acdd6042a0bf8fec2055b61bb3/pr-isles-xp-lines/after-relic.png)
  ![Kivssan](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/ec0c5fd579fee0acdd6042a0bf8fec2055b61bb3/pr-isles-xp-lines/after-kivssan.png)
  ![Watcher](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/ec0c5fd579fee0acdd6042a0bf8fec2055b61bb3/pr-isles-xp-lines/after-watcher.png)

## Learned

- The look box's first icon gives the stats line first: Continue (20,157), then the talk opens.
- Kivssan appears only when the village is entered at night with Met the Druid set; set both, then `startat.py`.
- The shaman's sight trigger starts her talk on arrival: set her flags before `startat.py`.
- A `startat.py` from the Far Sands' rock at (100,42) stranded the party ("did not step"); reload the save.

No water found that wasn't already noted (Tsalaxa outpost, the village, the tunnel).
