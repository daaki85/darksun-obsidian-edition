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

**Not played.** The pens' guard, the house guards and the ssurran raiders with their new loot: the builds list it
(a Bone Polearm on each guard, a Guava or Grapes on some), and the guards are human sheets, which the game arms from the
pack. A thrown javelin. Movement 48 against a slower party in open ground.

**Water.** Nothing new: the Far Sands' camp is as before.
