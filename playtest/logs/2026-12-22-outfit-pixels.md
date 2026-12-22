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
| human, half-elf, halfling and Mul Druids | a short mantle in some views and part of a cape in others, bare skin under it, hardly any cape from the front | one long cape in every picture |
| human man Druid | a loop of single pixels over his arm in a lunge, one by his knee in the high swing | cleared |
| human woman Thief | a lock of hair outside her hood in ten pictures | the hood's cloth |

The first repairs were gone over a second time for hard or flat edges: the pieces drawn in follow the light of the body
they cover, and a hem or an edge ends in a softer shade. A third pass set them beside the game's own figures: the human woman Thief's hood had a bump where her
hair had been, and its back now falls in one line.

The Druids took a fourth pass. A cape drawn by hand hung like a gown, and the mod's own Mage's cape in greens left bare
skin at the waist, bulged, and did not match the mantle it was added to. The game draws a caped old man (pictures 2123 and
2124) on the human man's body, and the human woman's stock figure (2099 and 2100) wears a long green cape with a black
lining. The men and both halflings now wear his cape and the women hers, fitted to each body, over a tunic of the same
green, whose folds on the men are those of the Psionicist's tunic on the same body. Every picture of every mix of classes was then searched for see-through pixels inside the figure, loose
pixels, and specks of old cloth or skin showing through the cape; several hundred were repaired.

A fifth pass redrew the caped old man himself on the half-elves', the Mul's and the halflings' bodies, with their own
heads and hands, and fitted each Druid's cape from that. Moved over as one piece, the cape had left part of an arm bare
and hung beside some bodies, not round them. The human man's plain picture was bent until it lay on the other body in the
same pose (a smooth warp, the wristbands matched first), and the same bend carried the cape. It now wraps both arms,
on the two women too when they face the player. The old man's high collar was left out: it hid the half-elves' ears and
read as a hood. Some pixels of his own cape had also been missed, down the outside of his right arm in three walking pictures and one swing.

A sixth pass set every picture beside the outfit as it was before this work, to see what had been lost. The cape's
recolouring had stopped two shades short of the palest green, so the cloth looked flat; the human man's leafy collar and
the Mul's bare shoulder had gone under a plain tunic; and a worn belt was drawn over some capes. The highlights, the
collar and the shoulder are back, and the belt lies under the cape. In the sequel the new highlights came out as one
colour with the shade below, so its green cloth now has four fixed shades (`ravdress.Colours.CLOTH`). From behind, the
cape still hides the arms, bracers, belt and leg armour, as any long cape does.

The Mul's cape then lost the gap it had kept from the human's hair. It stopped short of his bare neck from the side, and
left two loose tips beside his bald head from behind. It now closes round the neck as a low collar, in 17 of his pictures.

Left alone: the hair round the human woman Thief where she has fallen, which the other women's Thieves have too.

## The check in the games

`outfitpose.py` held party members in one picture of one outfit, built by the old checkout (`PT_CODE`) and then
by the new one, with a grab of each. Each grab of a pair differed only on the figures repaired, apart from the
clock, the party's own small movements and turning colours.

- **Shattered Lands**: `pens-after-arena`, the party standing in the arena. Fourteen rounds of
  three figures, then five or six more for each later pass.
- **Wake of the Ravager**: `ravager-roost`, then `startat.py --rav 1 40 30`. The same rounds, with the Mul
  Thief in one of his own, and six more for each later pass. The half-giant man's studs were behind the halfling there.

The Loader's own dresser was also run without the tool, in a walk and a fight in Shattered Lands: the pictures
in the game's copy matched the build byte for byte.

## Learned

- Before drawing a garment, look for a figure of the game's own that wears it on that body in that pose, and check that
  the picture is the game's and not the mod's. Recoloured, it has the right folds, hem and swing at once.
- Take the whole garment. A piece added to an older one shows where the two meet, in its texture and in its outline.
- Hold a worn cloak over an outfit's cape in every pose: its dye shows at once which pixels are cape and which are not.
- Look at a repair in both games' colours. The Druid's cape drawn with leaf green beside sea green was soft in Shattered
  Lands and striped in the sequel, whose sea greens are a bright teal.
- The party stands close together, and the member drawn last covers the others. In the sequel's spot the member of
  object 300 stands behind the thri-kreen, so the figures to look at go to objects 305 and 308.
- The sequel's log window covers the lower member of the party and came back at every round: shut it (`l`) before each grab.
- A garment shaded by a formula looks smooth in one game and flat in the other: the sequel then showed the two lightest sea
  greens (55 and 56) as one colour. Take the folds from an outfit already drawn on that body in that pose.
- The edge of a cape in shadow is drawn in the same dark browns as boots and belts. Compare the outline with the source's,
  or the far hem goes missing.
- To put a garment on another body, bend a plain figure that shares the garment's body onto it, not the garment. Its outline
  has the arms and hands to match, and the dressed figure then follows the same bend. Trying the whole dressed figure on
  each body first shows a wrong sleeve at once.
- Look for a source's missed pixels on both sides. The first search looked only at the far side of the cape.
- The party stands a little differently after each load: grab both builds from one load, or a figure seems to move.
- A picture too large for the object's room is left out, and the tool says so ("room for").
- Some of the elf man's side pictures (walking 11 to 14) are two columns wider on each side than their masks.
  A repair counted from the mask lands two columns too far left: `classoutfits.Frame.corner` has the right count.
- Two DOSBox windows on one display cover each other, and a grab of the lower one holds the upper one's picture.
  Run the games one after the other, or on two displays.
- Square 40 30 of the sequel's area 1 is open, bright ground, good for looking at figures. The combat log is
  shut with `l` first.
- `ravload.sh`'s clicks can come before the title menu is up. The same three clicks by `ravclick.py` (159 110,
  127 46, 252 47) then load the save.
- After stopping a script that runs `outfitpose.py` in a loop, stop its child scripts by pid too. One lived on, posed the
  party in the next load as well, and its grabs had the wrong figures under the right names.
- After redrawing an outfit several times, compare it with the first version again, not only with the last pass. Each pass
  had been better than the one before, and the collar and highlights were still lost on the way.
- Count the light: the share of bright pixels in the cloth, before and after, shows a flat recolouring at once.
- Put every kind of gear on a changed outfit (belt, bracers, armour, cloak), not only a cloak.
- A garment moved from one figure to another keeps the shape of what covered it there. Look for the first figure's hair,
  beard and arms in its edges, above all on the bald Mul.
