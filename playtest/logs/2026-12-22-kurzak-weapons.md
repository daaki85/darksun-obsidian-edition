# 2026-12-22: Kurzak sells weapons

`claude/kurzak-broken-weapons` in Shattered Lands, DOSBox (stock engine, 320x240), from `pens-kurzak-door`. The weapons
were broken in memory by `breakitem.py`, which writes what the game's own break writes; none broke in a fight here. Kurzak
isn't in Wake of the Ravager.

| What | Seen |
|---|---|
| A broken weapon carried, Kurzak not bribed | no new reply |
| Bribed (100 ceramic pieces), in the same talk | "My weapon broke. I need a new one." above Goodbye ([pictures](img/2026-12-22-kurzak-weapons/sale.png)) |
| A bone long sword at 90 | 90 paid, the sword in the pack, the broken one gone, the reply gone |
| The broken weapon with another member (Cilla's hand) | offered; the speaker gets the new one, Cilla's broken one goes |
| Haggle lost (great sword at 300) | "I see you don't want it badly enough.", the reply gone; back at the next talk |
| Haggle won | "45 ceramic it is! You drive a hard bargain.", 45 paid |
| Two broken weapons | one goes a sale, the reply stays for the other |
| A gythka, a pick (one material each) | straight to the price, 40 |
| "Something else.", an obsidian lotulis | 60 paid |
| "No" to the money, "Never mind." in each list, "I'm not interested." | back to his menu, nothing paid |
| 30 ceramic pieces for a 40 one | "Hey! You don't have that much!", nothing paid |
| The bought stone pick carried | "Here. Try not to break this one.", the broken one stays |
| A full pack | "You can't carry any more! I'll leave it on the ground.": the short sword lies beside him |
| The bought pick in the hand | 1D6+12 on Gerakis's sheet |

**Mended on the way.** The first list had 13 replies, and the last three couldn't be reached; it is two lists now. A sale
wrote an item report about the broken weapon ("the game freed it and reused the number"). With a stone pick carried he
said he took the broken one, because a query gives yes or no and the script compared two of them as counts.

Four of his lines were reworded to sound like his own (Daaki asked) and played again: the opening, "Never mind."'s answer,
the handover and the full pack.

## Learned

- **A talk menu shows ten replies at most**, though its arrow pages: the eleventh is never drawn.
- **Clicking Kurzak from `pens-kurzak-door`**: the party stands on him, and a click takes a member (the USE screen). Walk
  off first: `click.py 100 150`, then `click.py 165 165`, camera at (1432, 416). Then `pointer.py look`, his figure at
  (165, 66) and the box's Talk button at (190, 102). His figure is at 1597, 482 and the button at 1622, 518 on the map.
- His menu's lines past the fifth: click the down arrow (311,187) to the end, then the number of the line in view.

Water: none new.
