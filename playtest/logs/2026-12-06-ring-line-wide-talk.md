# The arena prisoner's ring line on Recompiled's wide view (2026-12-06)

Under test: Daaki's recording (Recompiled, wide view): searching the arena's Tied-up Prisoner's body showed
"There is nothing on the body." yet gave the Ring of Protection +1 and 50 XP. Thread "Fix the dead body that
says it holds nothing"; fix in recompiled #112.

- Save `arena-celgor-user` (DOSBox). The prisoner (thing 43) stands at (728, 376) in the arena pit; a walk in
  starts the bouts: `arenawaves.sh` fights them, then `route.py 728 424`. Dawdling in the arena brings another
  fight ("Since you will not leave, you must fight!"; "If you don't want to return to the pens...") after a
  minute or two: be quick, or fight it with `fightout.sh`.
- Talk: the look pointer on him, then the Look box's first button. Tied: "I'm Gerakis / Should I untie you? /
  Where can I get water? / I'll free you! / Goodbye". "I'll free you!": "You cut him from his bonds.", and he
  becomes the Delirious Man (thing 234), lying at the same place; his talk alternates "Help me please!" and
  "Uuunh.... I'm so thirsty". The body-search line comes only after he dies (script 5 at 08F6h, "His body falls
  to the ground lifelessly.", reached from the menu at 0318h, "I'll untie you! / You're not worth letting loose").
- DOSBox: `swapline.py "Help me" "SWAPPED TEXT TEST"` then the talk: the window showed the swapped line, the
  helper's swap_seq went to 1 and the Loader gave the ring ("Gerakis takes the Ring of Protection +1..."). The
  swap works in DOSBox.
- Cause on Recompiled: the wide talk box's text event (lift.py event 2) ran before the routine's prologue, where
  the mod's INT 63h (PROBE_TEXT) does the swap, so it read the script's pointer. Fixed: event 13 after the INT.
- Recompiled (fixed build, ds1o made with `tools/build_game.py ds1o --mod-dos`; needs `git submodule update
  --init` first, else "No module named decode16"): `swapline.py "If you don't want" "SWAPPED LINE..."` right
  after the load; the Announcer's line came up swapped in the wide talk box.
- Water: nothing new (the arena).
