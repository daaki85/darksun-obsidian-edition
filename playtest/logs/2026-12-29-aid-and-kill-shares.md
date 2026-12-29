# Aid's end and the experience for a kill, both games (2026-12-29)

For 3.0.4, branch `claude/aid-and-kill-shares`. Dark Sun Recompiled at 1920x1080, both games lifted anew with this branch's helpers and
program patches. The members' states, sides and hit points were set in memory and the foes made to miss; nothing was saved.

| Game | What was played | What came |
|---|---|---|
| Shattered Lands (`fountain-user`, a fight at the fountain) | Ester takes their own Aid at 25/25 | 30/25, Extra Hitpoints and Blessed for 4 rounds |
| | Four rounds passed with G | "Ester's 5 extra HP from Aid are gone, now 25/25 HP", then both effects end |
| | Lex kills the Templar (1,400) with Jenna Out Cold and Seneca on the foes' side | 350 for each of the four (a class of two halves it, and the 10% bonus comes on top) |
| | Ester kills a Guard (1,000) with Jenna dead | A third for each of the three, nothing for Jenna |
| | A Templar made to be worth 90,000, two members dead, Jenna Out Cold | 45,000 for Lex and for Jenna, who wakes as the fight ends and gains her three levels then |
| Wake of the Ravager (Tyr's soldiers' house, four new members of 7th level) | Deestan takes their own Aid at 41/41 | 45/41, 6 rounds |
| | Six rounds passed | "Deestan's 4 extra HP from Aid are gone, now 41/41 HP" |
| | A Draxan (4,000) killed with Halton Out Cold and T'Jun on the foes' side | 1,000 for each of the four |
| | A Draxan made to be worth 125,000, Deestan dead | 41,666 for each of the three |

**Only tested, not played** (`obsidian-edition/tests/test_aid_and_kills.py`, the games' own code in an emulated CPU): Aid beside Vampiric
Touch or a second Aid, Aid's end on somebody hurt meanwhile, Aid taken off before its time, and that a script's award is shared as before.

**Learned:**

- Wake: somebody indoors behind a wall can't be attacked from the street (the barred pointer). For a quick fight in Tyr:
  `startat.py --rav 0x32 94 8` puts the party among the Draxans; then the crossed swords on the nearest.
- A caster hit this round has every spell crossed out: pass the round and open USE first thing in the next.
- Aid's icon is put on a portrait in the USE window, in both games; a click on the map drops it.

## The joined build of 3.0.4, on Dark Sun Recompiled

The mod at 52bd95c65, both helpers lifted anew, nothing saved in the kit's saves.

- **Shattered Lands** (`legcrusher-fountain-user`): Cermak put Out Cold (status 3, -2 hit points) in memory before the last blow. Legcrusher's
  death paid him 275, the same as Gerakis.
- **Wake** (`ravager-aurumvorax`): Oberhan's key opened the door, the Aurumvorax fell in one round, and its 9,000 went to all four: 2,250
  each before the bonuses, a third of it for Ar'Anda's three classes and half for Thy'rokh's two.
