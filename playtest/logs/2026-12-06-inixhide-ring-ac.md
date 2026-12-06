# Inixhide looking like only 1 AC (2026-12-06)

**Report** (Daaki, a video on Dark Sun Recompiled's wide inventory): Gerakis's AC goes from 5 to 4
when he puts on Inixhide (Leather Chest Armor +1), whose item box says "AC bonus 2". He wears a ring.

**Build**: obsidian-edition at 08c57a0, DOSBox 0.74-3, the save `arena-celgor-user` (Daaki's own party).

**Steps and what was seen** (inventory AC line, each read after Escape and I again):

1. Gerakis (half-giant gladiator 3, DEX 15) in leather chest, arms and legs, no ring: **AC 6**.
2. `itemplus.py 28 1` (his Leather Chest Armor made +1): **AC 5**. The +1 counts: the leather +1 gives
   2 in all, as its box says.
3. `ring.give_ring(gd)` (the arena's Ring of Protection +1 into his backpack), worn on the left hand
   (clicks 195,27 then 65,110): **AC 5** with the chest +1.
4. `itemplus.py 28 0` (the chest plain again), the ring still on: **AC 5**.

**Cause**: not a bug in Inixhide. The mod's AD&D rule for rings of protection (FEATURES.md, the
protection rules; DSCLOG's PROBE_RING_AC, `GameData.attack_ac`) gives a ring no AC over magical
armour. Wearing Inixhide with the ring gains the armour's 2 but loses the ring's 1: 1 better than
plain leather with the ring, which is what the video shows.

Water: none new (the arena's gate, as before).
