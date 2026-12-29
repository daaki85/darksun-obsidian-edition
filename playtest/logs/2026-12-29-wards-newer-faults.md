# ElWardoLoco's newer faults, mended and played (2026-12-29)

For 3.0.4, branch `claude/wards-newer-wake-faults`. DOSBox, throwaway copies of the game folders, never saved after a test edit.
`tests/test_ravwardfaults.py` runs the same code of both games, mended and not, in an emulated CPU.

| Fault | What was done | What came |
|---|---|---|
| A refused purchase (Shattered Lands, `selling-junk-celgor`, `openshop.sh`) | The leather cloak, 24$, bought; then the limit of a list's things (79: `cmp di,4Fh`, 215A7h) made 0 in memory, and a click on the next | Bought: SOLD!, 85$ -> 61$. Refused: the money stays |
| The same in Wake (`ravager-after-ambush`, Notaku; the limit at 24EA7h) | Refused first, then bought | Refused: 5,000 stays. Bought: SOLD!, 5,000 -> 4,700 |
| The Clouds' mounds (`ravager-roost`, `startat.py --rav 0x42 14 89`, two steps up) | Walked to two of them | Both seen on the way, both burst, a Beasthead Giant out of each and the fight ([the burst](img/2026-12-29-wake-mounds-burst.png)) |
| Strength of One | The effect (63h) put on Ar'Anda in memory in the Draxans' fight | Her STR 18 -> 24, the party's best (Gerakis's) |
| A foe's Prayer | The effect (48h) put on two members with a Draxan as its caster, and on Gerakis with a member as its caster | The log: -1 for the two, +1 for him |
| The end of a hold | 6Fh, 41h and 42h on a member and 6Eh on a Draxan, twice, for two pairs; an effect on another creature last in the list; the first Draxan killed | That pair's four effects went, and nothing else: the other pair, the prayers and the last effect stayed |

**Not played:** the hold with Rybochka itself; the script's saving throw and the fight's going on, which only the tests cover.

**Learned:**

- With a list's limit at 0 the shelf itself is made wrong too: put 4Fh back and open the shop again before trying a purchase that should work.
- An effect's row holds no time that can be set for a test: its end is an event of its own. Kill its caster to see it end.
- In the Clouds, square (7, 94) is in the cloud and the party can't walk from it.
