# 2026-11-28: a multi-shot spell's slot spent on a cancel or a recast (both games)

**Under test** (branch `claude/ravager-spell-rules-2`): Hold Person (four shots) and the like. The walkthrough's
bug in the sequel: pressing C (or I for a scroll) before the last shot starts the spell again with fresh shots and
never spends the slot. Found while reading the code: a right-click cancel after a shot gives the spender 0, so it
spends nothing either, in both games.

**Shattered Lands** (`loadsave.sh fountain-user`, `dismiss.sh`, `spellsetup.py 2=9 hp=200`; Ester, U, LEVEL to 2,
Hold Person at 176,79, the Templar at 238,128): the first shot paralysed the Templar and the aim stayed up (DS:942Ch
1, the pick 86/kind 1/member 2). U, and C, then opened the USE screen with **every icon crossed out**: Shattered
Lands allows no recast while shots remain. A right-click cancel passed the turn to Jenna.

**The sequel, control** (`RAV_SKIP=ms_setup,ms_spend`; the Draxans' ambush, Thy'rokh made a cleric of 18th with
three priest casts a level; scripts `files/2026-11-28-multishot-*`): Hold Person is the level-2 page's 5th icon of
the second row (pick 88h, game x 251, y 79). One shot (Tab, Return), then C: the USE screen came up with its icons
plain, Hold Person picked again: the shots back to 0, another shot cast. A right-click then passed the turn, and the
level-2 slots stayed 3 (the USE screen: PRI 3/17 next turn). Three Hold Persons cast, none spent. A cast with all
four shots fired spent one (3 to 2).

**The sequel, with the fix**: one shot, C, Hold Person picked again: the level-2 slots 3 to 2 as the recast started
(the earlier cast spent), its shot cast, then a right-click: 2 to 1, the turn to Ar'Anda as in the control. The next
turn a full cast of four shots: 1 to 0, one slot, as before.

**Shattered Lands, with the fix**: one shot at the Templar, a right-click: Ester's next turn the level-2 page said
PRI 8/7 (9 before). **Control** (the spender's five bytes put back in the copy with `PT_AFTER_PREPARE`): the same
steps, PRI 9/7 the next turn, nothing spent. So Shattered Lands had the cancel half of the bug too.

**Not changed**: Shattered Lands crosses the USE icons out after a shot, so no recast there. The sequel keeps its
plain icons: a recast now pays for the earlier cast but can still fire more shots that turn.

## The intellect devourers, as the Monstrous Manual has them (the sequel)

**Under test:** `devourer_class`, `devourer_dice`, `devourer_hit` (DSCLOG2's DV_DICE and DV_HIT). The game's own
devourers, with resistance classes 11 and 12 (shared with the Obsidian Golem and a Scout), are in late regions,
so the Draxans of the ambush were given class 17 in memory (`/tmp` script: each creature named Draxan, its +0Fh 17;
never saved). **Weapons:** every hit with a weapon under +3 (Terrannus's long sword +1, Thy'rokh's +1 weapon and
bite, Ar'Anda's obsidian dagger, a backstab of 15) logged "takes none of the N damage"; Terrannus's Longsword +3
(given +3 for the test) took 1 a hit: "now 69/70 HP (-1: 1 of the 17 rolled)", then 68, 67, 66. **Spells:** Ar'Anda's
Magic Missile, three missiles (3d4+3 = 9), "Draxan takes 3 from Magic Missile, now 63/70 HP": a point a die. Not
done: Death Spell's 25% and Protection from Evil keeping one at bay; a save made in a devourer's region keeps
the creature's old class (the Loader changes the objects' file, which a new arrival reads).

**The Look box** shows no resistances for class 17 (ravlog's table has none for it): to add.

## Magma Blade (the sequel)

Shattered Lands has no Magma Blade; its Flame Blade lasts its time. Thy'rokh made a fire druid (`setup.py`'s
druid version) cast Magma Blade: the blade in his hand (item 208, type 69, +3, power 317, `ravitems.py 2`), the
effect on his Effects screen. It stayed held from round 3 through round 16. No hit landed with it: the last
Draxan stood beyond the building's wall and both Tab + Return and a click on a square beside it gave NO PATH FROM
HERE. The hit's charge is the one fixed in `hit_spends_none` (played with Dragonsbane in
[the spell-rules log](2026-11-28-ravager-spell-rules.md)).

**Mishap:** `ravfight.py end` on a turn whose Q menu wasn't up pressed E, which opened the EFFECTS screen; while
it stood, Tab + Return attacked nothing.

**Water:** no new area.

## The devourers' last rules, and Magma Blade's hit (later the same day)

**Under test** (branch `claude/ravager-devourer-rules`): DSCLOG2 knows a devourer by its name now (DV_IS), Death
Spell's 25% (DV_DEATH), Power Word Kill left as the game has it, Protection from Evil (DV_HIT's MN_BAY). Set-up:
`start.sh` as before (Thy'rokh an air cleric of 18th), Ar'Anda taught Death Spell and Power Word Kill
(`ravknow.py 71 18`, `ravknow.py 108 18`), every Draxan's creature renamed "Int.Devourer" with its class left 0
(`files/2026-11-28-devourer-name.py`: a game saved before the class change, as far as the rules go), and later
Ar'Anda's and Terrannus's base AC made 10 (`files/2026-11-28-devourer-ac.py`) so blows land.

- **Death Spell** (Ar'Anda, the level-9 page cycles 1, 2, 3, 6, 9: the spell at 175,60, the cone on the
  devourers). The first two hooks didn't hold: a d100 at the spells' immunity routine (TH_SITE: four rolled,
  all "no effect" in one run, two slain anyway) and a 0 damage at DV_HIT (two rolled "no effect", both slain).
  Death Spell slays in its own routine (628h:D9h, 86D9Fh: its 4d20 of hit dice spent by tiers, each victim
  given 598h:7Fh's 10,000), before the effect routine's call. Hooked there (DV_KILL, 86EC7h): "Dice: 4d20 = 29",
  two victims chosen, "d100 = 2 ... it works" slain (-70), "d100 = 96 ... no effect" left standing at 70.
- **Weapons on a class-0 devourer**: Terrannus's Longsword +1, 13 and 16, "takes none of the 29 damage";
  Gerakis's Dragonsbane +3 "now 57/60 HP (-1: 1 of the 25 rolled)", his +1 sword nothing.
- **Protection from Evil** (Thy'rokh's 1st-level page, 194,79, on Terrannus's portrait, 120,62): a devourer's
  lotulis hit him for 10, "Int.Devourer can't touch Terrannus: Protection from Evil keeps an intellect devourer
  at bay", his HP stayed 52/64.
- **Power Word Kill** on a devourer of 70 HP: "now 0/70 HP (-70)", killed.
- **Magma Blade** (Thy'rokh made a druid, `setup.py`'s druid version, though the USE screen still said CLERIC;
  the level-4 page, 212,79): "Magma Blade on Thy'rokh", the blade in his hand (item 210). Next turn it hit a
  devourer for 1 and its spell went off ("saving throw vs Mons316 from Thy'rokh ... failed"); the blade still
  held after (`ravitems.py 2`).

**Water:** no new area.
