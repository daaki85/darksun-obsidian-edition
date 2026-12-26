# 20 December 2026 · Act 1's moved items

Under test: mod PR 1210, which moves three of our items into Grey Isles Act 1. Kel's Amulet of Magic Resistance goes on
the greater earth elemental, the Upper Castle body's Great Sword +2 under the rubble at the fall, and a Hot Springs
Guard's Lotulis +1 under the jars by the Cliff's wreck.

## Setup

I copied the four layouts from `grey-isles/areas/sl/` into `obsidian-edition/areas/sl/` (not committed) and turned
off autosaves and quick saves. Then I ran `sh loadsave.sh selling-junk-celgor`, followed by
`kalprobe.py 5e7ffe0016003800358f00` (move the party to region 16h, square 56,53) and the pens' defiler's Talk, then
Space. The built `dos/SEGOBJEX.GFF` had no amulet in Kel's stock. Nothing was saved.

## The elemental (region 16h)

From (59,53) the way east is rock. I went Down to row 56, then Right: the walk trigger at column 63 started the fight.
The party's bone weapons did nothing ("only +2 or better weapons hurt it"). I used `itemplus.py` on four weapons
(set to +3, memory only), then `HEAL=1 fightout.sh`. The elemental died. Two level-up pick screens came up (a psionic
power, then a spell), and I closed each with its first icon and EXIT. `bodyitems.py` then listed the Dead Body at
the elemental's square holding **Amulet/MagicRes** (value 35,000), and the eye on the body showed it in the body's
box ([picture](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/1d2992a8acdf41c2c10835f2f4a864f3e35b02db/pr-1210/elemental-drop.png)).

## The two searches

- **The rubble at the fall** (113,28): I used `teleport.py 1784 472 1632 384` and one step, then the eye on the rubble
  ("Junk") and its third button. The message showed in full in three lines
  ([picture](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/1d2992a8acdf41c2c10835f2f4a864f3e35b02db/pr-1210/sword-search.png)).
  With Gerakis leading, **nothing arrived**: his backpack already held 12 items, and so did K'ratchek's. I went
  again from a fresh load (`kalprobe.py 5e7ffe00160070001d8f00`) with Cilla made leader (I, her face button at 7,152,
  Escape). She received the **Metal Great Sword +2** (value 41,600).
- **The jars by the wreck** (52,56), region 1 (`kalprobe.py 5e7ffe0001003200378f00`, Cilla leading): the message
  showed ([picture](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/1d2992a8acdf41c2c10835f2f4a864f3e35b02db/pr-1210/lotulis-search.png))
  and Cilla received the **Stone Lotulis +1** (value 20,800).

## Found

A search's gift goes to the leader. With a full backpack (12) it is lost, and the search counts as used. The same
holds for Act 1's lantern, Windlash and Arrowbane: they use the same instruction.

No water seen in either spot.

## The fix: a full pack puts everything back

A search now counts the party's copies of each item it gives (the "has" test's query, which matches the item's
picture: a moved gift keeps its stock weapon's picture), gives them, and counts again. If any count did not rise,
it takes back what did arrive, leaves the search unused and says "You can't carry any more! You put everything
back." The first try counted the leader by a script variable, and by the gift's own object number: both read 0, so
the notice showed even when Cilla got the sword.

From a fresh load and jump to the rubble (113,28):

1. Gerakis leading, his backpack full (12): the find message, then the notice
   ([picture](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/1fce602300fdd2332bba32e971b021031cdac219/pr-1210/full-pack-notice.png)). Nobody carried a great sword.
2. Cilla made leader, the same search again: the find message, no notice, and Cilla carried the **Metal Great
   Sword +2**, once ([picture](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/1fce602300fdd2332bba32e971b021031cdac219/pr-1210/room-sword-once.png)).
3. A third search: nothing happened, and still one sword.

The lantern, Windlash, Arrowbane and the Cliff's lotulis use the same search code. Nothing was saved.
