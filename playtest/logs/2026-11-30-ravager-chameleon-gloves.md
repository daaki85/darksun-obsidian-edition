# 2026-11-30: the sequel's Chameleon Gloves as Shattered Lands'

**Under test:** the branch `claude/ravager-chameleon-gloves`.
- The Chameleon Gloves that SSI's transfer gives (object 31210) had the sequel's type 53. That type has no material and is not a weapon, and a gem and a sceptre share it.
- With this branch they take a type of their own, 147 (`ravager.GLOVES_OWN`), which is Shattered Lands' record for type 37: leather, a weapon worn in a hand, 1d2.

**Setup:** `RAV_LOADER=1 sh ravload.sh ravager-after-ambush`, then the dice log in the background.
- A test edit, never saved: Ar'Anda's item 1, the dagger in her second hand, was made the Loader's copy of 31210 (its record from `dos/OBJEX2.GFF`, keeping its next and slot bytes).

## Steps

1. **The Loader's copy:**
   - ALL 4 has 148 rows.
   - Row 147 is `010001fa0505010102010000ff1f00`: SL's record in the sequel's layout, leather.
   - Object 31210's item and its copy of the type are 147.
2. **The inventory (I, then Ar'Anda's portrait):**
   - The panel lists "Gloves 1D2+4 T15" beside "+1 Longsword 1D8+5 T14": one better for the longsword's +1, and no wood's -3.
   - Right-clicking the second hand (game 172,91) shows "Leather Gloves, 1D2", with the item's power icon.
   - Picture: `img/2026-11-30-ravager-chameleon-gloves.png`.
3. DOSBox was stopped with nothing saved.

## Result

Pass. The sequel's Chameleon Gloves are leather gloves worn in a hand, with SL's 1d2 and no weaker-material penalty, as in Shattered Lands.

Not played: a fight with them, to see the touch blind. The power is SSI's pair's own (148), unchanged by the branch.

## Learned

- Shattered Lands' Chameleon Gloves were always leather (IT1R type 37, material 05h). The "-3 to hit with no material" was the Quicksilver Glove's (type 113, 40h), which the Loader has made leather since 2026-11-09.
- The sequel's item box names the material from the type ("Leather Gloves", "Metal +1 Longsword").
- The panel's weapon lines do not name the material.
- A sequel save keeps the types its items had when it was made. In `ravager-after-ambush`, Gerakis' Dragonsbane is still type 73: the retyped objects reach new games and new transfers only.
