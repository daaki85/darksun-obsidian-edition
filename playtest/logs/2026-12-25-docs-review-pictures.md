# 2026-12-25: five of the docs' pictures taken again, and the game menu's places

DOSBox 0.74 at 320x240, Shattered Lands, the docs review's branch (`claude/docs-review-2026-12-25`, on the release branch's
`7d4440c4f`), `buildcheck.py` right but for the Isles' and Draj's lines. Memory edits and jumps, nothing saved.

| Picture | What was wrong | Seen now |
|---|---|---|
| `leftover-well.png` (PEOPLE) | The words from before #1466's rewrite | Degula's Tear dropped in Cedrilte's well: "The gem flashes as it falls. Water roars up out of the rock and washes the carcass away!"; a villager: "The stink's gone from our well! Was that you? I'm going to drink until my belly hurts!" |
| `creation-weapons.png` (WEAPON-SPECS) | The great axe, lotulis and darts had their icons from before the redraw | Today's icons, the picture otherwise the same |
| The area editor's `talk.png`, `lights.png` and `nightfall.png` (AREA-EDITOR) | "Free 4 of 70" on the bar of saved numbers | "Free 13 of 68" with one number used: 14 are free for a new map |

The editor's three need no game: [the script](files/2026-12-25-docs-review-editor-pictures.py) takes them from the editor itself.

Every other picture of the player's pages was opened against its caption in the same review. The recipes are in
[RESEARCH-PICTURES.md](../RESEARCH-PICTURES.md#retakes-of-2026-12-25).

## Learned

- **Cedrilte near (108,57)**: a jump there sets off the wyverns' attack on the village. `fightout.sh` ends it, then "Goodbye." and N.
- **After that attack the villagers walk about**, the well among their ways: put the eye up when one stands beside it, and he can be
  talked to there.
- `startat.py 31 --run HEX` wants the map's square first (`a region number needs COL ROW`).
- `kitbegin.sh` takes about 75 s.

Water: the well in Cedrilte (31, at 82,83), clean once the gem is in it, as [ROUTE.md](../ROUTE.md#water-for-resting-an-idea-for-later) has it.

## The game menu's places, both games (23:50 UTC)

The research pages still clicked on the game's own small menu, so its places were tried on the new one: `ravload.sh
ravager-after-ambush` and `loadsave.sh pens-after-arena`, the release's helpers (DSCLOG e3e96303, DSCLOG2 184a9cd1), no memory edit.

| Step | Seen |
|---|---|
| Escape, Saves (240,48) | LOAD/SAVE GAME, with LOAD, SAVE and RESTART at x 145, y 92, 104 and 117, in both games |
| SAVE (145,105) (Wake of the Ravager) | the SAVE list; Escape from it goes back to the map |
| Escape, Options (240,67) | the preferences, in both; in the sequel the first bar is MESSAGE DELAY (arrows at 123,73 and 218,73). One Escape closes them and the menu |
| Escape, Area map (165,105) (Wake of the Ravager) | the area map |
| F3 (Wake of the Ravager) | EXIT: SAVE GAME? with SAVE, QUIT and CANCEL at y 92, 104 and 116 |
| F5 with the menu up (Wake of the Ravager) | "SOUND EFFECTS ON": the game's own key |
| F5 on the bare map, the dice log attached | "Quick save", on the QUICK page's first slot |

`ravdice.py` wants a number of seconds (`ravdice.py 1500`): with none it ends at once. No water seen: no new area was played.
