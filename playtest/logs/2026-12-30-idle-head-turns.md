# Head turns of standing figures (2026-12-30)

Branch `claude/idle-head-turns`, both games on a Dark Sun Recompiled built from its
`claude/release-0-3-5` with this branch's mod. Not played on DOSBox: standing figures move on
Recompiled only.

| Check | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Game starts and people move | yes | yes |
| A crowd of varied heads on a test map, filmed for 30 seconds: heads turn with the smaller step between | yes (987, 384, 2123, 676, 424) | yes (2454, 7408, 2435, 7402, 7454, 7544, 7406, 2417) |
| A fight, frames read for 35 seconds: head turns begun | none (140 other standing frames) | none (the thri-kreen's frames are laid out in another way; its two looks, frames 30 and 31, never came) |
| A click to walk in the middle of a turn: first walking frame | within 0.02 seconds (party's half-giant) | at once: the first frame read after the click is a walking one (party's figure 25) |

All 265 turned pictures were looked through on sheets too.

**Learned**

- `IN_COMBAT` stays up after a save is loaded, so it can't tell whether a fight is on. The fight's
  state at +19h can (Shattered Lands DS:-BD80h, Wake DS:-BD00h).
- An actor with the mood "hostile" on a test map begins a fight as the map opens, and "peaceful"
  makes a crowd to film.
- A round under way when a fight begins plays to its end, under two seconds.

**The eyes stayed behind** (Daaki, the same evening, from the first films)

- Cause: the turn to the second side was the first one mirrored, which put the eyes of some faces back where they had been; and the
  rows of some faces went 0, 1 or 2 columns in one turn. Now every dot of a face goes equally far, a column a step, and a dot of light keeps its side.
- Played and filmed again in both games with the same crowd, after all 265 were looked through again. The fight and the walk were not
  played again: only the pictures changed.

**Beards and chins stayed behind** (Daaki, later the same evening, of Wake's old man with the white hood, picture 2435)

- Cause: a head shape ended at the shoulders, and what hangs lower between them stayed on the chest: the beards, and the chin or the
  mouth of 24 of the 35 shapes. They go with the head now (`c` and `beards` in `facing.json`).
- Filmed in both games: Shattered Lands' 2123, 493 and 7580 (twice, with a sword and a staff), Wake's 2435, 3960, 2473 and 2423. The
  longest beard (5066) was looked at in its pictures alone. All 265 were looked through again.
- Release 3.0.5, without the head turns: the old man's beard goes whole with his head. Of the longest beard the last four rows stay when
  he looks aside, by one dot, as in 3.0.4.
