# Stray and missing pixels in the class outfits

Repairs to the class outfits' pictures (`outfitrepairs.py`) and to the half-elf woman's ear tips
(`spriteskin.py`), looked at in both running games beside the build before them (b28008e8).

## How the faults were found

Every outfit of the 13 figures was drawn in its 15 walking and 14 fighting pictures and gone through by eye.
Shattered Lands' colours were used, and the changed pixels were then compared in both games' pictures: they are
the same places in both.

| Figure | Fault | Repair |
|---|---|---|
| halflings | the game's own white dots and grey beads on bare skin | skin |
| half-giants | the metal of a bracer on the bow arm, which no outfit draws | skin |
| dwarf Fighter, half-elf woman, half-giant woman Gladiator | see-through pixels in the tunic, neck and thigh | cloth, skin |
| human man Druid, human woman Psionicist | scraps of a cloak that hang from nothing | cleared |
| half-elf woman | ear tips dark brown since #1226 | the ear's own shades |
| half-elf woman Psionicist, Gladiator | a loose piece of sleeve in a bow picture | cleared |
| Mul | no top of the tunic in the low swing (Psionicist) and the high one (Cleric, Fighter, Psionicist) | drawn |
| half-giants | hardly any tunic at the side in the low swing | drawn |
| Mul Thief and his mixes | a piece of hood in the air before his face with the bow | cleared |
| half-giant man | two pale studs of his old clothes on his skirt with the bow | cloth |
| halfling Psionicists | trousers missing from behind, a brown gap at the hip | drawn |
| elves, half-elf man, half-giant man, Fighters | the white shoulder guard missing in some pictures | drawn |
| human man Druid | his long cape was drawn only from the side: in the other views he had the short mantle alone | the game's own cape, in his greens |
| human man Druid | a loop of single pixels over his arm in a lunge, one by his knee in the high swing | cleared |
| half-elf man Druid and his mixes | only the edges of the cape on a bare back in the low swing | drawn |
| human woman Thief | a lock of hair outside her hood in ten pictures | the hood's cloth |

The first repairs were gone over a second time for hard or flat edges: the pieces drawn in follow the light of the body
they cover, and a hem or an edge ends in a softer shade. A third pass set them beside the game's own figures. The Druid's
cape, drawn by hand till then, hung like a gown; it is now the game's cape for that body, as his Mage wears it. The
human woman Thief's hood had a bump where her hair had been; its back now falls in one line.

Left alone: the hair round the human woman Thief where she has fallen, which the other women's Thieves have too.

## The check in the games

`outfitpose.py` held party members in one picture of one outfit, built by the old checkout (`PT_CODE`) and then
by the new one, with a grab of each. Each grab of a pair differed only on the figures repaired, apart from the
clock, the party's own small movements and turning colours.

- **Shattered Lands**: `pens-after-arena`, the party standing in the arena. Fourteen rounds of
  three figures, then six more for the second pass and six for the third.
- **Wake of the Ravager**: `ravager-roost`, then `startat.py --rav 1 40 30`. The same rounds, with the Mul
  Thief in one of his own, and six more for each later pass. The half-giant man's studs were behind the halfling there.

The Loader's own dresser was also run without the tool, in a walk and a fight in Shattered Lands: the pictures
in the game's copy matched the build byte for byte.

## Learned

- Before drawing a garment, look for one the game drew on that body in that pose. Recoloured, it has the right folds, hem
  and swing at once; two hand-drawn capes did not.
- Look at a repair in both games' colours. The Druid's cape drawn with leaf green beside sea green was soft in Shattered
  Lands and striped in the sequel, whose sea greens are a bright teal.
- The party stands close together, and the member drawn last covers the others. In the sequel's spot the member of
  object 300 stands behind the thri-kreen, so the figures to look at go to objects 305 and 308.
- The sequel's log window covers the lower member of the party and came back at every round: shut it (`l`) before each grab.
- A picture too large for the object's room is left out, and the tool says so ("room for").
- Some of the elf man's side pictures (walking 11 to 14) are two columns wider on each side than their masks.
  A repair counted from the mask lands two columns too far left: `classoutfits.Frame.corner` has the right count.
- Two DOSBox windows on one display cover each other, and a grab of the lower one holds the upper one's picture.
  Run the games one after the other, or on two displays.
- Square 40 30 of the sequel's area 1 is open, bright ground, good for looking at figures. The combat log is
  shut with `l` first.
- `ravload.sh`'s clicks can come before the title menu is up. The same three clicks by `ravclick.py` (159 110,
  127 46, 252 47) then load the save.
