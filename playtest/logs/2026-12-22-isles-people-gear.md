# 2026-12-22: the Grey Isles' foes carry their gear

Under test: branch `claude/isles-people-gear` on the Acts 2 to 4 ship branch, Shattered Lands in DOSBox 0.74 with the
Loader's patched game. Save `temple-saved` (the party at levels 5 to 6, AC -2 to 4), autosave and quick save off.

**Before.** A build of the whole Isles set listed every new person's pack: nobody carried anything. Our figures start
with an empty pack (`isles.creature`), and the builder refused loot on anyone not hostile. The slave pens' templar
(object 37), whose fruit the user remembered, carries four Guavas and Grapes in his pack every game: the game doesn't
roll for them.

**The raid.** `startat.py 1 3 56`, day (`clockset.py 273600`: the raid never comes at night), then west over the
Cliff's edge into the Far Sands: the raid roll came up on the first daytime entry. `startat.py 19 100 42` put the party
beside the runners ([img](img/2026-12-22-isles-people-gear/runners-before.png)). `autoplay.py` let Computer Control fight.

- "Fight over: 2 rounds, 8 kills; the party dealt 180 damage and took 7." Easy at this level, as before
  ([balance log](2026-12-21-isles-act-1-balance.md): 3 rounds, no damage at level 5).
- The runners attacked three times a turn (two claws and the bite, `islesrules.SILT_RUNNER`). The leader swung his
  Bone Long Sword (a natural 20 on Finster for 7: 1d8 [8] -1 bone) and showed AC 5 with the shield. The spearmen
  attacked with their Bone Polearms. Nobody threw a javelin: the spearmen were already beside the party. A monster's
  sheet (race 12) uses the weapons in its pack.
- `bodyitems.py`: three bodies with an Obsidian Javelin (type 185, value 50) and a Bone Polearm, the leader's with
  Grapes, a Bone Long Sword and a Wooden Shield, two with a Guava. `simloot.py 170`: "Cromwell takes Obsidian
  Javelin, Bone Polearm"; the javelin's picture in his pack, beside the polearm
  ([img](img/2026-12-22-isles-people-gear/javelin-in-pack.png)).

**USE screen.** From the spells page (the eye on a member, `talkat.sh`-style), the bottom bar's first icon (52,172)
opens VIEW CHARACTER and the second (76,172) the items page.

**Second build: the bite, the short sword, AC from armour.** The user asked for a bite on the spearmen and leaders, a
short sword for the leaders (a layout copy of the bone long sword, 1d6, value 10), and the guards' and captain's AC
from the armour they wear: their sheets now say AC 10, and they wear leather chest, arm and leg armour; the captain wears
a second Inixhide (a layout copy of Leather Chest Armor, +1, value 6,000) with leather arms and legs.

- The pens' guard: `startat.py 24 99 64`, his talk, then the party attacked. The dice log showed him at "target AC 7"
  (10 less the three leather pieces). `bodyitems.py`: Bone Polearm (worn 5, in hand), Leather Chest Armor (worn 1),
  Leather Arm Armor (worn 3), Leather Leg Armor (worn 10) and two Guavas: the game put on all of it.
- The raid again (day, over the Cliff's edge, the roll came up on the first entry; `startat.py 19 100 42`): "Fight over:
  2 rounds, 8 kills; the party dealt 151 damage and took 7." A spearman struck twice with his Bone Polearm and then bit
  (a third attack with no weapon named): the bite lands beside the weapon. The leader died before his turn.

**Third build: one weapon blow.** The book gives an armed runner one blow by weapon; the sheet's weapon rate was all
sets added up (4 halves), so the spearman struck twice with the polearm. `islesrules` marks the spearman and leader
`armed`, and the builder sets the weapon rate to the first set alone. The raid again: "Fight over: 2 rounds, 8 kills; the
party dealt 139 damage and took 3." A spearman: one Bone Polearm blow, then the bite. A bare runner: claw, claw, bite, as
before. The leader died before his turn again.

**In the arena** (the arena thread, on this branch at c71e83d5a, the second trip): the spearman struck once with his
Bone Polearm (1d10), then bit K'ratchek for 4 (1d6); the bare runner made three attacks, a claw hitting for 1 (1d3).

**Abilities.** The house's real soldiers have the Arena Guard's abilities (17/18/18/12/16/12, the user's pick). The pens'
guard showed "target AC 3" (10, less 3 for leather, less 4 for DEX 18) and "+2 DEX" on his initiative.

**Fourth build: the Loader's own weapons** (after the docs review). The javelin and short sword are now the Loader's
obsidian javelin (type 152) and bone short sword (type 118), not new types, so weapon specs count. The raid (two reloads
for the roll): "Fight over: 2 rounds, 8 kills; the party dealt 161 damage and took 0." The leader struck with the "Bone
Short Sword (1d6)" once, then bit; the spearmen one Bone Polearm blow, then the bite. `bodyitems.py`: "Obsidian Javelin
type 152" on three bodies, "Bone Short Sword type 118" in the leader's hand (worn 5). A `startat.py` box run out
("no free trigger record") strands the party: reload rather than repeat the crossing.

**Not played.** The captain in a fight (his house is friendly unless the party turns it): the build lists Inixhide
(AC 1, +1), Leather Arm and Leg Armor, sheet AC 10, so AC 6 worn. The house guards (the same sheet and gear as the
pens' guard), the ssurran raiders' fruit, the leader's short sword and bite, a thrown javelin, movement 48 against a
slower party in open ground.

**Water.** Nothing new: the Far Sands' camp is as before.
