# 2026-12-22: Laussa hears the news, and the Isles war band in the last battle

Under test: the tribe village's (`grey-isles/areas/sl/tribe-village.json`) questions for Laussa (GPL 78), her cold
shoulder (a hook before 281) and the war band in the last battle (hooks before 2647 and 5032 of GPL 62), branch
`claude/isles-laussa-last-battle` on top of the area builder's tools (PR 1285). A game of its own beside the shared one:
work folder `/tmp/playtest2`, display `:56`, DOSBox copied as `dblau` (with `SDL_VIDEO_X11_WMCLASS=dosbox`), the staged
layouts copied into the worktree's `areas/sl/` for the play only. Save `selling-junk-celgor`, autosave and quick save off,
never saved. Memory edits: words 164, 172, 178, 189 and 65, flags 270 and 333, word 49, the foes' and the war band's HP.

## Laussa in area 10

- `startat.py 0x0A 85 22` met a scorpion (Mastyrial) twice in the area: fightout.sh, then the level-up windows.
- Laussa wanders the whole area fast. To talk: `pointer.py look` (she stops), `whereis.py Laussa`, `teleport.py` the
  party beside her, a click on her figure, then the lips. The first click on the lips gave the stats line each time;
  Continue (30,157) and the lips a pixel off worked.
- Word 164 at 128 (Pens freed): "The young of your tribe are free." above "Who are you?". Her answer, then the menu
  without it and with her other lines (word 172 bit 3 set). Pictures 1 and 2.
- Word 178 at 16 (Dirssa unmasked) set during the talk: after "Let's change the subject." the Kivssan line was there,
  and her answer set bit 4. Pictures 3 and 4.
- Word 164 at 384 (Kept the secret too): the hush line; her answer closed the talk with no "May you always find prey."
  (bit 5 set). Pictures 5 and 6.
- Talked again: "Laussa turns her back on you." under the emblem, and no talk. Picture 7.

## Laussa's menus with Ssovan

Faked in area 10: word 65 at 3 opens the talk of her second visit in the salt flats ("Our paths seem intertwined.") with
our three lines above "How is the tribe doing?" (picture 8); the young line gave Ssovan's answer (picture 9). **That
menu loops in area 10**: its way out sets local 32 only outside area 10 (GPL 78 at 7214), so "I must journey on." comes
back to the menu for ever. The stock game never has her there at word 65 = 3; restart the game after such a test.
Area 34 has no Laussa until her talk with flag 333 set moves her.

## The last battle

- `gameflags.py 270=1 n49=1 n189=4096`, then `startat.py 0x0A 85 22` from the pens: "Ssurrans burst from the dunes,
  gray with silt! Two of them hack their way to your side." then "'The Isles tribe remembers you, unscaled ones. Today
  we hunt with you!'" (pictures 10 and 11), then the game's "Before you can reach the commander...". Two ssurrans at
  (88, 20) and (89, 21) (picture 12). They took turns, and the guards shot at them.
- First run: fightout.sh's `hp.py 1` put them at 1 HP, both died, and the party fell to the templars.
- Second run: `hp.py 1`, `foeset.py 18 hp=200` and `38 hp=200` for the two, then `KEEP_HP=1 HEAL=1 fightout.sh`. A
  psionicist's Psionic Blast (137) still killed one. **The party was paid XP for him** ("for Ssurran 270"): a kill by
  a foe of a creature on the party's side counts for the party. Not looked into: the stock allies may do the same.
- The fight won, word 49 went to 2 and the one left stood at (85, 22) beside the party at (85, 20) for Kraxis' speech
  and Wyrmias, and took his turn in that fight (picture 13).

## Stopping

`stop_game` from env.sh needs the kit's own `$0`; sourced in a typed shell it looked for `/bin/session.py`. Killed the
dice log and `dblau` by their pid files instead.

Water: none seen in area 10.
