# 2026-12-23: Uses for leftover items

`claude/leftover-items`, DOSBox (stock engine, 320x240), from `temple-saved`. The items were put in the leader's pack in memory
(`giveobj.py 0 2634 1603 1334 1601`), and the party moved with `startat.py`. Nothing here was kept as a save of the kit's.

| What | Seen |
|---|---|
| A skull, the Tari's Guardian (region 40; his script run by `startat.py --run 14000100798f00`) | "We brought you a skull." above Goodbye; the skull taken, 500 XP, his line; then "Has our skull said anything?" ([pictures](img/2026-12-23-leftover-items/skull.png)) |
| Degula's Tear at Cedrilte's well (31, from 82,80 south) | the question, Yes: the gem gone, 1,000 XP, "You drink your fill", then the game's handholds and "Do you climb down?" ([pictures](img/2026-12-23-leftover-items/well.png)) |
| A villager after that (Talk in the Look box) | "You cleaned out our well! I drank until my belly hurt!" |
| Sword Blank, Elliam (43, 24,86), Cenna wielding Shadowseeker | offer, Yes: the blank gone, the sword +2 in her hand, 42,800 ceramic, Detect Invisibility still on her once ([pictures](img/2026-12-23-leftover-items/elliam.png)) |
| That party transferred to Wake of the Ravager (`dsloader.ravtransfer`, RAV_LOADER, CREATE CHARACTERS, ADD) | "Metal +2 Shadowseeker", its icon, power and price ([picture](img/2026-12-23-leftover-items/ravager.png)) |
| Dreaming Eye, the Old Watcher (`n152=264`: elemental fought, promised) | the last sledge, then the lamps in order; the Eye gone, 1,500 XP ([pictures](img/2026-12-23-leftover-items/watcher.png)) |
| The same with the crawlway open (`n152=776`) | he sees his brother instead |
| No to Elliam | "Suit yourself. I've got erdlu to feed."; the blank and the sword +1 still there, and he can be asked again |
| Elliam with no Shadowseeker (the sword made another item, `setitem.py 216 1`) | "Bring me one worth the trouble, and I'll work it in."; the blank stays |
| A save after his work (`qsave.py 5`), the game closed, `loadquick.sh 5` | the sword +2, 42,800 ceramic (the save deleted after) |
| No at the well | the game's handholds and "Do you climb down?"; the Tear kept, the well's bit not set |

Not played: the Watcher once he has his brother's answer, a second villager's "The well's running clean." The tests read those
from the scripts.

**Mended on the way**

- Elliam first took Shadowseeker and gave another back. TAKE (5Ch) counts an item by its +2, where a magic item keeps the spell its
  box shows: taking 1 left the sword in her hand. Taking 14 freed it, but Cenna kept Detect Invisibility without it, and an item
  report was written. The script sets a bit now and the Loader improves the sword where it is.
- The Watcher's first menu had ten answers. A layout's talk takes eight, and one more leaves the whole map out (and every map that
  needs it): `startat.py tunnel` then stopped the game. The start-up tests catch it.

**Water**: Cedrilte's well, once the Tear is in it.
