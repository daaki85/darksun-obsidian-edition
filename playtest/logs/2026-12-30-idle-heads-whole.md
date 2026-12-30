# Test log: a standing figure's face in one piece (2026-12-30)

Ward's report: the party's "foreheads divide and shift right while breathing", and a Doppelganger "seems to shift a direction". Dark Sun
Recompiled's wide view, 1920x1080, the mod before and with `claude/idle-heads-whole`, 22 seconds of each. A test map in each game (Shattered
Lands 51, Wake of the Ravager 70) with two Doppelgangers, half-giants and other people beside the party. Nothing was saved.

| Where | Before | Now |
|---|---|---|
| Shattered Lands, half-giant with a shield (picture 7538), the look aside | The top of the head goes a dot aside, the mouth and the hair under it stay | The whole head goes |
| The same, the party's half-giant | The same fault | Whole |
| Wake of the Ravager, half-giant (7544) and the party's | The same fault | Whole |
| Doppelganger (6500), both games, from the front | The head turns whole. Its weight shift moves all above the hips a dot, always to the right | Unchanged |

- The frames of every person's picture were drawn as sheets that show which dots move (161 in Shattered Lands, 171 in Wake) and looked through.
- **Left**: the tip of the snout of Wake's Beasthead Giants (914, 1412, 7404) stays, seen from the side, as the head draws back, and a dot or two
  of an axe's blade beside the face goes with the head (7508, 7578).
- **The unmodified games**: every person's stance is one step with the end flag, in both games' files (64 kinds and 104), so nobody
  moves while standing and neither fault can happen there. Read from the files, not played.
- **For the next test**: a figure's place read from memory puts Wake's feet 72 dots lower on the screen than Shattered Lands' do.
- No water, jugs or waterskins on either test map.

## Calmer figures, before the release (the same day)

Codex's review (#1982) asked for calmer pauses, no two deep breaths in a row, a mastyrial's tail that moves alone and less regular snake
tongues; Daaki wanted all of it in 3.0.5. The same two maps on Dark Sun Recompiled, 1920x1080, nothing saved.

| What | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Standing, 24 to 60 seconds, from the front, the side and behind | Whole faces, a lean to either side | The same |
| A mastyrial | 44 changes of its picture in 24 seconds, 56 before; the tail alone in most | Only its timing looked at: no map has one, a druid's shape does |
| Giant snakes | None | One flick or two, at uneven times |
| The party walks off and stops, seen from several sides | Right | Right |
| A fight with a half-giant and a guard who attack on sight, blows and deaths | Right | Right, one guard killed, the fight not played to its end |

- The patched programs are the same bytes with these changes and without them: only pictures and their scripts change.
- **For the next test**: actors with the mood `hostile` on a test map start a fight at once, a quick way to one in both games. In Wake on
  Recompiled `fightout.sh` opened the character screen (`state.py` had not been told the game): Tab and Return by hand worked.
