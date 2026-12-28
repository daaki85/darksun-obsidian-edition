# 28 December 2026 · A ranger's species enemy: the window, the choice and the +4

**Under test**: branch `claude/ranger-species-enemy` of both repositories, after 3.0.2's `claude/next-release` and `claude/wake-upper-memory`,
with stand-in pictures in the window until Codex's came (the last plays). DOSBox 0.74 for both games, and Dark Sun Recompiled at 1920x1080. Autosave and quick save were off.

| Where | Game | What was done | What came of it |
|---|---|---|---|
| The map, an older save | both, both programs | loaded with a ranger who had no choice | the window opened about a second after the map; the pick was logged and written on the sheet |
| Creation | Shattered Lands, DOSBox | a ranger, 3 (vermin) picked | nine kinds, the pick on the sheet, then the weapon window |
| Creation, a Seeker | Shattered Lands, DOSBox | opened, before the two windows changed places | four kinds: undead, mind-eaters, slavers, templars |
| Creation, EXIT | Shattered Lands, DOSBox | EXIT, then EXIT in the game's "YOU HAVE MORE" box | no choice on the sheet, and the map asked once |
| Creation | Wake, DOSBox | a ranger, 3 picked | the pick on the sheet, then the weapon window |
| Creation, wide board | Shattered Lands, Recompiled | a ranger of earth | both windows whole, after the mend below |
| Creation, wide board | Wake, Recompiled, Codex's art | a ranger, then a Seeker | the first: nine kinds, then the weapon window; the second: four, once mended (below); EXIT there, a new game, and the map asked the Seeker alone |
| Creation and the map, Codex's art | both, DOSBox | two rangers made in Wake, an older save loaded in Shattered Lands | the window whole; both rangers asked, the weapon window after each |
| DUAL, thief to ranger | Shattered Lands, DOSBox | then an award to level 2 | nothing asked at level 1; the window at level 2, 9 picked |
| DUAL to ranger | Wake, DOSBox | the same, with Gerakis | the same, 7 picked, and the weapon window after it |
| The +4 | both, DOSBox | attacks on the kind picked and on others | `+4 species enemy` in the log and in the roll needed, on the kind alone |
| The choice kept | Shattered Lands, DOSBox | XP for kills and from scripts, levels, DUAL, save, area change, transfer to Wake | kept each time |
| A charmed ranger's defeat | Shattered Lands, DOSBox | the fountain's ambush, Jenna (templars picked) Charmed in memory, on side 2 at 1 hit point; her companions struck her down, once with all four up and once with one fallen | nobody's experience changed, her choice kept. The same with `enemy_kept_from_kill` left out: the game's award ran (the others' +4 rewritten) and paid 0, since it takes the low 16 bits of the share |
| A charmed ranger's defeat | Wake, DOSBox | Tyr's four thieves, Gerakis made a ranger and Controlled in memory (side 7), the same | the same. With the low bits in use as well (41800FA0h, as proficiencies may one day): **1,000 experience each without the patch**, nothing with it |
| The switch off in a fight | both, DOSBox | the ranger under Computer Control against its kind (in Shattered Lands the Arena Guards made half-giants in memory), the switch on, off and on, 70 to 75 seconds each | the +4 went and came back with the switch, in the log and in the roll needed (Gerakis: 3+, 7+, 3+). Shattered Lands: 23 attacks with it, 20 without, 27 with |
| Music | both, both programs | recorded before, during and after the window | plays on throughout |

**Found and mended**

- The weapon window after a pick showed the creatures' pictures: both windows used the same button ids. The species window has its own, from 0x8E0.
- The weapon window, the bigger one, stood out behind the species window. The species window now opens first.
- An empty place in the party was asked too, and given a line in the log ("creature 1's species enemy"), since its sheet reads as the first member's.
  `without` and `Asking.look` ask `in_party`.
- On the wide creation board a hole showed at the window's edge, where a black pixel of it lay over a black letter of the board and was taken for a
  cut corner. Recompiled now shows the window as a whole rectangle.
- The second ranger made in Wake was not asked and had the first one's species enemy: a new member's sheet keeps what the last one made had at +4.
  `ED_FRESH_T` clears it now, as Shattered Lands' `CR_WEAPONS` does.
- With Codex's art in Shattered Lands the first line of text stayed as a faint shadow behind the next one: the helper wipes with black (254), and the
  stone was dark grey (208). The stone is 254 in the packed art now, as in the weapon window. Wake's matched already.
- On Recompiled with no dice log attached (`ravload_recomp.sh` alone) the helper's rules are all off, and no weapon window opens: not a bug.

**Learned**

- A member charmed in memory alone stands still at its turn: the game's charm also gives it to the computer (bit 20h of the creature's +21h in
  Shattered Lands, +18h in Wake).
- The switch was read from a file by a copy of the Loader's `dicelog` command, which sets `species.on` as the Options tab's box does; the box itself wasn't clicked.

Water: none new.
