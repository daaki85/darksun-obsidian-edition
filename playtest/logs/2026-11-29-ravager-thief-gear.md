# 2026-11-29: thief gear in Wake of the Ravager

**Under test**: DSCLOG2's THIEF GEAR (branch `claude/ravager-thief-skill-items`): what a thief wears adds to its
skills as in Shattered Lands (a belt +5 to picking pockets and opening locks in the game's own rolls and the
inventory's numbers; a cloak +10 to hiding and boots +10 to moving silently on the inventory, no more than 95; the
Cloak and Boots of Elvenkind 95), and the item box's line; and the user's two extras for the sequel's own items
(its Boots +20 to moving silently, its Gloves +3 +10 to climbing walls).

**Build**: DSCLOG2.EXE built from the branch; the sequel started with `ravload.sh ravager-after-ambush` (the
Loader's copies), `ravdice.py` attached (the Loader's rules in the header). No save made; every edit put back.

**Steps and what was seen**

1. Ar'Anda (member 0: preserver 6 / psionicist 6 / thief 7, elf, DEX 21), her inventory (I, her portrait): PICK 90,
   LOCK 74, TRAP 65, SLNT 85, HIDE 73, CLMB 94 ([before](img/2026-11-29-thief-gear-before.png)).
2. Test edit (`ravitemset.py`): her dagger a cloak (type 28, slot 12), her sling a belt (type 0, slot 5). After
   another portrait and hers again: PICK 95 (90 + 5, at most 95), LOCK 79, HIDE 83, SLNT 85 (no boots)
   ([belt and cloak](img/2026-11-29-thief-gear-belt-cloak.png)). The cloak's box: "Hide +10".
3. The cloak made the Cloak of Elvenkind (121), the belt the Boots of Elvenkind (122, slot 13): HIDE 95, SLNT 95,
   PICK 90 and LOCK 74 again; the box "Hide 90-95%" ([Elvenkind](img/2026-11-29-thief-gear-elvenkind.png)).
4. After the rebuild with the extras (the sequel restarted): the dagger made the sequel's Boots (44, slot 13, power
   327), her long sword the Gloves +3 (type 42, right hand): SLNT 95 (85 + 20, at most 95), CLMB 95 (94 + 10);
   the boots' box "Silent +20" ([boots](img/2026-11-29-thief-gear-boots.png)), the gloves' "Climb +10"
   ([gloves](img/2026-11-29-thief-gear-gloves.png)). The Loader's numbers for her, `RavGameData.thief_skills_now`
   on the running game: pick 90, lock 74, traps 65, move silently 95, hide 73, climb 95, the panel's.
5. Items put back from their records as read before the edit; DOSBox and the dice log stopped.

**Not played**: the game's own lock and climb rolls with a belt or the Gloves (no script check reached from this
save): BELT_SITE's bonus is run in the emulated CPU (tests/test_ravthiefgear.py). The Loader's hiding rolls in a fight
with the Boots: tests (LoaderGearTests). Shattered Lands: unchanged in DSCLOG; the Loader's `boots_quiet` and
`climb_gear` give Shattered Lands' numbers (10 and 0: tests).

**Water**: no new area.
