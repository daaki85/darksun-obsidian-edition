# A charmed companion as the last foe, and an archer that never ended its turn

**Under test**: branches `claude/charm-ends-with-fight` and `claude/archer-keeps-turn` beside `obsidian-edition` (a468b74bb), both
games in DOSBox 0.74. Memory edits throughout, nothing saved over. The scripts are in
[files/2026-12-26-charmed-last-foe](files/2026-12-26-charmed-last-foe/README.md).

## Why

The last play-through before 2.22.0 saw the judge's fight go on with nobody left but Cenna, whom the judge had charmed: hidden, not
picked by Tab, and at 0 hit points by a memory edit she still held the fight up. Could a player get stuck there?

## What the game does

The judge's Domination lasts 5 rounds in the game, whether he lives or not. In the book it needs its caster's upkeep every round, so it
ends when he falls. The game's test for whether a fight goes on (594DFh) looks for anybody on the foes' side near a member and in
sight, and a charmed member stands on that side.

| Game, build | The party | What happened |
|---|---|---|
| Shattered Lands, before | Only ends its turns once the judge and his guards are dead | Cromwell stayed charmed for 5 rounds; then "Charmed ends" and the fight was over by itself, 7 rounds |
| Shattered Lands, before | Computer Control | The party hit Cromwell round after round and **killed him**, then the fight was over |
| Shattered Lands, after | Computer Control, Finster charmed | Over as the turn ended, 4 seconds after the last guard fell; the charm off, everybody alive ([picture](img/2026-12-26-charmed-over.png)) |
| Shattered Lands, after, the judge left alive | Computer Control; Finster under a charm without an end (put on in memory), then Balthbeorn and Cenna dominated by the judge himself | The fight went on, Cromwell alone against them all. The judge killed: over in a second, every charm off, the endless one too |
| Wake, before | The street's four Draxans dead, Terrannus under Controlled (put on in memory as a foe's power leaves it) | Ar'Anda's turn came round against Terrannus alone ([picture](img/2026-12-26-charmed-wake-before.png)) |
| Wake, after | The same | Over as the turn ended, Terrannus back on the party's side ([picture](img/2026-12-26-charmed-wake-over.png)) |
| Wake, after, one Draxan left alive | Gerakis under Controlled | The fight went on; it was over once the Draxan was dead too |

So nobody could be stuck for good with Domination, but five rounds against one's own companion, or a companion killed by Computer
Control, is no way to win. A charm with no end (Charm Person) would have gone on until one of them fell. **Tab never picks a party
member**, charmed or not (`rings.enemies` leaves the four out), hidden or not. It no longer matters: none is ever the last foe.

## The archer that never ended its turn (both games)

Found while playing the above: under Computer Control, Cromwell's turn stood still in round 7 with Move 0, for as long as the game
ran. The map's loop went on, so did the dice (thousands of rolls, "too fast to record").

`emu.py` ran the stopped game's own memory in an emulated processor, from the computer's turn (5786Dh): it chose the bow, asked for an
attack (58019h), and the attack ended at its first test, at our `AMMO_OKAY`. He had made two of his three shots and had one arrow
left. The game cuts a round's shots to the arrows left, whatever was shot before (5899Ah), so with two made and one left it makes no
more. Our `AMMO_TURN` then kept the turn, as for a member played by hand. The mend of
[2026-12-23](2026-12-23-fight-freezes.md) looked only for an empty quiver. With the last arrow taken away in memory the fight went on
at once. Under Computer Control the game's own way now stands whatever the quiver holds.

| Game | Setting | Before | After |
|---|---|---|---|
| Shattered Lands | `tofight.sh 2` (Ester, two arrows), `cc_archer.py 2 0 150`, `passuntil.sh 2` | One arrow shot, then her turn's bytes flapping with Move 0 to the end of the watch, two minutes on | One arrow shot, the turn passed |
| Wake | `ravager-after-ambush`, the thieves' fight, Gerakis with a bow and two arrows, `cc_archer_rav.py` | One arrow shot, then his turn for the rest of the watch, 180 s, Move 0, one arrow left | One arrow shot, the round spent, the turn passed |

### The shot lost after a kill ([issue #1686](https://github.com/daaki85/darksun-obsidian-edition/issues/1686))

Codex saw what the mend above left: the turn passed, but with the first target dead the round's second arrow stayed in the quiver. The
game's cut itself was the fault, and `AMMO_CAP` now cuts to the shots made **plus** the arrows left, for everybody. Played with
Shapeshift's helpers (f9ea21778), two shots and two arrows:

| Game | Setting | Before (1c3b341cb) | After |
|---|---|---|---|
| Shattered Lands | As above, every foe at 1 hit point (`foehp.py 1`) | A guard fell, the next was chosen, no shot at him; the turn passed | Two guards fell to two arrows; the turn passed |
| Shattered Lands | Every foe at 50 | One arrow shot | Both arrows at the Templar; the turn passed |
| Shattered Lands | By hand, one arrow (`tofight.sh 1`, `pointer.py attack`, a click on the Templar's body) | | One shot, "Out of arrows", and her turn stays |
| Wake | As above, every foe at 1 hit point (`foehp_rav.py 1`) | | Two thieves fell to two arrows; next round, the quiver empty, he struck by hand and the turn passed |
| Wake | Foes as they are | One arrow shot | Both arrows; the turn passed |

Not played: three shots with two made and one arrow left (an emulated test has it), Haste, and foes who shoot.

This is likely the time Computer Control "once stood still" in [the judge's court](2026-12-25-judges-court.md).

## Learned

- A patch written into the running game wasn't acted on: Shattered Lands runs on the dynamic core here ([known](../RESEARCH-CODE.md)). A
  change to its data was. Wake's `core=auto` took a patch put in and out in the middle of a fight.
- **A stopped game can be run on in Unicorn** from a copy of its first 1.1 MB, with its interrupts carried to their handlers. It goes as
  far as the first overlay fetched from XMS.
- The judge often strikes instead of using a power: 900 hit points keep him up until he does.
