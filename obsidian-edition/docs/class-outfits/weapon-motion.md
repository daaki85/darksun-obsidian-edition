# Weapons in motion

Each column shows the same party figure on the arena floor. The weapon stays in the hand through the walk and the strikes, as it does on the game's own armed people: compare the sword with the retail Warrior's in the last column, whose hand it was lifted from. His shrinks to a dot, or goes, in most steps toward the viewer and away; the party's stays whole. The shield turns edge-on on the other arm. The bow and quiver ride on the back. In poses 24–26, the original attack artwork supplies the drawn bow. That bow appears even in the empty-slot column when the gallery displays those poses.

[How weapons hung at the hip before](hip-walk.md)

![Male and female human Warriors with empty slots, sword and shield, staff, and bow and quiver alongside the retail Warrior](weapon-motion-human.gif)

| Figure | 29-pose animation |
|---|---|
| Human man and woman | [Warriors](weapon-motion-human.gif) |
| Dwarf man and woman | [Fighters](weapon-motion-dwarf.gif) |
| Elf man and woman | [Fighters](weapon-motion-elf.gif) |
| Half-elf man and woman | [Fighters](weapon-motion-half-elf.gif) |
| Half-giant man and woman | [Fighters](weapon-motion-half-giant.gif) |
| Halfling man and woman | [Fighters](weapon-motion-halfling.gif) |
| Male Mul | [Fighter](weapon-motion-mul.gif) |
| Thri-kreen | [Original party figure with sword and shield, gythka, bow and quiver, and chatkcha](weapon-motion-thri-kreen.gif) |

## Weapon outlines and materials

The human Warrior holds the same side strike in the first two rows. Compare the reach of the three metal blades, then the hooked pick heads and the longer polearm shaft. In front idle, the ordinary sling hangs at the hip and the staff sling’s cradle rises just outside the shoulder. The left columns keep the retail human and the empty-slot Warrior beside every weapon.

![Human Warrior comparing blade lengths, stone and metal picks, a polearm, slings and three different quiver loads](weapon-motion-shapes.png)

In the bottom row, look just above the Warrior’s left shoulder. The bow alone has an empty case. A pair of arrow shafts and feathered tips project from the loaded case, and the spare metal short sword shows its hilt above the same opening. The 8× detail beside each game-size figure isolates those six pixels. All three columns use the same bow. [Watch the quiver through all 29 poses](weapon-motion-quiver.gif)

An enchanted weapon keeps its shape and material, and the light pixels of its blade or head shimmer in its icon's color. A staff, all of wood, has a few small glints along it. What a spell made (Flame Blade, Shillelagh, Spiritual Hammer) glows all over.

The eight race galleries show each figure at 3× and at the original game size through three idle directions, twelve walking steps, nine melee strikes, three bow views, hit and fall. Their last column shows the retail Warrior (1252) or retail thri-kreen (291) for comparison. These NPC combat sheets end after the three bow views.

The party sprites come directly from the Loader's picture builder. The gallery holds the attack and recovery poses for inspection. [Equipment gallery](README.md#equipment) · [Magical equipment](magical-equipment.md)

## Weapon fit checks

`tests/test_partyweapons.py` draws every weapon in both hands of every figure's 25 standing, walking and fighting poses. None is cut at a side or the top of its picture. The end of a long staff, or the tip of a blade striking low, can go into the ground. All 873 outfit and armor pictures without a weapon stayed as they were, to the pixel, when the weapons changed. Walking toward the viewer and away, a long weapon keeps one height over the ground, and no other shrinks to a dot or goes.

To regenerate the images, run `python prototypes/weaponmotionreview.py GAME_DIR OUTPUT_DIR` from the repository root.
