# 18 December 2026 · Isles profiles and the round 7 services

DOSBox on private X displays, watchdogs and the Loader's dice logs.
I used copies of fresh-sl (41 to 2, then 1) and fresh-wotr (50 to 53).
Only disposable copies were quicksaved. No save after a test edit to
a character, an effect or the clock. No changes to the original games.

## Book profiles

See [models and citations](../../reports/grey-isles-stats/README.md).
These are isolated mechanical fights, one opponent per test, without
treasure rolls or permanent encounters. Use the ledger for encounter
sizes and treasure in a story. Put the actors beside the arrival,
name each for the test, and give Dirssa a menu of fight-by-group
answers. Give each target its own group. Start a fresh fight after
every reload. Use Look before the fight. For the two disguises dismiss
the additional page. The pictures pair Look with a combat frame and
the Loader's readings, including initiative where there was no attack.
A fight can end in flight, a kill or a reload. These are checks of
identity, records and combat entry. They do not establish that every
special attack fired.

* SL [1](../../reports/grey-isles-stats/sl-1.png) · [2](../../reports/grey-isles-stats/sl-2.png) · [3](../../reports/grey-isles-stats/sl-3.png)
* Wake [1](../../reports/grey-isles-stats/wotr-1.png) · [2](../../reports/grey-isles-stats/wotr-2.png) · [3](../../reports/grey-isles-stats/wotr-3.png)

Dirssa first read 13/36 HP and MR 50 because Kivssan shared his
sheet ID. Separate identities fixed it. Sheet slots 16 through 5
filled before the last figure appeared. Repeat with a smaller roster.
SL kind 17 also added deadly poison. Rechecked Kivssan with kind 8
and the two masks with kind 24. The last run clears inherited casting
lists. The captures span these iterations.

## Services

Start with reports/round-7/sl-use.json or wr-use.json. Put the lever
at 920,776 and the healer at 968,776. Add a Matriarch merchant at
920,856 stocking the cure. Give a saleable weapon along with the
device (1012 or 602). Use the ledger's Guard, Patriarch, Matriarch and
Warrior profiles in both games. The guard has the armour and harpoon.
Give the warrior a harpoon and group Raiders. The water point at
1048,808 gives narration. No jug or waterskin found here.

* For Wake, replace the substitute crate with fountain 2951. Rebuild
  with floors 56 and 58, removing the template objects each time.
  Compare daylight and ravclock.py 23. Restore the clock before exit.
* Make row 47 a wall from 43 to 79 with the door at 62. Look, Use,
  speak to the guard, take the device, then Use again. In both games
  the leaf changed and the party went north. The SL leader reached
  1000,728 and Wake's reached 1016,744. The lever also moved the same
  leaf without a key. SL Use closed it again. Wake's lock bit and
  leaf state did not agree with my initial test of bit 1. A temporary
  saved counter verified opening and closing. The combined version uses
  the native bit 0 test and private leaf pairs verified in the
  [parallel run](2026-12-18-area-round7-followup.md), freeing that counter.
* Choose Yes at the healer. SL refused a party at 0. For the disease
  test put an untimed effect on member zero (SL 13, Wake 27) as
  addeffect.py does. SL test HP 7, with the existing two druids'
  levels temporarily raised to 7. Wake used its existing party.
  SL 35 → 30 ceramics, Gerakis 7 → 54. Wake 5000 → 4995,
  Terrannus 1 → 64 and Gerakis 143 → 165. Both logs said Diseased
  ends on the patient. With level 2 druids SL healed HP but kept
  disease. Poison was lethal in that low-level test. The offer uses
  normal rest cures. Reload the untouched test save.
* S, Take It. SL 35 → 62 for the bone long sword. Wake 5035 → 5050
  for the wooden double spear. S again found nothing. Ordinary Sell
  offered zero for the old quest device. With value 9999 both logs
  printed I COULDN'T SELL THAT and the item stayed with the party.
* Choose a safe fire pit at 872,808 and an exposed camp at 888,856.
  Set Raiders to peaceful and the chance to 100. Use on the safe pit
  advanced SL time 1354 → 30154, Wake 323 → 29123. The exposed one
  rolled initiative against Raider in both. In the first trial the
  Wake raider withdrew after round two.
* Retested a second use. Wake's grid byte went from 192 to 0 to
  192 and the door changed from wide to narrow to wide again. SL
  changed the leaf too. SL's anchor cell alone read 192 in both
  states, so use the picture and the leader's feet to check passage.
* For the combat check put the warrior at 984,840, closer to the
  party. SL Raider hit Cilla for 10 (1d8 roll 6 plus 4). Wake Raider
  rolled a natural 1 against Gerakis. Both logs give THAC0 17.
  In these trials the camp script starts combat. The peaceful
  placement has a costume only. The harpoon does not replace the
  book attack or add a held inventory item.
* For the friendly walk only, add a temporary test sequence to the
  lever's open action. Remove the guard and recreate the same private
  object at 55,52 (5Eh, 25h). In SL set field 75 to 8 by 40h as
  in Celgor's walk. Order 3Ch to 64,52, register the 6Fh arrival
  notice and leave Look. Clear the path through row 52. Both guards
  moved wearing the scale and harpoon. The party got in the way
  in SL. Move the party aside. Both logs recorded the arrival.
  No test walk was added to shipped scripts. After the shop sale
  only the device remained in the backpack. The friendly costume
  added neither gear item.

[Guard and raider](../../reports/grey-isles-stats/walk.png) ·
[Camp](../../reports/grey-isles-stats/camp.png) ·
[Door](../../reports/grey-isles-stats/doorways.png) ·
[Fountain](../../reports/grey-isles-stats/fountains.png) ·
[Healing](../../reports/grey-isles-stats/healing.png) ·
[Sales](../../reports/grey-isles-stats/sales.png)
