# The review's smaller faults (2026-12-27)

Under test: branch `claude/review-small-faults` of both repositories against `claude/next-patch` (mod e002e0e1c), each built into a
program of its own, 1920x1080, both running side by side on two displays with their own work folders.

- **A follower beside the leader**. *Wake of the Ravager* (`ravager-fayina`): one of the people in Fayina's house told to follow. Before, its
  standing movement ran on 52 times a second and it flickered; after, 1.6 times, as the others. *Shattered Lands* (`pens-after-arena`):
  a slave of the pens. Before, he stood frozen; after, he moves as the others do.
- **RESTART, then START GAME** (*Shattered Lands*, from the pens). Before: 209 picture slots taken at the start of the arena, 279 a
  little later, the picture memory's sum down from 60,000 to about 4,900, and the first fight drawn without its fighters, then without
  walls. After: about 10 slots, the sum stays 60,000, all drawn. Wake lets its pictures go itself (read in its code, not played).
- **The king's scroll with the creation screen round it**. Two natural tries didn't bring it. With a creation window (3011) left on the
  game's list by hand, before showed it and after the scroll stood alone. Wake's wide creation screen still opens and shows its picks.
- **Show FPS and F12** (Wake, six starts): F12 turned it off with the box ticked, and it stayed off at the next start; the box clicked
  again brought it back. The other way round too. A plain `DS_FPS=0` goes before all.
- **Not played**: the quick save's place in the list, F9's window shut at once, the own maps 186 and 187, the items file in small
  letters and the Windows folder have tests only. The F9 fault was one of the Loader's timing, read in the code.

Learned: [pictures after RESTART and a follower made by hand](../RESEARCH-PICTURES.md#pictures-the-picture-store-and-memory). F12
goes to a program started plainly with its window named to `xdotool key --window`. `start_recomp.sh` doesn't end another game's
program (Wake's) in the same work folder: end that by its pid first.
