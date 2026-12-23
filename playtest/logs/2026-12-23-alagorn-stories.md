# 2026-12-23: Alagorn's 28 new stories and the named items' box texts

Under test: branch `claude/alagorn-stories`. Nothing saved: the items were given in memory.

**His stories** (Shattered Lands, DOSBox 0.74, save `pens-after-scar`, `startat.py 7 55 30`, talked to himself). All 28 were
heard from his menus, each compared with its text in the code: swords, magic melee weapons, the two new menus (arena
weapons, missile weapons), armor with the Chitinward and the Grey Scale's chest and helm, necklaces and clothes. Every line
fits the box, and the items not yet told of stay in the menu ([boots](img/2026-12-23-alagorn-stories/boots.png),
[helm](img/2026-12-23-alagorn-stories/helm.png), [arrows](img/2026-12-23-alagorn-stories/arrows.png)).

**The control** (the build before, commit 65efeea2): with Kreenfang, Gutterknot, Deepbiter and Hayneedle in the pack, Kreenfang's
story left only Hayneedle in the menu. The game had cleared the script's locals on the way back from the script the lines were in.

**The box texts** (Dark Sun Recompiled, its window 1920x1080, `PT_WIDE_SHEETS=1`, a slow right-click on each item): 41 items in
Shattered Lands and 37 in Wake of the Ravager ([six of them](img/2026-12-23-alagorn-stories/boxes.png)). A weapon's rule comes
first and the text gives way when both don't fit: Kreenfang's, Windlash's and Linebreaker's were shortened and then showed.
Thornwall's was shortened to Linebreaker's length and not looked at. Emberlash's and Ironwhirl's never show: the cahulaks' rule fills the box.

**Learned.** `loadsave.sh`'s title clicks were lost on the first start of a cold Recompiled: LOAD SAVED GAME by hand. In the
sequel `ravsetitem.py ITEM OBJ::SLOT` puts any item in a pack cell (14 to 25). The sequel's box shows an ability item's bonus
as "Charges" (Belt of Might "Charges 24"): its data keeps the number where a wand keeps its charges.

**Water.** None looked for.

**After the play** the 93 texts went through the style guide's checklist once more: nine stories and eight box texts were reworded
(the log's pictures show none of these). No new line is over the length that fit the box, and they were not heard or looked at again.
