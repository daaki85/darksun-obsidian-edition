# 2027-01-02 Thornwall is called Spellthorn

**Under test:** the new name and story (branch `claude/spellthorn-rename`). Nothing saved: the items were given in memory.

| Game | Step | Seen |
|---|---|---|
| Shattered Lands, DOSBox | `pens-thornwall-rack` (an older game), `rackcheck.py` | one Spellthorn on the rack, still a polearm, and no second one |
| Shattered Lands, DOSBox | `pens-after-scar`, Spellthorn in Gerakis's pack, Alagorn met in the badlands | he lists "Spellthorn", and the whole story fits his talk box in four lines |
| Shattered Lands, Recompiled at 1920x1080, `PT_WIDE_SHEETS=1` | `pens-after-arena`, the item right-clicked | name, numbers, "A champion won forty arena fights with it.", the whole Twirl rule |
| Wake of the Ravager, the same | `ravager-after-ambush`, the record `ravtransfer.item` gives (object 22762) | the same box, with its icon |

**Learned.**

- A double spear's box has room for one line of story, about 42 characters. A polearm's has room for three. `tests/wide_item_fit.c` of Dark Sun Recompiled can
  measure a line before it is built: give every trial row a name of its own, since the board looks its row up by name.
- An item that only the party transfer makes has no picture in the sequel until its object is in `dos/RAVITEMS.GFF` (`ravtransfer.with_added`) and the
  copies are made again.
- Alagorn wandered off twice while `startat.py` loaded. The third jump to his new place (`whereis.py Sage`) met him.

**Not played:** Semyon's reward with a save from before the rename (he looks for the name's number, which is the same; `test_semyon`).

**Water.** None looked for.
