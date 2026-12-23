# 2026-12-23: Isles quests in any order (issues 1453, 1454, 1456, 1458, 1459)

Shattered Lands, save temple-saved, flags set by memory edit for each case (nothing saved). Branch
claude/isles-quest-order. Each fault was seen first on the old layouts, then the fix on the new.

## Before (the old layouts)

- **1456**: Flower cut and Promised set, at the giants' isle. The gardener's greeting offers only the
  shapechangers and Goodbye: no lamp reply, so Met the brother can never be set and the Watcher never
  takes his brother's word. ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/confirm-1456.png)
- **1459**: Found Toma (cord never taken: a full pack) and Toma cured. Toma says "Hadra already wants me
  back at work" with only Goodbye; Hadra never hears. ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/confirm-1459.png)
- **1458**: Hired at night, the pier at row 74: n166 reads 1 (Raid fought) as the raiders climb out, before
  any blow. ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/confirm-1458.png)
- **1453**: Daughter dead and Pens freed: the daughter meets the party on the merchants' isle,
  "Mother sent me". ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/confirm-1453.png)
- **1454**: Heir home, the boy never asked: the sister's "He told you to say that" comes from the only
  reply. ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/confirm-1454.png)

## After

- **1456**: the greeting offers "His lamp never went out."; "Still lit?" then "Any word for him?" sets
  Brother's word (n175 bit 8), and the Watcher greets "Well? Did you find my brother" with "He says
  he's growing flowers." ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1456-a.png) ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1456-b.png) ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1456-c.png)
  ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1456-d.png)
- **1459**: cured Toma offers "We'll tell Hadra you're alive." and hands the cord ("Here, take her my
  tally cord..."), n150 = 6. Hadra offers "He's at the cliff, and he's well." (not "stay away"), takes the
  cord and leaves: Told Hadra set. ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1459-a.png) ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1459-b.png) ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1459-c.png)
- **1458**: the ambush sets only Raid started (n166 = 64). Played twice: with `gone Raiders` in the
  raiders' killed handler the flag stayed unset at the last kill (`gone` doesn't hold yet at that blow);
  walking off the pier then set it with the dying raider's words (n166 = 67). With `dead Raiders` the last
  kill sets it (n166 = 65; the Deaths counter read 7 for six raiders). Both kept: the kill, and the pier
  as the fallback. ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1458-a.png) ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1458-b.png)
- **1453**: with the daughter dead, a house guard comes in her place: three lines, then Plea heard and
  Let in set (n164 = 2176, n178 = 4096). With her alive the outpost places her by her own roll.
  ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1453-a.png) ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1453-b.png)
- **1454**: without the boy's words only "He's safe. His arm's getting better." shows ("Good. Mother cried
  all night..."); with Boy's word (n179 bit 10) both replies show. ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1454-a.png)
  ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1454-b.png) ![](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/64003044ef10138c80478073ee16fa7bb6f84769/pr-isles-quest-order/fixed-1454-c.png)

## Learned

- startat.py moves don't clear an `every` encounter's visit word (only the layout's own exits do), so a
  group that should come on re-entry doesn't: clear the word with gameflags.py first (here n162=0).
- In a killed handler, `gone` for the victim's own group still fails at the last blow; `dead` holds.
- With the party standing next to someone, a look click on that person can hit a party member and
  open the USE screen: startat a few squares away first.
- Water: none new (merchants' isle, cliff, far sands, outpost, giants' isle, tunnel all seen before).
