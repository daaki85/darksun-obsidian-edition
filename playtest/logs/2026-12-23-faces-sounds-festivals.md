# 2026-12-23: faces, sounds, a search's boxes and the festival test

Under test: `areaeditmedia.py`, `areasounds.py`, `search_fields` and `if festival` (branch `claude/editor-small-gaps`). One
small map a game: a speaker with a chosen face and one line for Dessalia, one for any festival, one for other days,
and a locked chest. Reached with `startat.py 17 91 28` and `startat.py --rav 64 41 35`.

- **Shattered Lands**, save `pens-after-arena`: "It is an ordinary day." from the start, "It is Dessalia." after
  `festivalday.py sl 2`, "It is some festival." after `festivalday.py sl 4`. Portrait 89 shown. The chest: "It is locked."
- **Wake of the Ravager**, save `ravager-roost`: the same three lines, with portrait 38, and the chest the same.
- **Found and fixed**: in the sequel the chest's words came under the last speaker's face. `areastory` cleared it
  (54h 0) in Shattered Lands only. Played again: the emblem shows for the chest and for a message in a talk.
- In the sequel the line for ordinary days came on a festival until a dice log ran: `ravload.sh` starts none.
  `ravdice.py 800` does it, and sets the festival's number.
- Of the Look box's signs the sequel's leftmost (the mouth) talks. On a chest the third uses it.
- Not played: the thief's and the key's XP (played before with the Grey Isles' maps, which use the same keys).
- Water: none seen.
