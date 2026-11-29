# 2026-11-29: the sequel's lost items, a saved game's Notaku and the air drakes' nest

**Under test:** the branch `claude/ravager-hidden-items` (#442): eighteen of the sequel's own items that only SSI's
transfer or nothing gave, placed with carriers and sellers (`ravgear.OWN`); the Helm +3 dropped in the air drakes'
nest (`ravscripts` detour `nest_helm`, GPL 1); materials for the sequel's weapons and armour of no material.

**Setup:** `RAV_LOADER=1 sh ravload.sh ravager-after-ambush` (Tyr), then `RAV_NO_SAVES=1 RAV=$WORK/rav python3
ravdice.py 1500 OUT` in the background. Nothing was saved.

## Steps

1. **The built script** (`GPLDATA=../obsidian-edition/dos/GPLDAT2.GFF python3 dec.py 1 561 580`, then `125C 1290`):
   at 56Fh the axe's drop is a jump (100) to 125Ch, after the script's end. There the Axe +1 drops at 85,58 as before,
   the Helm +3 (805) at 86,58, and a jump goes back to 57Dh.
2. **Notaku, first build.** The dice log said "Notaku stocks 5 of the mod's new items (3 with no room)".
   `ravshop.py thing 476` listed his pack: three new spellbooks (31190-31192), the Metal Dagger +1 (731) and the
   Short Sword +1 (19900). The dagger had taken the cell of a spellbook that a saved game's Notaku had before.
3. **The fix:** `shopstock.seller_items` puts the sequel's own placed items (`ravgear.OWN`) after the books and gear.
   A full pack in a saved game then keeps what it had before the change, and a new game's seller has everything.
4. **Notaku, again** (DOSBox and the dice log restarted, the save loaded again). The same "5 ... (3 with no room)".
   His pack now holds four spellbooks (31190-31193) and the Short Sword +1, as before the branch. The Metal Dagger +1
   is a new game's.

## Result

Pass, after the fix in step 3. The nest's helm is in the built script. A saved game's Notaku stocks the same new items
as before. The sequel's own lost items reach a new game.

## Learned

- A sequel creature's item lists (+08h, +0Ah, +0Ch of its 31h-byte record) hold **thing** numbers, not item
  numbers.
  - Notaku (creature 19, thing 33) has 9999, 9999 and 476.
  - `ravshop.py thing 476` lists his pack; `chain(476)` reads the wrong record.
- `dec.py`'s LO and HI are hex: a detour's target from a jump's argument (decimal, 4700) is 125C.
