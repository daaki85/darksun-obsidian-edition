# The Tarrasque's death on Recompiled and in DOSBox (2027-01-01)

Codex's save at the west gate of the last battle (`pr-assets`, `playtest-3-0-8/`), for
[Recompiled issue 547](https://github.com/daaki85/darksun-recompiled/issues/547). The enemies were lowered to 1 HP in
memory, so nothing was saved after it.

| Build | Seen |
| --- | --- |
| Released 3.0.8 on Recompiled 0.3.8 | Durny's club kills the Tarrasque: `no function at EE000` in the log, then "Stack overflow!" and the program closes. No backstab needed: every death does it |
| The same with only Recompiled's pull request 554 | The death scene plays, 107,000 experience is paid and the fight is won in three rounds. Aravinda talks, the four artifacts go on the statues, 690,000 experience, the ending film and the credits |
| Released 3.0.8 in DOSBox | The Tarrasque dies and the fight goes on. About 7 of the death scene's 33 pictures can be seen |
| With the patches `scene_wait` and `tarr_pictures`, in DOSBox | All of the scene: each picture stays for 0.2 to 0.23 s, then the roar with the shaking screen, the burst, the head, the eye and the red fade |

- **The cause**: the patch `tarr_facing` (`dsloader/ravager.py`) wrote `and bl, 7` over the `cmp bx, 7` and `ja` in front of a
  jump table. Recompiled's builder read a table's length only from such a compare, so it never made the table's branches.
  A patch over a switch's bounds check is right in DOSBox and can still stop Recompiled. Its build scripts now fail on a switch they can't
  read (`find_funcs.py --every-switch`).
- **The death scene's pace**: Daaki saw in the film that it "doesn't seem to play properly". RESOURCE.GFF's pictures 11012 to 11014 have 15, 13 and 5 frames, each
  followed by the game's `delay(400)`, and that is over in about 15 ms ([why](../../obsidian-edition/dos/rav_scene_wait.asm)). To film it, start the film before the fight and leave it on:
  two deaths came between two films.
- **The opening**: after the gate, press Space through the film and the Lord Warrior's words until DS:0DABh stays 1. It comes back to 2 between lines.
- **The Tarrasque's side is 9**, not the 7 of the others, so `ravfight.py fight` passes it by. A copy that counts both sides attacked it.
- **The statues**: stand at (92, 23) for the ruby, (101, 23) for the hammer, (102, 29) for the cup and (92, 29) for the lyre.
  The artifacts came from a memory edit, four pack items turned into objects 30000 to 30003.
- **The ending waits for the walk arrow**: with the look pointer up the game is paused and the film never starts.
- No water seen that ROUTE.md doesn't have.

Not played: the fight at the enemies' full hit points.
