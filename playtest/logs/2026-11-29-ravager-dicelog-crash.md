# 2026-11-29: Wake of the Ravager's ambush dying with the dice log attached

**Under test:** branch `claude/ravager-dicelog-crash`, made from `obsidian-edition` (b1927b8f). The kit sweep
(logs/2026-11-28-kits-both-games.md) found the sequel's opening Draxan ambush closing the game in round 3-5 with
the Loader's dice log attached ("Stack overflow!", "Illegal Storage"), and running to its end without it.

**Set-up:** a fresh container: `setup_game.sh`, `setup_ravager.sh`. This session held the DOSBox lock throughout.
The sequel was started as the Loader starts it (`RAV_LOADER=1 RAV_NOEXIT=1 ravstart.sh`) with a fresh roster of four
7th-level characters, START GAME, the talk clicked through (3, then Return four times). The party's turns were
played by `ravfight.py fight 900` (each attacks the nearest foe), and the dice log was `ravdice.py --numbers 3000`
with `RAV_NO_SAVES=1`. A scratch watcher read DOSBox every 2 s and stopped at the first of these:
- GONE: DOSBox's pid ended.
- SIG MOVED: the Borland signature at the data segment's DS:4 changed.
- CLOCK STOPPED: the BIOS clock at 0:46Ch didn't move for 10 s.
- TIMEOUT: 15 minutes passed.

Nothing was saved.

## Runs

| Run | Dice log | What happened |
|---|---|---|
| Computer Control, dice log | all | Froze in round 2. The whole data segment was copied 31 bytes down. |
| Computer Control, dice log | all | Hung in round 3: the clock stopped and the hourglass stayed up. |
| Computer Control, rules off | all | DOSBox died: "Illegal GRP4 Call 3". |
| ravfight, no dice log | none | Ran to its end (the party lost). |
| ravfight, dice log | all | CLOCK STOPPED in round 3, at Terrannus's turn. |
| ravfight, no pass steps, rules off | labels only (`_float`) | Terrannus's map record was overwritten with garbage. |
| ravfight, labels step dropped | hover labels only | SIG MOVED after 42 s. |
| ravfight, every step dropped, no floats | nothing written | Ran 8 rounds clean to the timeout. |
| **fixed helper** | all | **Ran 8 rounds clean to the timeout. 23 misses were labelled, and no fault.** |
| **fixed helper, again** | all | **Ran 7 rounds to the fight's own end (YOUR PARTY HAS BEEN DEFEATED). No fault.** |

A label in a slot is what sets the helper's timer drawing it: `probe_tick`, then `label_stamp`, then `label_put`.
Since 2026-11-28 (54abad2e, "Room in both helpers"), `label_put` and `lp_vrow` have worked the label's edge out in
EAX and ECX. `label_stamp` kept only their low halves (PUSHA), and the game does fixed-point sums in those
registers: `movsx eax,si`, then `imul eax,[bp-0Ah]`, then `sar eax,8` (sequel 20C8Fh-20CB2h). A tick between two
of those lost the high word, and with it a length or a place, so the game wrote over memory. In the run on the
first fixed helper (the FAR_NEAR fix alone), the data segment's start and DSCLOG2's own header at CA1B0h were
overwritten by game records and code bytes.

## The fix

- **Both helpers:** `label_stamp` saves and restores all 32 bits (PUSHAD and POPAD). Shattered Lands' DSCLOG had
  the same code from the same commit, and the game does the same kind of sums.
- **DSCLOG2:** FAR_NEAR, the tail's way into a near routine, has one call word for all its callers, and the
  timer's `label_stamp` uses it too. It now sets the word with one XCHG and gives back the word it found
  afterwards. Before, a tick between the word's setting and the call sent the interrupted call to `label_put`.
  Shattered Lands' TAIL_GO keeps its target on the stack, so it never had this.
- **Not changed:** the CLI around DSCLOG2's label pass. It was tried out and was not the fault.
- **Test:** `tests/test_label_tick.py` checks both of these.

## Shattered Lands

`fountain-user`'s ambush: the speech was clicked away (Return six times), then `PT_NO_EDIT=1 fightout.sh` was run
with the dice log attached. The fight ran 17 rounds with no fault, to YOUR PARTY HAS BEEN DEFEATED. The foes were left at their full hit points, and the dice log has 73 miss lines, each one labelled. Before this fix, no Shattered Lands crash had been seen, but its game does the same sums, so the same fault could have happened there.

## The recompiled program

Both helpers changed, so darksun-recompiled needs new entry lists for their new md5s (ds1o and ds2o). This was
handed to the recompiled play-test thread. The recompiled program lifts PUSHAD as it is, so the fix applies there
once it is relifted.

## Water

No new area.
