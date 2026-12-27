# The psionic bracelets

Under test: branch `claude/psionic-bracelets` (ravobjects "mind_bar_bracelet"), Wake of the Ravager in DOSBox. Shattered Lands has
psionic scrolls instead.

## What there is

The sequel makes sixteen bracelets, objects 31400 to 31416 (no 31415). Every script, map and pack was read for them:

- **Found by a player**: Inertial Barrier, Lend Health, Biofeedback, Ego Whip, Share Strength, Detonate, Graft Weapon, Project
  Force, and 31412 in a niche of the crypt with a star fruit (GPL 18 at 2CFh).
- **31412** holds power 108h, Mental Barrier. The clue book names Mind Bar for that niche and in its list, and Mind Bar is the
  next power, 109h: a slip by one. Now it is Mind Bar's.
- **In Limbo alone (RGN0FF), so nobody finds them**: Flesh Armor (31403), Animal Affinity (31407), Energy Containment (31408),
  Intellect Fortress (31410), Life Drain (31411), Psionic Blast (31414), Synaptic Static (31416).

## Played

Save `ravager-roost`, two of 31412 given by `startat.py --run` (39h), carried by Ar'Anda.

- Its box says 6,000 and shows the power; a right-click on that says "MIND BAR: Gives Psionicist 75% magic resistance to
  mind-affecting spells such as charm and feeblemind."
- A click on it uses the bracelet up and teaches the power. A second one: "PSIONIC MIND BAR ENHANCED TO 2".
- All seven of the others given the same way (31403, 31407, 31408, 31410, 31411, 31414, 31416): each has its own colour and
  its box names the right power. Three were used up by a click on the power's picture.
- They are placed by ravgear's WHERE where Daaki chose (2026-12-27): 464, 139, 3089, 533, 290, 537, 527. In a new visit to
  the crypt (43h) the body at 92,14 held 31408 with its own things (read from memory).
- The fights with the six who carry one were played on [2026-12-27](2026-12-27-bracelet-carriers.md). **Not played**: the niche itself, and Recompiled (a changed data file, no program code).

Learned: a script's 39h (1, -object, the leader, 9999) through `startat.py --run` puts any object in the leader's pack.

Water: none, no new area visited.
