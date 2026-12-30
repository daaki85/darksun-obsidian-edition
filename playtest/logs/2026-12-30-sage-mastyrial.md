# Algernon's goodbye and list, a mastyrial's healing (issues 1947, 1948, 1949)

2026-12-30, Dark Sun Recompiled's `claude/release-0-3-5` (a5c465a) built from this branch's helper, wide view 1920x1080, Shattered Lands. The saves
are the ones Codex sent with the 3.0.5 playtest (pr-assets, `playtest-3-0-4/reports`): Algernon.SAV and Sting.SAV.

| What | Seen |
|---|---|
| Algernon.SAV (the gifts already given), Weapons or Armor, Swords | The list says **Swiftbite**, then Bloodwrath. Asked about, the sword's story comes |
| None for now | "I hope that helps. Well, I've helped you all I can. I should be leaving. If you need any more help, find me." Nothing more, and the talk is over |
| The first meeting again (flag 728 set to 0 with `gameflags.py`) | He introduces himself, and after "Wait here until I return" he gives the wand and then the gem, as before |
| Sting.SAV, the mastyrial at 20/60, T'Sharr saves against its sting | "Mastyrial regenerates 3 HP, now 23/60 HP" and "... now 26/60 HP", in the combat log and the dice log |

Pictures: pr-assets, `sage-mastyrial-hadra`.

Not played: Wake of the Ravager. Nothing there heals by itself as the mastyrials do; that no healing is put down to a poison there is
in the tests (`test_a_poison_heals_nobody`). The other six names on the list are checked against the game's own table of names (`GameNamesTests`).

## Learned

- **He calls himself Algernon** in the game. Our pages said Alagorn, and the code's modules still do.
- Algernon.SAV: the sage stands at the right edge of the view. Push the pointer to the edge for a moment to bring him in, then look at him with the
  eye. The Look box opens lower or higher from one time to the next: find the red lips before the click.
- Sting.SAV: two walks straight south meet the mastyrial. Q and END TURN pass a turn. A wound written into its creature record (its first word)
  saves the rounds of hitting it.
- The mod's helper and the build of Recompiled must match, or the program says "The mod doesn't match": check its log's first lines after a start.
