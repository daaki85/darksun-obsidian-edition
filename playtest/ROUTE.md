# The route through the story

Part of the playtest guide ([PLAYTESTING.md](PLAYTESTING.md): read its startup procedure before any in-game test). How to get the party somewhere
in Shattered Lands' first hours: a new game, the arena, the slave pens, Kurzak's call and back to the arena. Tools: [TOOLS.md](TOOLS.md).

- [A new game](#a-new-game)
- [The arena (region 2Ah)](#the-arena-region-2ah)
- [The slave pens (region 29h)](#the-slave-pens-region-29h): [arriving and following Kurzak](#arriving-and-following-kurzak),
  [the way west, the stalker pen and the grate](#the-way-west-the-stalker-pen-and-the-grate),
  [resting and Kurzak's call](#resting-and-kurzaks-call), [into the arena from the pens](#into-the-arena-from-the-pens),
  [Kalzith](#kalzith), [Alagorn's stories](#alagorns-stories), [Pehtucl's chest](#pehtucls-chest)
- [Water for resting](#water-for-resting-an-idea-for-later): where water is in both games

Places in the form (1816, 440) are map pixels, and squares are 16 pixels: square (99, 32) is map (1584-1599, 512-527). Screen points are in the
game's 320x200. A shot is 320x240, so a point at shot y is at game y = shot y / 1.2.

## A new game

A new game (`start.sh`, then `topartyfight.sh`: START GAME, the ready-made party, the opening, the step forward) ends in the arena's first fight
(region 2Ah), with the party at about (488, 424). To go on to the pens, all in the background with a Monitor: `start.sh`, `topartyfight.sh`,
`arenawaves.sh`, `leavearena.sh`, about 30 minutes, 25 of them in the arena.

- **The opening's show fight**, Celgor the Defiler against a Rampager, isn't the party's: leave it be. With the Loader's Celgor switch (settings key
  `kalzith`, on by default) Celgor wins about four shows in five. `topartyfight.sh` goes through either ending.
- **Who is the pens' defiler** hangs on that show, in the game's number 138 (`gameflags.py n138`): 5 when Celgor won and went to the pens, 2 or 6 when
  he died, and then the pens have no defiler and no scroll shop ([log](logs/2026-12-14-celgor-replaces-kalzith.md)). A save from before 2.21.5 has 138
  at 0: the Loader takes its defiler, Kalzith, off the map at the load and sets 138 to 7 ([log](logs/2026-12-20-kalzith-gone-on-load.md)). So
  `selling-junk-user` and the other old pens saves have none. Load `selling-junk-celgor` (138 at 5) for a test that needs one.
- **The step forward**: the party waits at the gate (488, 168-184): "Gladiators: Step forward, into the arena!". One step south takes it to (488, 232),
  between the gate and the bone wall. The game brings it into the arena (488, 424) and starts the fight once some game time has passed, and each click
  passes time: keep clicking south until `fight_on 1`, about 8 clicks.
- **The waves**: `(sh arenawaves.sh && sh leavearena.sh)`, in one go. The first fights every wave with fightout.sh, clicks the messages between and
  answers the YES/NO question N; the second must follow at once (below).
- **The first bout can fail to start**, now and then: topartyfight.sh ends "NO FIGHT" at (488, 232), and more clicks south don't start it. Restart
  (`start.sh`) and try again before digging ([what is known of it](HISTORY.md#the-arenas-first-bout-that-didnt-start)).

## The arena (region 2Ah)

- Several waves (Sligs and a Screamer Beetle; Sand Howlers and a Tohr-kreen; ...), then "The
  crowd is awed...", the Announcer, and "Yell something back at the Announcer?" (N), then
  "Attention gladiators: Go back to the pens to heal your wounds." After a repeat fight it may
  say only that, with no YES/NO question (arenawaves.sh stops at either).
- **Staying sends another fight, every time**: "Go back to the pens" starts 60 units of the game's clock (`gameclock.py`), some
  35 seconds with the walk arrow up; under the eye and in a window it stands still, so take the coins with the eye. Then "Since you will not leave, you
  must fight!", "If you don't want to return to the pens, then you must want another fight!" or
  "Excellent! These gladiators wish to fight again!" and a wave (Silt Runners, a Screamer
  Beetle...), each able to bring a level-up screen, and "Go back to the pens" again, until the
  party leaves. Leave at once, and don't walk south or east first.
- **Out of the arena** (`leavearena.sh` does all of it):
  1. After the last fight, drag the view north (scroll.py) until the ground inside the wall (488, 232) shows, and click it: the party walks round into
     it by itself. Don't stop at the stone wall or stay outside it, as more monsters are sent.
  2. Click the gate strip (488, 184): "This corridor leads down to the slavepens. Do you wish to continue? (Answer Yes or No)". **Y**. An N turns it
     down, and the question comes back only on stepping off the strip and on again.
  3. The party comes out in the pens (region 29h) at (1816, 440).
- **The strips in the scripts** (MAS 42's move triggers): the gate strip, squares 28-32 at row 11 (map x 448-527, y 176-191), runs script 3 at 73Eh.
  With flag 11 set (by script 2 at BB8h) and local 32 at 0 it takes the party to the pens (region 29h, 113, 27). Squares 5-7 at rows 30-32 run
  script 3 at 6B4h ("Gladiators escaping! Guards! Sound the alarms!"): avoid them.
- **The arena's people are made at its first visit** ([log](logs/2026-11-10-scar-bout-gear.md)): a save made past the first bout (every kept save but
  `pens-new-chest`) holds Scar and his henchmen as they were made then. So a change to their gear (worldgear's gifts for objects 87 and 229) shows only
  in a new game. The route for it: a new game through the arena, Goodbye to Kurzak, `follow.py 29`, `setcount.py 4`, the fire room and its rests,
  `toarena.sh`.
- **Scar and his henchmen live in the pens** (`RGN29.GFF`'s entities 341 for Scar, 306, 346, 347 for
  the henchmen, object 229): on Scar's trip script 137 (at CC4h) moves "object 229" to the arena (2Ah, at
  11, 32), finding them by the creature record's object (+6, negated), which a save keeps. A henchman
  of another object stays in the pens (2026-12-08: a clone, 2611, left the bout two henchmen).
  `kincheck.py` lists the things and creatures of each object.
- **The bouts to come**: `setcount.py 4` makes the next trip Scar's. His bout opens with his talk: 5 ("No more talk. I'm committed.") fights. The visit
  after his death is the champions' bout.

## The slave pens (region 29h)

### Arriving and following Kurzak

- Through the gate the party comes out at (1816, 440) and Kurzak meets it ("These are the
  slavepens. I'm Kurzak, leader of the guards. Follow me. I'm here to lead you to your cell."; his
  menu: help me escape or I'll kill you, about yourself, the half-giant, escaped slaves, the exits,
  Goodbye: "Get moving! I gotta get back to work."). `pens-after-arena` was saved a little further
  on, in the corridor at (1672, 344) with Kurzak beside the party.
- **From the save, follow Kurzak**: `python3 follow.py 29` keeps walking the party beside him (object 29). He walks his route a waypoint at a time (141
  at 0h: squares 99,25 then 99,31...), and at each waits for the party within 4 squares. At (99, 32): "All right, go through the door. There's a place
  to rest down the east hall. I'll come get you when it's time for your next fight. If you want to fight before that, knock on the door."
- **The corridor is shut on the west**: it runs on to (1352-1400, 344) and a gate at squares (81, 20-21), map (1304, 320-351), with the gold post west
  of it. No script opens those squares ([its look box](#the-way-west-the-stalker-pen-and-the-grate)).
- **Into the pens**: Kurzak's "door" is the entryway south of where he stops, squares (99, 33-34), map (1592, 536-551), open once he has led the party
  there. Through it is the east-west hall (rows 35-37, columns 90-115), with the cells south of it, and "the east hall" (the campfire) down the passage
  at columns 112-114. `route.py 1592 584` walks through.
- **That entryway is the pens' main door**, and the only way between Kurzak's stop and the south passages
  ([log](logs/2026-11-11-doorway-blocked.md)):
  - Its leaves are objects 2145 and 2146, at (1571-1611, 559). Map record +12h bit 08h is open (20h or 10h shut), and +17h is the frame (07h the
    spiked gate, 04h open). Square (99, 34) is the one that shuts.
  - Open, it answers nothing to the look pointer.
  - The game's call opens it. `doorwatch.py SECONDS` (in the background) prints the square, Kurzak and Legcrusher at each change. If the leaves are
    open and the square shut, the Loader's `kurzakdoor.py` opens the square after 10 game seconds ("Kurzak's door: open, but its doorway was barred
    on the map; opened").
  - **A door action (22h, 2) is no way to open a door from a script line**: put before Kurzak's line it shut the open door.
- **Knocking on the main door** ([log](logs/2026-11-29-kurzak-arena-choice.md)):
  1. **Shut it**: it shuts, and the game's number 91 goes 4 to 6, once every member stands at row 39 or below. From `pens-kurzak-door`: `route.py 1592
     600`, `route.py 1816 720` (the east passage), then back to `route.py 1592 584`.
  2. **Knock**: with the look pointer click the spiked gate at (95, 42) of the screen (the party at 1592,584), then the Door box's green button (163,
     80): "This is the main door to the slavepens." Its menu (GPL 137 at 14CEh-1554h) needs number 91 at 5 or more.
  3. **Choose**: 1 "Summon Kurzak! I want to fight!"; 2 "Let me in! Mirlon sent me." (only with flag 512, Mirlon's gem given); 3 "Take me to the Arena!
     I want a fight!" (no Kurzak: straight to "Enter the arena?" Yes/No); 4 "Ah, nothing.".
  4. **After 1 or 2**, "I'm on my way, slave!": put the walk pointer back, and Kurzak comes in under a minute. He says "So, you're ready for another
     fight, are you? Follow me to the arena, slave." (number 91 = 9), or for Mirlon's "Come on then, don't stand around." (91 = 12, 13 = 2: the way to
     Pehtucl).

  The original game said the second whenever flag 512 was set. The Loader keeps the reply chosen in number 137 (`scriptfixes.MIRLON_SENT`;
  `gameflags.py 512 n137` shows both, `512=1` sets the flag).
- **The cells' doors** (2141-2164) have USE (script 138) and ATTACK handlers ("This door is too strong to bash open").

### The way west, the stalker pen and the grate

The way to the grate, from the scripts and the region file, and the cluebook:
- **The corridor gate (81, 20-21) is locked**: the look pointer on the gold post opens a look box titled "Door" whose only live button is the third
  (USE, 116,137): "The door is locked. It appears quite sturdy." Click that message away (boxclick.sh), and put the walk arrow back before walking.
- **The other way west** (`doorpath.py`, with BLOCK="81,20 81,21"): down the east passage to the
  door at (113, 90) (map 1816, 1448; `route.py 1816 1400` stands beside it; it was locked once,
  2026-11-04, with the party straight from the arena and Kurzak followed: check its look box), west
  along the bottom corridor (rows 91-95) through the door at (93, 94), north up columns 34-35 to the
  south hall (rows 66-70), and north at columns 17-20 to the stalker pen's anteroom (its door 16,
  54-56). On the way, two slaves whisper "Is it time to break out yet?" / "Shh, not yet!".
- The stalker pen nearest the north: its door, objects 2163/2164 at (256, 864-896), is barred.
  Using it says "The door is locked. It appears quite sturdy."; attacking it (138:121h) rolls
  RAND(30) against the attacker's STR to bash it open, and the Mountain Stalker (151, at 187,856)
  then hunts the party. A second stalker pen is further south (door 2157/2158 at 255,1087-1119).
- **Opening the stalker pen's door sets off the alarm** (the user): plan for it (the guards come)
  or find another way to the button.
- Button 1281 at (139, 748), the pen's north wall: used from within 4 squares (137:1AE8h, else
  "is too far away to press the button") it sets flag 518 and "hears a click as the secret door to
  the west opens". (Button 1280 at 1335,798 opens another door, 81-82,53-54, only once the monster
  266 at 1264,848 is gone or flag 317 is set; otherwise "presses the button, but nothing happens".)
- **The zombie's cell** (squares 83-87, 49-57; its door objects 2147/2148 at column 88): stepping on 85, 51-58 brings
  the breeze that shuts the cell and sets the zombie (266) loose through the secret door. In the two rooms behind that door,
  the only way in, are a chest and an altar. `startat.py 0x29 86 55`, then `walkto.py 1364 888`, starts it.
- **The grate**, object 1234 at map (46, 86) (square 2, 5), is in the far northwest. Walking onto squares 3-4, 5-6 (map 48-79, 80-111) runs its menu
  (137:29Bh): Pick the lock, Rip it open, Hack the lock off.
  - **The keys**: Pick the lock is there only with a thief in the party. Without one, 1 rips and 2 hacks.
  - **From `saves/grate-user`** (Cromwell leading, beside it): `walkto.py 60 100`, then the Y key, then the reply's number key (`xdotool key --window
    <DOSBox's window> 2`).
  - **Hack** is offered for the first melee weapon in either hand, and the search for one runs as the menu is made, before the question. To take it
    away: `itemedit.py 0 2 slot=3`, then `itemedit.py 0 3 slot=2`, just after loading, puts Cromwell's Bow in the weapon hand and the Axe out. Then
    only Rip it open and Leave are left.
- **The weapon rack** (Thornwall's, object 2599) is at square (48, 34), map (779, 550), in the room
  west of the door at (65, 38-39); from (52, 36) beside it the game has made it. Its contents (map
  object 478 on 2026-11-04): Polearm, Quarterstaff, Polearm, Axe, with Thornwall first once
  Semyon has told of the shipment (flags 756, then 757). `rackcheck.py` reads it.
- **The cluebook's map**: #10 Pehtucl's ambush (Bloodwrath on his body), #11 the stalker pen, #12 the sewer grate (a failed try can be tried again),
  #15 the campfire.

### Resting and Kurzak's call

- **The fire room** is off the east passage, its door at square (115, 53), map (1848, 856). In it is a small fire ring among haystacks, at about map
  (1931, 856). `ringrest.sh` rests there from `pens-fire-count4`.
- **To rest by hand**: put the walk arrow away for the eye, press slowly on the ring, and answer its menu with **1** ("THE PARTY RESTS", hit points
  full). The fire is lit, the party walks to it, and "rests 8 hours" lines come in the dice log. That takes about 10 seconds: wait 14 before the next
  click, or the press is lost.
- **Kurzak's call** comes after two or three rests and a step ("Gerakis! Get up here! It's your turn in the arena!"). **Answer it quickly**
  (`toarena.sh`, up to the arena). If the party dawdles, he runs out of patience ("That's it! Time's run out!"), and the alarm and a fight with every
  guard follow ([as it went twice](HISTORY.md#the-pens-kurzaks-patience-and-the-alarm-fight)).
- **Merzol's hay** is the east hall's object 2264 at (1908, 675), a haystack (137:F5h). From `pens-fire-count4`, `route.py 1880 700` puts the party
  beside it (camera 1664, 640: the hay on screen about 244, 30). Merzol (object 180) stands within the script's 6 squares, so searching it brings his
  warning, or first the two rolls of the party's thief to go unseen (`dsloader/haysneak.py`). Use it: the eye, a slow press on the hay, its look box's
  third (green) button at 172, 69, then `y` to "Search the haystack?". A warning's "Look in the hay anyway?" takes `n` to leave it
  ([log](logs/2026-12-06-haystack-sneak.md)).
- **The fire room's door**: closed, it is the gold pole; **a look click on an open door closes it**, so check a shot before clicking a door. With the
  door open, the walk arrow on the room's floor (screen 240,160, camera 1656,720) takes the party in.
- **In a new game its door is shut**: from `route.py 1832 856` (camera 1656, 720) the eye on the gold pole at screen (198, 112) opens it, the walk arrow
  at (240, 160) goes in, and the ring is at screen (276, 134) (ringrest.sh's 203, 88 is for camera 1728, 768).
- **The alarm fight on purpose**: `toalarm.sh` (loads `pens-after-scar`, records the sound, raises Cilla's thief level in memory, walks to the fire
  room), then `restalarm.sh` (rests, then waits Kurzak out). About 15 minutes in all, in the background with a Monitor.
  - **toalarm.sh can stop short at (1832, 856)**, outside the fire room, its last walkto saying NO PATH FROM HERE with the door open: click the floor as
    above.
  - **The pointer must be the eye before restalarm.sh**, or no rest comes ("rests: 0") and the click on the ring can fall on a member: `pointer.py
    look`.
  - The alarm sends wave after wave, with `fight_on` 0 only a moment between them. fightout.sh stops "DONE" there: run it again.
- **No call from Kurzak after a rest** (logs/2026-11-11-arrows-sound-and-no-call.md): check flag 497
  (`state.py 497`). The Trustee's key used on a door sets it (GPLI routine 752, script 137 at 1h)
  and the call script then never calls, until the party talks to a guard carrying routine 753
  (objects 55, 260, 261; MAS 29 makes them).

### Into the arena from the pens

- **Any visit's fight in under two minutes, without Kurzak's call** (for a look at the foes, not for a kept save:
  [log](logs/2026-12-22-arena-new-creatures.md)): `loadsave.sh pens-after-arena`, `setcount.py N` (N 1 for the second
  trip's fight, 6 or more for the random waves, 16 or more for the big monsters), `healparty.py`, `startat.py 0x2A 30 14`,
  `panel.sh hide`, `walkto.py 504 360`, `viewto.py 504 360`, then clicks at (144, 145), with `boxclick.sh` for the Announcer's
  boxes, until `fight_on 1`.
- **After the call, `toarena.sh`** does the walk and clicks the gap, and you answer "Enter the arena?" with **Y**. By hand:
  1. Kurzak's entryway (`route.py 1592 584`), his stop (1592, 520), then north to (1592, 440).
  2. East along the corridor at y 408, in two steps of walkto, to (1816, 408). Further north, y 376, counts as escaping and sets off the alarm.
  3. A click into the gap in the brick wall just south of it (1816, 440): "Enter the arena?" Before Kurzak's call the gap asks nothing.
- **In the arena**, from the gate (488, 200):
  1. Hide the combat log panel (`panel.sh hide`): it covers the clicks below. A panel made taller by extra lines (two festival lines after a clock jump)
     isn't seen by `panel.sh`: press L yourself and check a grab ([log](logs/2026-12-18-draj-festivals.md)).
  2. `walkto.py 504 360`, the bone wall's gap. Run it again if it stops short ((488, 216), (488, 392)). If it says NO PATH at (488, 216-264),
     `scroll.py 0 -100` twice (camera about 328, 232-256) and click the gap's floor (screen 176-180, 106-130).
  3. `viewto.py 504 360` (camera about 344, 280), then clicks at screen (144, 145), map (488, 425), until `fight_on 1`. The bone gate closes behind the
     party, and the Announcer and the bout follow.
- **The walk onto the platform must come from the north**: a party already on it at (488, 472), walked up to (488, 424) and back, starts nothing
  ([log](logs/2026-12-01-champions-dwarf.md)).
- **A click below the view** (screen y 200 and more) opens EXIT: SAVE GAME? over an empty red view (camera 344, 1360): CANCEL, then viewto.py.
- **The arena with no memory edit** (for the autosave on an area change): `PT_NO_EDIT=1 sh arenatrip.sh` from `pens-after-scar`. Toalarm.sh then leaves
  Cilla's thief level alone. "Autosave: "Auto - Day 2, 17:01 - The arena" (the QUICK page, slot 6)" comes 4 s after arriving. `loadquick.sh 6` loads it
  from a fresh start, and the walk onto the platform starts the champions' bout.
- **After a bout**: the "Go back to the pens" box, the yes/no question (N), then the autosave. Dawdling brings "These gladiators wish to fight again!"
  and another bout. Bodies stay through every bout of a visit and go as the party leaves the arena: `bodywatch.py` logs them.

### Kalzith

Kalzith was the pens' defiler before Celgor took his place, and the settings key, some tools and the older logs still use his name. Load
`selling-junk-celgor`, where Celgor stands in his pen (thing 220). `openshop.sh` does all of this from that save
([selling](PLAYTESTING.md#inventory-looting-selling-and-shops)).

- **The way from Kurzak's stop** (from `pens-after-scar`, whose pen is empty now): walkto (1816,408), (1704,408), (1592,440), then clicks at screen
  (200,178) with the camera at 1392,384 take the party through the entryway past Kurzak, where route.py won't go. If the camera stays at 1520,304,
  `walkto.py 1592 570` brings it there. Then `route.py 1560 880` reaches the pen, with him at 1576,888.
- **The shop**: the walk arrow's click on him does nothing (the party stands on him). The eye on him opens the Look box, and its first button (163,150)
  talks. Replies are lines from y 162, 8 apart: "We mean no harm", then click the box twice, then "Show us what you have".

### Alagorn's stories

The Wandering Sage, whom the game's talk box names Algernon, tells the stories of magic items ([log](logs/2026-12-23-alagorn-stories.md)). He lists only
items the party holds.

- **To reach him**: from `pens-after-scar`, give the items, then `startat.py 7 55 30 --clear` (without `--clear` the badlands' foes attack). He wanders
  area 7. If he doesn't come up, `whereis.py Sage` gives his place in pixels: `startat.py 7 X/16+2 Y/16`, and he talks at once. If he has walked on by
  then, put the party on his place in memory instead (`teleport.py X Y X-160 Y-100`, then `walkto.py X+16 Y 1`).
- **His menus**: 1, 1, Y gives "What kind of magic item...". Then 1 is Weapons or Armor, and its 2 the magic melee weapons. A story that is its menu's
  last waits for a key (Return) before the next menu. A reply below a menu's fifth line needs the Down key first, then the number of the line it stands
  on.
- **An item made in memory** from another's record needs its own type, plus and name too, or the Loader gives it back the other's picture
  ([log](logs/2026-12-23-item-icons.md)).
- **Another speaker's talk in the pens**, where `startat.py` can't reach the speaker ([log](logs/2026-11-10-outstanding-checks.md)): make a test build
  with the pens' defiler's entry (1139) pointed at the other talk's script and place (Alagorn's is 211 at 1h) in `kalzith.script_chunks`, run
  `loadsave.sh`, which writes `dos/GPLDATA.GFF`, then `git checkout dsloader/kalzith.py`. The next `start.sh` or `loadsave.sh` writes the scripts
  afresh.

### Pehtucl's chest

- **The save** ([the chest's log](logs/2026-11-07-pehtucls-chest.md), [its fixes](logs/2026-11-07-review-fixes.md)): `saves/pens-new-chest` is a new
  game with the chest's USE command, which older saves lack. Its chest was made before the shut type: run `shut.py` after loading, or the game opens it
  whatever the script says.
- **To reach it**: `teleport.py 200 1432 40 1322`, walkto (216, 1440), then (184, 1400), a square west of it. From (120, 1464) the script says "You must
  be next to the chest", and a party standing on it takes the click.
- **To use it**: `pointer.py look`, a slow press on it (163, 70), the look box's third button (236, 101). The first button closes the box, and the second
  **moves the chest**. `chestuse.sh [y|n]` does it, with the answer to a non-thief's "Bash it open?". `thief.py N LEVEL` makes a thief in memory, and
  `thief.py N off` ends it.
- The game's trap objects: +0Fh is the trap's descriptor (d6, reach, damage kind), DSUN.EXE 80A11h. Retrying a lock:
  [a lock barred until a level](PLAYTESTING.md#inventory-looting-selling-and-shops).
- **In a game from before 2.14.0** (`saves/trap-user`) the chest was the game's plain one and
  opened after any use; the Loader shuts it now (`pehtuclchest.watch`, a few seconds after
  loading). There, from beside it (walkto 184,1400; the eye on it at 204,90, the look box's third
  button 141,125), a non-thief gets "Bash it open?" (Y); `bashloop.sh N` repeats the use and Y until
  "breaking it open" (Lex's 15% came in a few tries), clicking messages only while `msgbox.sh` sees
  one (a click on the map walks the party off) and cancelling an EXIT menu an Escape brings up.

## Water for resting (an idea for later)

The user's idea (2026-11-10): resting might one day cost water, which would need water and jugs on sale or to find in every part of the game. Nothing
is built for it yet. Whenever a play reaches a new area, note in the test log and here where water, jugs or waterskins are (a shop, a well, a body, a
chest), with the area and the square. Areas ending in h are in hex; the others are decimal.

No water, jugs or waterskins seen near (65, 60) on the two [temporary Dragon maps](logs/2027-01-02-zdragon.md)
(SL 98 and Wake 91). Those placements exist only in the test copies.
The [redraw test](logs/2027-01-02-dragon-redraw.md) also showed no water, jugs or waterskins
at (26, 69) in a copy of Wake area 50. Barrels stand west of the path.

### Water in Shattered Lands

| Area | What and where | What is known |
|---|---|---|
| The slave pens (29h) | a fountain at about (68, 94), by Pehtucl's ambush (`fountain-user`) | untried. In that save Lex carries a Pot of Water (item 104, type 60, value 1), so the game has such an item |
| The Sand Oasis (12h) | a large pond, squares 95-120 across and 70-100 down | not drunk from ([log](logs/2026-12-27-seed-question.md)) |
| Cedrilte (31) | the well at (82, 83) | foul until Degula's Tear is dropped in. Then the party drinks each time it comes by ([log](logs/2026-12-23-leftover-items.md)) |
| Undermountain | bowls at the Outcast's home and by the rebels' fire, about (33, 78) | not drunk from ([log](logs/2026-12-28-sl-second-half.md)) |
| Dagolar's tunnels (27h) | a bowl beside the big oven, about (25, 67); a round basin west of the wall of flames, about (12, 44); a fountain by the statues, about (96, 66) | not drunk from ([log](logs/2026-12-29-sl-evening-play.md)) |
| Teaquetzl (11) | wells at (64, 56) and (63, 79) | untried ([log](logs/2026-12-23-draj-opens.md)) |
| The fields of Draj (38) | the canals, and a stone well at (24, 82) | untried |
| Draj's old pens (41) | a pool round a fountain, (62-74, 81-93) | seen on the map's picture only |
| Draj's market (46) | a roofed well before the obsidian smith's door, its stones at (31, 65) and (34, 65) | gives a drink when used (`areaart.at_home`): not seen in a play yet ([log](logs/2026-12-22-draj-maps.md)) |
| Draj's market (46) | a clay pot by two barrels, just west of (83, 90) | untried ([log](logs/2026-12-30-idle-figure-review.md)) |
| Draj's villa (47) | the fountain in the court's pool (44, 46) | as the market's well |
| Draj's pyramid (48) | the bowl in the Crystal Garden (65, 48) | it drinks from people |
| The Isles | a spring on the druids' isle (25) at (63, 49), troughs on the giants' isle (37) at (32, 48) and in the outpost's hold (24) at (77, 66), a small dark pot in the curse ruins' burial court (12) | scenery so far ([outer isles](logs/2026-12-22-outer-isles-relief.md), [Act 2 maps](logs/2026-12-22-act-2-map-relief.md), [the pot](logs/2026-12-22-isles-item-moves.md)) |

**A water point** put on a map of ours (a well in Shattered Lands, Tyr's fountain 2951 in Wake) gives the game's drinking narration, as the game's well
1332 does, and no jug or waterskin ([log](logs/2026-12-18-area-items.md)).

**Looked at, with none found**: the arena (2Ah), the ssurran camp (5) at (20, 88), fallen Gedron (3) at (74, 76), the Elven Caravan (26) round its fire,
Dagolar's castle, the Ssurran ruins, the Wyrm, Draj's sewers (40, foul channels only), and the Isles' landings and tunnels (1, 16, 19, 22, 24, 36), where
the jars are scenery. Places to rest without water: the safe fire at (38, 72) in the far sands (19), and the druid's room in the upper level of Dagolar's castle, about
(7, 10).

### Water in Wake of the Ravager

| Area | What and where | What is known |
|---|---|---|
| The Forest (01h) | the Pool of Heroism, which fills the Hero Flask | one dose on Cleave revives him ([log](logs/2026-11-27-ravager-forest-plants-and-sickbeds.md)) |
| The Forest's dining rooms | jugs and cups on the northern tables | no refill seen ([log](logs/2026-11-27-ravager-forest-dining.md)) |
| The Silt Sea Giants (41h) | blue troughs beside Velden and the anvil | untried ([log](logs/2026-11-28-ravager-silt-sea-giants.md)) |
| Area 36h | two basins and a jug by (85, 21) | untried ([log](logs/2026-12-22-code-audit-colours.md)) |
| The Mines 3 | a kettle of soup in the kitchen; the crates hold poisons and spices, the laboratory's safe a vial of greenish gas | no water ([kitchen](logs/2026-11-27-ravager-mine-kitchen-and-chests.md), [laboratory](logs/2026-11-27-ravager-mine-worktables-and-forge.md)) |
| The Yuan-ti's northeast storeroom | barrels, jars and sacks | untried ([log](logs/2026-11-27-ravager-mine-and-tunnel-shelves.md)) |
| Both volcano levels and the Alliance's rooms | a grey jug on the narrow counters, painted into picture 3486 | untried ([log](logs/2026-11-27-ravager-silver-furniture.md)) |
| The Roost in Tyr (32h) | a round vessel against a room's upper wall, near (100, 78) | untried ([log](logs/2026-12-30-idle-figure-review.md)) |

**Looked at, with none found**: Tyr's Templar quarter and Shadow Square, the Veiled Alliance's headquarters (33h), El's temple (37h) and Ikibod's
workroom, the Crypt's north end, the Mines 3 throne room, the Volcano Core (3Fh: the orange channels are lava) and the landing of area 68 at (33, 43).
