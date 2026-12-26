# 2026-12-23: Codex's item icons in both packs, and Alagorn's 67 stories as reworded

Under test: branch `claude/codex-item-icons`, with `claude/alagorn-stories` in it. Nothing saved: the items were given in memory.

**Shattered Lands** (DOSBox 0.74, save `pens-after-scar`, `startat.py 7 72 27`). All 67 stories heard from Alagorn's menus, each
matched word for word with `alagorn.py` in the dice log. The 13 new icons seen in the packs.

**Wake of the Ravager** (DOSBox, `RAV_LOADER=1 sh ravstart.sh`, `ravsetitem.py` on the new party's 15 items). The 19 new icons seen in the
packs: eight on the sequel's own gear (objects 19950 to 19957), eleven on what a party brings from Shattered Lands (`RAVITEMS.GFF`
made for the test by `ravtransfer.with_added` with those items for the party's).

![The icons, each from its pack cell](img/2026-12-23-item-icons/icons.png)

**Learned.**
- An item given in memory with another's record keeps its new object only when its type, plus and name are right too: the Loader
  gives it the picture of what the record says it is (`icons.which`). Shocking Arrows made from Chill Arrows' record turned back.
- A reply below the menu's fifth line isn't reached by its number: the Down key first, then the number of the line it stands on.
- The backpack is drawn as it was before the edit: close the inventory and open it again.
- A quest item's object is 4600 and its slot (its name entry less 400), so the Skimmer Key's is 4621 and the tally cord's 4622.
- `ravclick.py` moves nothing until the window has had one click (`xdotool mousemove --window W`, `click 1`).

**Water.** None looked for.
