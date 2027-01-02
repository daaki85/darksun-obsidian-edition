# Five faults from Codex's fourth playtest

All on Dark Sun Recompiled at 1920x1080 in the wide view, with the kit on `pr-assets` (`playtest-3-0-8/wide`) and Codex's saves there
(`playtest-3-0-8/reports/round-4`). Mod issues 2097, 2100 and 2101, Dark Sun Recompiled's 562 and 563.

## The recap's kill (Wake, issue 2097)

`part-3/recap/Earth.SAV`: an Earth Elemental with 1 HP that only a +2 weapon hurts. Terrannus' longsword into his pack, five steps north, the attack
pointer on the elemental. On each turn of Terrannus one bare-handed attack; the others pass, but for Gerakis right after a punch that hit: Tab and
Enter at once. That came in round 10: "takes none of the 8 damage", then "now 0/60 HP (-1)". The recap: Terrannus 2 of 10 attacks hit, took 44;
Gerakis 1 of 1, 1 dealt, 1 kill. Before the fix Terrannus had the damage and the kill.

Shattered Lands, `part-2/fountain.SAV`, the party fighting by itself until it lost: 131 dealt in the recap, and the same 131 in the falls of the four it
hurt (41, 50, 26 and 14). Both kills are the one's who struck last.

## A second Loader's Characters page (Wake, issue 2100)

`part-5/armor/before.SAV`, the game started by the Loader, then `python3 -m dsloader view --pid` beside it. Gerakis: "Armour: Bone Brigandine Armor,
Bone Brigandine Armor", Terrannus three times leather, the thri-kreen none. Ar'Anda's chest made scale (`ravsetitem.py 0 813`): "Thief skills now
(they need light armor or none)", all 0%. The second Loader never has the game's lock, so it never read the item types in the sequel's layout.

## The wrong folder (issue 2101)

The Loader with a Recompiled named in its settings, an empty folder picked. GOG's DOSBox chosen: "must hold both DSUN.EXE and the DOSBOX folder".
No choice made: "has no DSUN.EXE".

## The item boxes (Dark Sun Recompiled's issues 562 and 563)

- Shattered Lands, `part-5/sl-start.SAV`, `giveobj.py 1 2532`: METEOR METAL, its value and its text. A long sword, a gythka and a sling as before.
- Wake, `part-5/shelf.SAV`, Ar'Anda's sling made the Rainbow spell's bow (`ravsetitem.py 3 6981`): RAINBOW, Hands 2, Hit +2, its damage and its text. The
  first look said Hands 1: the Loader told Recompiled so, since that bow has no weapon kind. It goes by the item type now. Shadowseeker as before.
