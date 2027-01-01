# Three faults from Codex's playtest of 3.0.8

All on Dark Sun Recompiled at 1920x1080 in the wide view, with the kit on `pr-assets` (`playtest-3-0-8/wide`).

## The combat log in the Crypt (Wake, issue 2077)

Codex's `Crypt.SAV`, Tab and Enter until the log went: lost in 4 of 5 runs. A write to DS:0000 was the sign, since the Loader
knows the data segment by its first bytes. `lift.py --spcheck` in a build of its own named the routine: the piece at image 90C13 of
`target_sides`, called by `plan_of_thing`, dropped its return address (`pop ax`, then `jmp`). The stack was a frame off from there on.
It runs when a script puts a creature into a running fight. With the piece mended, two fights were played to their end, the log whole.

## Kovar (issue 2078) and Lukyan

- **Kovar**: `before-crypt.SAV`, `JUMPS=1`, `startat.py --rav 0x43 15 70`. Not Draxan, free, and so on to "Where are my thanks for freeing
  you?". Both angry replies have their words.
- **Lukyan**: nobody of that name stands in Teaquetzl before he is freed. `gameflags.py 65=1` (the bandits dead), then his talk
  straight from its script: `startat.py 1 1 1 --run 1400010028` (14h, the place 0001h, the script 0028h). Reply 2, "The bandits were
  weaklings.", leads to "Who are you?" and "What are you doing?".

## F6 and A (Dark Sun Recompiled's issue 549)

`dsun --game FOLDER` with the unchanged files, a save beside the villager southeast of Teaquetzl's stall. The switch is the word at DS:11ACh.

| | F6 | A | the villager |
|---|---|---|---|
| Shattered Lands unchanged, map | nothing | switches | kneads on with either |
| Shattered Lands unchanged, the arena's first fight | nothing | switches | |
| with this branch, map | switches | walks | |
| with this branch, the same fight | switches | nothing | |
| Wake with this branch (DS:1437h), map and the Crypt's fight | switches | nothing in the fight | |

With the switch off the party stopped breathing (one picture in 7 seconds, 38 with it on). The film strip under Options in the game menu
is the same switch. A magic weapon's shimmer goes on either way, so compare a part of a figure that has none.

## The Guards in the museum (Wake, Codex's part 3)

`Jcokwasd.SAV`, `startat.py --rav 0x3C 42 27`, then object 54 put down twice: `--run 259100368f018f2b8f1b8f068f00` and `--run
259100368f018f288f1b8f068f00228f129100368f078f00`. They don't attack by themselves: the attack pointer on one starts it. The boxes put down more as the
party moves, five in all, some of them into the running fight. Three rounds to the end, the log whole.

## A pick window left without a pick

The award `--run 217ffe03e8` after a test edit of the class, level and XP. EXIT, then EXIT in YOU HAVE MORE.

- **The species enemy** (Shattered Lands): asked again after a save and a load.
- **Psionic powers** (a psionicist 3 at 8,000 XP, then 4 at 16,000; both games): none learned, and the next level offers its own two alone. In Shattered
  Lands a load brings none back either.
  The unchanged Shattered Lands does the same: the arena's fights won with the XP set a little short of 8,800
  and then 16,500.
