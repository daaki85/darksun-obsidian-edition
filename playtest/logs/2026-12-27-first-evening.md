# The first evening, step by step (2026-12-27)

Under test: nothing changed in the game. Every step a beginner does in the first evening is played as a beginner would do it,
for the new manual page "Your first evening": each click and key, and what the screen says. Both games.
Builds: mod claude/second-patch 5528edc5e, then 7acc1f22f (3.0.1 before its release); Dark Sun Recompiled claude/second-patch
4973ac9, then 33a760b (claude/squares-key). Wide view 1920x1080. No memory edits, but for the fight lost on purpose (1 HP each).
**Second round, 17:20 to 18:35Z**, along the shortened manual (codex/manual-fresh-read 561bbe38b): mod claude/first-evening, Dark Sun
Recompiled claude/second-patch c335725 with claude/ground-layer-trial ff26841 (the far clicks). What it showed is below, game by game.

## Shattered Lands
- The game's title menu comes after one click: START GAME, CREATE CHARACTERS, LOAD SAVED GAME, EXIT TO DOS. START GAME
  with no party: the king's order (14 s), three gladiators at the gate (8 s), black, the arena. Nothing to press for 45 s.
- A box goes away with a click anywhere, Space or Enter (all three tried on the Announcer's).
- Show fight: 13 rounds in about 20 s by itself; Celgor won. Autosave ("Auto 15 Macro, 08:12 fight").
- The pointer, right-click by right-click on bare sand: walk arrow, an arrow with a red bar, an eye with a red bar, walk arrow.
- "Step forward": inside the bone fence nothing starts, 20 s waited. The way on is the bone gate at the bottom of the fence,
  and the combat log lies OVER it: L hides the log. Out of the gate the Announcer speaks and the fight starts.
- First fight: 3 Sligs and a Screamer Beetle, 4 rounds with Tab and Enter, 10 damage taken. One fight only on this visit.
- K'ratchek (throws): the attack pointer is an arrow, and the click throws from where she stands, 3 times; the turn passes by itself.
- Gerakis: a click with the walk arrow on an enemy walks up and strikes; the enemy goes black under the pointer, with the chance over it.
- U: the USE screen. A spell's name shows below; right-click it for what it does; MAGE turns to CLERIC, then PSIONIC. A click on the
  spell brings the map back with a ball with a red bar as the pointer; over somebody it can be cast on, the pointer is the spell's
  picture. A friend whose picture lies over the enemy blocks it ("not a creature that spell can be cast on", in the log only).
- Q: END K'ratchek's MOVE with GUARD, WAIT, END TURN; Escape closes it. W waits at once.
- The eye on an enemy: HP, AC, THAC0. The box closes with a click beside it, NOT with Escape (2 tries).
- R does nothing at all on Dark Sun Recompiled: the program keeps its keys to itself, and the Loader looks for R in the BIOS keyboard
  buffer (0040:001E), which stays zeros there. In DOSBox it works. Mended in runtime/bios.c (below).
- After the fight: the Announcer, "The crowd throws money down to you.", "Yell something back at the Announcer?" (1. Yes, 2. No:
  a click on the line, or N), then "Go back to the pens". The bone gate stands open again. Coins: the eye on them, one click, "YOU FIND 10$".
- I: a click takes an item in hand; the places it may go light up yellow; a click there puts it down. The bar below names what the pointer is on.
- **The bout's length decides what follows** (script 3 at 0 to 66, read in script 2 at 3019 to 3478): won in under 120 units of the
  game's clock (two rounds), "That was too easy" and a second group at once (2 Sligs, 2 Daggorans, a Strine: 27 damage taken); over 240,
  "The crowd yawns". Between them the crowd throws money. Seen: 2 rounds and 4 rounds.
- **"Go back to the pens" starts a clock of 60 units**, then a much harder group is sent (2 Wild Muls, a Defiler, Sligs, a Daggoran;
  another time 2 Tohr-kreens, Silt Runners, a Sand Howler). With the walk arrow up the clock runs about 1.7 units a second, standing
  still too: some 35 seconds. Under the eye and in a window it stands still (694 and 694 after 6 s; U the same). So the coins cost
  nothing with the eye up. Caught twice while walking to the gate; F9 and Enter in that fight brought the save before it back.
- The way out: the gap in the bone fence, H, the dark doorway in the wall. On this build clicks high in the wide picture answer NO PATH
  FROM HERE (mended on Recompiled's claude/ground-layer-trial): the doorway took three clicks and the time ran out.
- The first arena trip's monsters leave nothing to loot, only the crowd's coins. A body (the second trip's people) opens a wooden box: T.
- A level gained opens CHOOSE A SPELL: resting on a picture gives its name ("LEARN MAGIC MISSILE"), a click learns it.
- Kurzak downstairs: a talk with number keys, west with him, "a place to rest down the east hall": east along the hall, south to a door
  (the eye opens it), walk in, the eye on the small fire: 1 Rest for eight hours. From outside the ring: NO LINE OF SIGHT.
- Lost on purpose: when all four are down F9 does nothing, there or at the title; LOAD SAVED GAME, QUICK, the "Auto ... fight" line, LOAD.
- Difficulty Easy set before the fight: the Sligs came with 9 HP, not 18.
- A party made on the board (mul gladiator, dwarf fighter, human cleric of Water with the Healer kit, half-elf preserver and thief)
  won the first fight with Tab and Enter alone in about five rounds, 11 damage taken.

## Wake of the Ravager
- START GAME, one click skips the story, the girl's four answers all lead to the same fight: four Draxans (60 to 70 HP) in the house to
  the left. No autosave before it: a lost fight is played again from START GAME, a minute.
- Six fights. Plain attacks: one member dead and 147 damage, then a win with Thy'rokh at 7 of 72. Ar'Anda's Fireball (U, LEVEL twice)
  while the four stand together and Terrannus's Hold Person (U, LEVEL once; up to four targets, by click or by Tab and Enter): won in 2 or
  3 rounds with 10, 52 and 53 damage taken. Fireball's pointer has a ring of dots as wide as the blast; where it can't go, NO LINE OF SIGHT.
- **Enter did nothing on an enemy behind the open combat log** (about 11 presses in two turns; L away, and one press attacked): mended on
  claude/enter-under-the-log, played on a build with it, one press attacks.
- The inn: north up the street, the first alley on the right (a beggar at its corner), the house with the red roof on its south side.
  Reyhan rents a room (25 coins a night); east along the corridor, the second doorway, the eye on the fire: the party rests at once.
- Water: none noted in either place.

## Shattered Lands, second round (with the far clicks)
- **A party made on the wide board**, step by step as CHARACTERS.md now has it: painting (left next, right before), class (a second click takes it
  back), the list below the classes (its last line turns the page: KITS, spheres, disciplines), the die, the name, DONE. DONE is dim until class,
  discipline and sphere are picked. After it: CHOOSE A SPELL, PICK A PSIONIC POWER, the weapon window. Every new character is TRUE NEUTRAL.
- A click skips the opening. First fight: 6 rounds, "The crowd yawns", so no coins on the ground.
- **The way out worked the first time**: gap, H, doorway, Yes, from clock 1184 to 1213 of the 60 units. No NO PATH FROM HERE.
- Cure Light Wounds from the USE window; armour put on (I, the piece, the face, a place that lights up); Kurzak at the gate, the hall, the door,
  the ring of stones. At the rest Shandra cast Cure Light Wounds (3) and Cell Adjustment (4), "The party rested 8 hours."
- F5 "Quick - 15 Macro, 16:22" on QUICK, F9 and LOAD bring it back. Gilal talks after a click on the lips; the arrow under MORE shows more replies.
- **After a hit, everything in the USE window is crossed out for that round**, spells and psionic powers alike (Pethius, hit for 3 before the turn: four
  powers crossed; the same member in a round without a hit: one). The manual said it of spells only.
- **Lingering in the arena**: after some 40 seconds "These gladiators wish to fight again!", with two Tohr-kreens, two Silt Runners and a Sand Howler. A
  party that only ended its turns was down in a few rounds.
- While a save, the pens or the title loads, the wide window is one flat violet colour with the hourglass, for up to 7 seconds with software drawing.
- Once **I** didn't close the inventory right after a piece of armour was put on; not seen again in five tries.

## Wake of the Ravager, second round
- The first fight with Fireball once: 20 damage with two saves, won in 3 rounds, 115 damage taken. Terrannus, hit before the turn, had every
  spell crossed out.
- Right-click order on the map: walk arrow, weapon, eye. The eye on a body opens a bone frame with its things, **T** takes all ("Ar'Anda takes Torch,
  Wooden Bow, Stone Lotulis, Bone Brigandine Armor (3), Wooden Arrow"). Armour on Gerakis: AC 5 to 4. Esc closes.
- The arch at the top left opens the last party window; the plate beside that window's arch opens the GAME MENU; Saves has LOAD, SAVE, RESTART.
- **A party brought over** (the Loader's button; from the program's own window it is Obsidian Loader): the file window shows only file names, so a beginner
  can't tell which save is theirs; then a question, about 14 seconds, and the list of what came. In Wake: CREATE CHARACTERS, a right-click on
  an empty place, ADD, a name, the ADD button, four times, the arch at the lower right, START GAME. All four stood in Tyr with their levels and gear.
- Water: none noted.

## For the next one
- Fireball's click must wait until the USE window is open (1.5 s after U); a click before that lands on the map.
- The transfer's steps and places are in the guide's recipes for [the sequel's controls](../RESEARCH-RAVAGER.md#its-controls).
