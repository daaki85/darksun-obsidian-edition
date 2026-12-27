# Notaku's later hides and Generoe's patch in Wake of the Ravager (2026-12-27)

Branch `claude/wake-quest-repeats`, on `codex/quest-repairs` b230819fe. The day's playtests found three faults: Notaku's
first deal came again, his talk closed after each hide offer (from the hide repair itself), and Generoe's patch paid at
every dig. DOSBox, the Loader's copies of a clean game, `ravload.sh`.

| Step | Seen |
|---|---|
| A playtest's save, both first deals done, two air hides. **I have the skin of an air drake.**, No | "Be sure to come back if you change your mind.", then his replies |
| The same reply, Yes | "Thank you again, for all your efforts on my behalf.", then his replies with the hide's gone. No first deal |
| Number 86 set to 32 (no deal done), one fire hide and two air hides. Fire: No, then Yes | The replies come back; then the first deal, 30,000 XP, the fire hide's reply gone |
| Air: Yes | The first deal, 30,000 XP, both hides gone, the replies back |
| Region 41h, stone pick used on the patch | "JohnBoy uncovers what must be Generoe's buried treasure.", 5,000 XP each, the hole drawn |
| The pick on the hole again | "You dig and dig, but find nothing.", no XP |

Not played: a save made after the dig (flag 598 is in it, as the game always set it), and the recompiled program.
The hides and the pick were given with `ravsetitem.py`.

**Lessons.** Notaku wasn't drawn at his booth in this save in DOSBox, at any hour or after a jump, though the game's list
had him. His talk ran from a jump: `startat.py --rav 0x32 22 62 --run 1400010096` (call GPL 150 from 1). With a talk
already open `startat.py` says the leader did not step, and its trigger runs the talk at the next step.
`ravclock.py +N` goes forward to the hour N, not by N hours.
