# Kurzak's door: each leaf counted on its own (2026-12-22)

Codex's #1365: the Loader's repair of the pens' barred doorway (`dsloader/kurzakdoor.py`) counted the
door's two leaves together, so two open records of one leaf passed for both. Save:
`doorway-blocked-user`, in DOSBox (Shattered Lands).

- **The repair as shipped, with the fix**: loaded with the dice log on, "Kurzak's door: open, but its
  doorway was barred on the map; opened", then "Legcrusher! Get gladiators!"; square 99,34 is 0.
- **One leaf missing, the other twice** (a memory edit: the object number of map thing 96 or 225 set to the
  other leaf's; the dice log off; the old and the new check polled side by side, the old one's writes caught
  and not made). A fresh load for each:

  | Missing | Old check | New check |
  |---|---|---|
  | 2145 | repairs at 10 game seconds | nothing in 14 game seconds, square still 192 |
  | 2146 | repairs at 10 game seconds | nothing in 14 game seconds, square still 192 |

- **Both leaves back** (the numbers restored): the new check opens the square after its 10 game seconds.
- Kurzak's "Legcrusher! Get gladiators!" comes about 17 game seconds after the load and its box stops the
  game's clock: a check that counts game time needs `dismiss.sh` first, or a fresh load.

No save after the memory edits. Water: none new.
