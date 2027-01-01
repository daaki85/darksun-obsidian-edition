# A half-giant Brute with two greatweapons

Daaki's idea: a half-giant Brute may hold a great axe or a great sword in each hand, the left one bone or obsidian. The kit's +2 is off
meanwhile, and both hands have -3 to hit past the usual -2 and -4. Under test: branch `claude/brute-two-greatweapons`, both games, DOSBox at
320x240 and Dark Sun Recompiled at 1920x1080 (built with the branch). Edits in memory only, never saved: Gerakis's kit byte and the
weapons in the pack.

| Tried in the inventory | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Metal great axe right, a bone one left | Taken | Taken |
| Bone great axe right, bone great sword left | Taken | Not tried (the tests have it) |
| Metal in the left hand | CANNOT USE TWO HEAVY WEAPONS | CANNOT USE TWO HEAVY WEAPONS |
| A great axe and a gythka | Refused | Not tried |
| Wake's light Twohand Sword and Great Axe, a half-giant with no kit | None there | Refused, as in Shattered Lands (taken before) |
| The same two, a Brute | None there | Taken |

The THAC0 lines moved by what the rule says: Gerakis's metal great axe alone needed 9 and did 1d10+14, with a second one in the left hand 16
and 1d10+12 (the kit's 2 gone, then 2 and 3 more); in Wake 6 and 13. The left hand's is two worse, and one more for bone.

A fight in each game on each program ([the lines](files/2026-12-30-brute-two-greatweapons.txt)): both weapons struck, and each blow took off
the hit points the dice log worked out. Recompiled missed no function in either. The map figure holds both weapons, from every side.

**EDIT to another kit** (both games, DOSBox, after a review asked what happens to the pair). The creation screen offers EDIT only for a new
character; one that has been played gets EDIT NAME. A new half-giant Brute (Shattered Lands) and a new gladiator with two great axes set in
memory (Wake) were given the Twin-blade kit by EDIT. At DONE the game took everything they had and gave the new kit's starting gear, two one-handed
weapons, so no pair is left. The Loader's step that was to part one never had anything to do, and is taken out again.

**The way.** Shattered Lands: `pens-after-arena`, where Gerakis is a half-giant Gladiator: `kitset.py 0 10 9 3`, `giveobj.py 0 2659 229` (a metal
and a bone great axe), `setitem.py` with RDFF 233's bone great sword on a third item. The sword pointer on Legcrusher starts a fight beside
the party. Wake: `ravager-after-ambush`, Gerakis's sheet 3 with the kit byte 3 (+3Dh), `ravsetitem.py 13 22574 14 22508`, and
`startat.py --rav 0x32 99 62` for a miner to fight.

**Seen.** In the wide view the message's last letter is cut off ("WEAPON:"), in both games: the bar is too narrow for 28 letters.

**Once more on the joined build** (2026-12-31, with 3.0.6, the night light and the small finds; Shattered Lands on Recompiled at 1920x1080): metal
right and bone left taken, THAC0 16 and 19; metal in the left hand refused, and the message now stands whole (Recompiled's `message_bar.h`). No
missing function. The title came up late once and `loadsave.sh`'s first click was lost: click LOAD SAVED GAME again.

Water: nothing new, both places are known.
