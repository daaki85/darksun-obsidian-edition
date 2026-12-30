# The route through the story

Part of the playtest guide ([PLAYTESTING.md](PLAYTESTING.md): read its startup procedure before any
in-game test). How to get the party somewhere: a new game, the arena, the slave pens, Kurzak's call
and back to the arena. Tools: [TOOLS.md](TOOLS.md).

## A new game

A new game (`start.sh`, then `topartyfight.sh`: START GAME, the ready-made party, the opening,
the step forward) ends in the arena's first fight (region 2Ah), party at about (488, 424).
- The opening's show fight (Celgor, the arena's Defiler, against a Rampager) isn't the party's: leave it be.
  With the Loader's Celgor switch (settings key `kalzith`, on by default) Celgor is stronger and wins about four shows in five: the
  Announcer's "The rampager falls!...", Celgor's word at the gate, then "Step forward" as before; `topartyfight.sh`
  goes through either ending. Number 138 says which (`gameflags.py n138`: 5 won and gone to the pens, 2 or 6 he
  died); in the pens a won game has Celgor as their defiler, a lost one no defiler and no scroll shop
  ([logs/2026-12-14-celgor-replaces-kalzith.md](logs/2026-12-14-celgor-replaces-kalzith.md)). A save from before
  2.21.5 (138 at 0) loses its defiler (Kalzith) as the party next comes into the pens (138 then 7); loaded in the
  pens, since 2026-12-20 he is taken off the map at the load too (DSCLOG's THING_OFF, 138 then 7:
  [logs/2026-12-20-kalzith-gone-on-load.md](logs/2026-12-20-kalzith-gone-on-load.md)), so `selling-junk-user` and the
  other pens saves have no defiler now: `selling-junk-celgor` (138 at 5 in the save) has him as Celgor for a test
  ([logs/2026-12-15-no-kalzith.md](logs/2026-12-15-no-kalzith.md)).
- The party then waits at the gate (488, 168-184): "Gladiators: Step forward, into the arena!".
  One step south takes it to (488, 232), between the gate and the bone wall; the game brings it
  into the arena (488, 424) and starts the fight on its own once some game time has passed:
  keep clicking south (each click passes time) until `fight_on 1`, about 8 clicks.
- Then `sh arenawaves.sh`: every wave fought with fightout.sh, the messages between, and the
  YES/NO question answered N; and at once `sh leavearena.sh` (out of the arena: below). Run them
  together: `(sh arenawaves.sh && sh leavearena.sh)`, in the background, followed with a Monitor.
  A new game to the pens in the background: `start.sh`, `topartyfight.sh`, `arenawaves.sh`,
  `leavearena.sh` (about 30 minutes; about 25 minutes through the arena).
- **The first bout can fail to start**, now and then: topartyfight.sh ends "NO FIGHT" at (488,
  232), and more clicks south don't start it (the bone wall stops the party at 264). **When it
  doesn't start, restart (`start.sh`) and try again before digging.** What's known of the
  bout's script, and the run where it failed: [HISTORY.md](HISTORY.md#the-arenas-first-bout-that-didnt-start).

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
- **Out of the arena** (`leavearena.sh` does all of it): after the last fight, drag the view north
  (scroll.py) until the ground inside the wall (488, 232) shows, click it, and the party walks round
  into it by itself (the user's advice: if the party stops at the stone wall, click inside the
  wall's boundary; don't stay outside the walls, as more monsters are sent); then click the gate
  strip (488, 184): "This corridor leads down to the slavepens. Do you wish to continue? (Answer Yes
  or No)": **Y** (N, as for the Announcer, turns it down, and the question comes back only on
  stepping off the strip and on again). The party comes out in the pens (region 29h) at (1816,
  440). In the scripts (MAS 42's move triggers): the gate strip, squares 28-32 at row 11 (map x
  448-527, y 176-191), runs script 3 at 73Eh, which (with flag 11 set, by script 2 at BB8h, and
  local 32 at 0) takes the party to the pens (region 29h, 113, 27); squares 5-7 at rows 30-32 run
  script 3 at 6B4h ("Gladiators escaping! Guards! Sound the alarms!": avoid them).
- **The arena's people are made at its first visit** (logs/2026-11-10-scar-bout-gear.md): a save
  made past the first bout (every kept save but `pens-new-chest`) holds Scar and his henchmen as
  they were made then, so a change to their gear (worldgear's gifts for objects 87 and 229) shows
  only in a new game: `pens-fire-count4`'s Scar still swung his old long sword. The route for it: a
  new game through the arena (about 25 minutes, above), Goodbye to Kurzak, `follow.py 29`,
  `setcount.py 4`, the fire room and its rests, `toarena.sh`.
- **Scar and his henchmen live in the pens** (`RGN29.GFF`'s entities 341 for Scar, 306, 346, 347 for
  the henchmen, object 229): on Scar's trip script 137 (at CC4h) moves "object 229" to the arena (2Ah, at
  11, 32), finding them by the creature record's object (+6, negated), which a save keeps. A henchman
  of another object stays in the pens (2026-12-08: a clone, 2611, left the bout two henchmen).
  `kincheck.py` lists the things and creatures of each object.
- The cluebook (#13): "Follow Kurzak to and from the pens when fighting in the Arena."
- After Scar's death in the arena the next visit is the champions' bout. Scar's bout opens with his
  talk: 5 ("No more talk. I'm committed.") fights.

## The slave pens (region 29h)

### Arriving and following Kurzak

- Through the gate the party comes out at (1816, 440) and Kurzak meets it ("These are the
  slavepens. I'm Kurzak, leader of the guards. Follow me. I'm here to lead you to your cell."; his
  menu: help me escape or I'll kill you, about yourself, the half-giant, escaped slaves, the exits,
  Goodbye: "Get moving! I gotta get back to work."). `pens-after-arena` was saved a little further
  on, in the corridor at (1672, 344) with Kurzak beside the party.
- **From the save, follow Kurzak**: the party starts in the corridor at (1672, 344), shut in on the
  west (the corridor runs on to 1352-1400, 344): a gate at squares (81, 20-21), map (1304,
  320-351), the gold post west of it, is closed (live grid 192/193), clicking it does nothing, and
  no script opens those squares. Kurzak (object 29) walks his route a waypoint at a time (141 at
  0h: squares 99,25 then 99,31...), each waiting for the party within 4 squares: `python3 follow.py
  29` keeps walking the party beside him. At (99, 32): "All right, go through the door. There's a
  place to rest down the east hall. I'll come get you when it's time for your next fight. If you
  want to fight before that, knock on the door."
- **Into the pens (the user)**: Kurzak's "door" is the entryway south of where he stops, squares
  (99, 33-34), map (1592, 536-551), open once he has led the party there; through it is the
  east-west hall (rows 35-37, columns 90-115), the cells south of it, and "the east hall" (the
  campfire) down the passage at columns 112-114. `route.py 1592 584` walks through.
- **The pens' main door** (objects 2145-2146 at 1571-1611, 559: the entryway Kurzak opens) has
  the "Take me to the Arena! I want a fight!" menu (137:14CEh), but open it answers nothing to
  the look pointer.
- **Knocking on the main door** (logs/2026-11-29-kurzak-arena-choice.md): it shuts (and the game's
  number 91 goes 4 to 6) once every member stands at row 39 or below: from `pens-kurzak-door`,
  `route.py 1592 600`, `route.py 1816 720` (the east passage), then back to `route.py 1592 584`.
  Its menu (GPL 137 at 14CEh-1554h) needs number 91 at 5 or more: with the look pointer click the
  spiked gate at (95, 42) of the 320x200 picture (party at 1592,584), then the Door box's green
  button (163, 80): "This is the main door to the slavepens." and 1 "Summon Kurzak! I want to
  fight!", 2 "Let me in! Mirlon sent me." (only with flag 512, Mirlon's gem given), 3 "Take me to
  the Arena! I want a fight!" (no Kurzak: straight to "Enter the arena?" Yes/No), 4 "Ah,
  nothing.". After 1 or 2, "I'm on my way, slave!"; put the walk pointer back and Kurzak comes in
  under a minute: "So, you're ready for another fight, are you? Follow me to the arena, slave."
  (number 91 = 9) or, for Mirlon's, "Come on then, don't stand around." (91 = 12, 13 = 2: the way
  to Pehtucl). The game said the second whenever flag 512 was set; the Loader keeps the reply in
  number 137 (`scriptfixes.MIRLON_SENT`; `gameflags.py 512 n137` shows both, `512=1` sets it).
- The pens' cell doors (2141-2164) have USE (script 138) and ATTACK handlers ("This door is too
  strong to bash open" for the cells').
- **Kurzak's door** (logs/2026-11-11-doorway-blocked.md): the entryway, squares 99,33-34 (99,34 is
  the one that shuts); its leaves objects 2145 and 2146: map record +12h bit 08h open (20h or 10h
  shut), +17h the frame (07h the spiked gate, 04h open). It is the only way between Kurzak's stop
  and the pens' south passages. The game's call opens it; `doorwatch.py SECONDS` (background) prints
  the square, Kurzak and Legcrusher at each change. If the leaves are open and the square shut, the
  Loader's `kurzakdoor.py` opens the square after 10 game seconds ("Kurzak's door: open, but its
  doorway was barred on the map; opened"). **A door action (22h, 2) is no way to open a door from
  a script line**: put before Kurzak's line it shut the open door.

### The way west, the stalker pen and the grate

The way to the grate, from the scripts and the region file, and the cluebook:
- **The corridor gate (81, 20-21) is locked**: the look pointer on the gold post opens a look box
  titled "Door" whose only live button is the third (USE, 116,137): "The door is locked. It
  appears quite sturdy." The box message then has to be clicked away (boxclick.sh), and the
  pointer is left on the eye: right-click on to the arrow before walking.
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
- The grate, object 1234 at map (46, 86) (square 2, 5), the far northwest; walking onto squares
  3-4, 5-6 (map 48-79, 80-111) runs its menu (137:29Bh): Pick the lock / Rip it open / Hack the
  lock off (Pick the lock only with a thief in the party: without one the keys shift, 1 rip, 2 hack,
  as saves/README.md has it). From `saves/grate-user` (Cromwell leading, beside it): `walkto.py 60 100`, then the Y
  key, then the reply's number key (`xdotool key --window <DOSBox's window> 2`). The weapon search
  runs as the menu is made, before the question. Hack is offered for the first melee weapon in
  either hand; `itemedit.py 0 2 slot=3` then `itemedit.py 0 3 slot=2` (just after loading) puts
  Cromwell's Bow in the weapon hand and the Axe out: then only Rip it open / Leave.
- **The weapon rack** (Thornwall's, object 2599) is at square (48, 34), map (779, 550), in the room
  west of the door at (65, 38-39); from (52, 36) beside it the game has made it. Its contents (map
  object 478 on 2026-11-04): Polearm, Quarterstaff, Polearm, Axe, with Thornwall first once
  Semyon has told of the shipment (flags 756, then 757). `rackcheck.py` reads it.
- From the cluebook's map: #11 the stalker pen (break the door, kill the mountain stalker, push the
  button on the north wall: a secret door to the northwest corner), #12 the sewer grate (map 46,
  86; "use" it or walk over it: rip, hack or pick; a failed try can be tried again), #15 the
  campfire (rest; two rests bring the next arena fight; keeping Kurzak waiting sets off the alarm),
  #10 Pehtucl's ambush (Bloodwrath on his body).

### Resting and Kurzak's call

- **Resting** (the user): the fire room off the east passage, its door at square (115, 53), map
  (1848, 856), opened with the look pointer; in it a small fire ring among haystacks (map about
  1931, 856): the **look pointer on the ring** rests ("THE PARTY RESTS", hit points full; the
  game's rest, 8066Dh; the east hall's object 2264 at 1908, 675 is a haystack, 137:F5h, not the
  ring). **Merzol's hay** is that haystack: from `pens-fire-count4`, `route.py 1880 700` puts the
  party beside it (camera 1664, 640: the hay on screen about 244, 30), and Merzol (object 180)
  stands among the party there, within the script's 6, so searching it brings his warning, or, with
  the sneak (`haysneak.py`), the party's thief's two rolls first. Use it: the eye, a slow press on the
  hay, its look box's third (green) button at 172, 69, then `y` to "Search the haystack?"; a warning's
  "Look in the hay anyway?" takes `n` to leave it ([log](logs/2026-12-06-haystack-sneak.md)). `ringrest.sh` rests there. After two or three rests and a step, Kurzak calls ("Gerakis!
  Get up here! It's your turn in the arena!"). **Answer the call quickly**: if the party dawdles
  (walking to Kurzak's stop and on toward the gate, 1816, 408) he runs out of patience ("That's it!
  Time's run out!"), then the alarm and a fight with every guard ([as it went
  twice](HISTORY.md#the-pens-kurzaks-patience-and-the-alarm-fight)). `toarena.sh` answers the call
  (up to the arena).
- **A rest takes about 10 seconds** after the slow press on the ring (the fire is lit, the party
  walks to it, then "rests 8 hours" lines in the dice log): wait 14 s before the next click, or the
  next press is lost (2026-12-08). A shot is 320x240 and `click.py` takes the game's 320x200: a
  point at shot y is at game y = shot y / 1.2.
- **The fire room's door**: with the door open, the walk arrow on the room's floor (screen 240,160,
  camera 1656,720) takes the party in. The closed door is the gold pole; **a look click on an open
  door closes it**: check a shot before clicking a door. **In a new game** its door is shut: from
  `route.py 1832 856` (camera 1656, 720) the eye on the gold pole at screen (198, 112) opens it, the
  walk arrow at (240, 160) goes in, and the ring is at screen (276, 134) (ringrest.sh's 203, 88 is
  for camera 1728, 768).
- **The alarm fight on purpose**: `toalarm.sh` (loads `pens-after-scar`, records the sound, raises
  Cilla's thief level in memory, walks to the fire room), then `restalarm.sh` (rests, then waits
  Kurzak out); the alarm then sends wave after wave, with `fight_on` 0 only a moment between them
  (fightout.sh stops "DONE" there: run it again); about 15 minutes in all, in the background with a
  Monitor. **toalarm.sh can stop short at (1832, 856)**, outside the fire room (its last walkto said
  NO PATH FROM HERE with the door open). **The pointer must be the eye before restalarm.sh** (else no
  rest comes, "rests: 0", and the click on the ring can fall on a member); set it with two
  right-clicks on bare floor (a red eye with a bar over floor is the eye) or `pointer.py look`.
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
- (the user) After the call, Kurzak's entryway (`route.py 1592 584`), his stop (1592, 520), north
  to (1592, 440), east along the corridor at y 408 (walkto in two steps: further north, y 376,
  counts as escaping and sets off the alarm) to (1816, 408), then a click into the gap in the brick
  wall just south of it (1816, 440): "Enter the arena?" **Y** (before Kurzak's call the gap asks
  nothing). In the arena: south from the gate (488, 200) with clicks (each passes time), through
  the bone wall's gap (504, 360), and on south onto the stone platform until the bone gate closes
  behind the party (488, 408-424): then the Announcer and the bout. **walkto.py can't take the
  gap** (it stops at (488, 216-264), NO PATH, and its view snaps back): `scroll.py 0 -100` twice
  (camera about 328, 232-256), a click on the gap's floor (screen 176-180, 106-130), then clicks at
  map (488, 420) until `fight_on 1` (two). With the camera at y 256 map y 420 is off the view
  (screen y 164 is fine, y 260 is not): after the gap's click, `viewto.py 504 360` (camera about
  344, 280) and clicks at screen (144, 145). A click below the view (screen y 200 and more)
  opens EXIT: SAVE GAME? over an empty red view (camera 344, 1360): CANCEL, then viewto.py. `setcount.py 4` makes the next trip Scar's.
- **The arena with no memory edit** (for the autosave on an area change): `PT_NO_EDIT=1 sh
  arenatrip.sh` from `pens-after-scar` (toalarm.sh then leaves Cilla's thief level alone; the
  rests, the call and the walk went the same, 2026-11-18): "Autosave: "Auto - Day 2, 17:01 - The
  arena" (the QUICK page, slot 6)" 4 s after arriving; `loadquick.sh 6` loads it from a fresh
  start, and the walk onto the platform starts the champions' bout. The walk must come from the north: from (504, 360) (`walkto.py 504 360`, `viewto.py 504
  360`) a click at screen (144, 145), map (488, 425), starts it; a party already on the platform at
  (488, 472), walked up to (488, 424) and back, starts nothing (logs/2026-12-01-champions-dwarf.md).
  `arenatrip.sh`'s last walk can stop short ((488, 216), (488, 392)): walk to (504, 360) again first;
  the click at (144, 145) started the bout with the view at (328, 288) as well as at (352, 256)
  (logs/2026-12-04-kreen-bodies-cleared.md). **Hide the combat log panel first** (`panel.sh hide`): shown by
  default, it covers both clicks (toarena.sh's gap too: it now hides it; logs/2026-12-08-chitinward-spread.md). **A taller panel isn't seen**: after a
  clock jump's two festival lines its frame sat at about y 145, `panel.sh` read it as hidden, and the gap's click hit
  the panel until Kurzak's patience ran out (2026-12-18): press L yourself right after the jump, check a grab, then run
  toarena.sh (logs/2026-12-18-draj-festivals.md). Bodies stay through every bout of a visit and go as the
  party leaves the arena (the game drops them on an area change): `bodywatch.py` logs them.
- **Scar's trip from a save**: the arena's gate (488, 200); `viewto.py 500 380`, then clicks at
  screen (144, 140) (the gap, to 488, 424) and (150, 185) (the platform, 488, 472) with the walk
  arrow: the Announcer, then `fight_on 1`. After the bout: the "Go back to the pens" box, the
  yes/no question (N), then the autosave; dawdling brings "These gladiators wish to fight
  again!" and another bout.

### Kalzith

- **The save for it**: `selling-junk-celgor`, where Celgor stands in his pen. Since 2026-12-20 a save whose number 138
  is 0 (`pens-after-scar`, `selling-junk-user`) has no defiler: the Loader takes Kalzith off the map as it loads. The
  walk from `pens-after-scar` below is from before that; the places are the same.
- **Kalzith**: from `pens-after-scar`, walkto (1816,408), (1704,408), (1592,440), then clicks at
  screen (200,178) (camera 1392,384; on 2026-12-08 the camera stayed at 1520,304 after the walks, and a
  `walkto.py 1592 570`, stopping at 1576,488, brought it to 1392,384) take the party through Kurzak's entryway past him (route.py
  wouldn't: he stands in front of it); then `route.py 1560 880` reaches Kalzith's pen (him at
  1576,888, thing 220). The arrow's click on him does nothing (the party stands on him): the look
  pointer (two right-clicks on bare floor) on him opens the Look box (KALZITH, LEVEL 5), and its
  first button (163,150) talks. Replies are lines from y 162, 8 apart; "We mean no harm", then click
  the box twice, then "Show us what you have" opens his shop. `openshop.sh` does it from
  `selling-junk-celgor` ([selling](PLAYTESTING.md#inventory-looting-selling-and-shops)).
- **Alagorn himself** (logs/2026-12-23-alagorn-stories.md; the game's talk box names him Algernon), without the
  next recipe's trick: from `pens-after-scar`, give the items, then `startat.py 7 55 30 --clear` (without it the badlands' foes attack). He wanders area 7, so if he
  doesn't come up, `whereis.py Sage` gives his place in pixels: `startat.py 7 X/16+2 Y/16`, and he talks at once. If he has walked on by then,
  put the party on his place in memory instead (`teleport.py X Y X-160 Y-100`, then `walkto.py X+16 Y 1`). 1, 1, Y
  gives "What kind of magic item...". A story that is its menu's last waits for a key (Return) before the next menu.
  A reply below a menu's fifth line needs the Down key first, then the number of the line it stands on. An item made in
  memory from another's record needs its own type, plus and name too, or the Loader gives it back the other's picture
  (logs/2026-12-23-item-icons.md).
- **Someone else's talk through Kalzith** (logs/2026-11-10-outstanding-checks.md), for a talk whose
  speaker isn't in the pens (Alagorn's): a test build with Kalzith's entry (1139) pointed at the
  other talk's script and place (Alagorn's 211 at 1h) in `kalzith.script_chunks`, `loadsave.sh`
  (which writes `dos/GPLDATA.GFF`), then `git checkout dsloader/kalzith.py`. From `pens-after-scar`:
  walkto (1816,408), (1704,408), (1592,440), a click at screen (152,165) (camera 1440,416) past the
  guard in the entryway, `route.py 1560 880`, the eye and a slow press on Kalzith (the old man in
  green, about 257,120), Talk (163,150). Alagorn's way to his stories: 1, 1, Y, 1 (Weapons or
  Armor), then the kind (2 Magic melee weapons); he lists only items the party holds. The next
  `start.sh` or `loadsave.sh` writes the scripts afresh.

### Pehtucl's chest

- (logs/2026-11-07-pehtucls-chest.md, logs/2026-11-07-review-fixes.md) `saves/pens-new-chest` is a
  new game with the chest's USE command (older saves lack it), but its chest was made before the
  shut type: run `shut.py` after loading, or the game opens it whatever the script says. To reach
  it: `teleport.py 200 1432 40 1322`, walkto (216, 1440), then (184, 1400), a square west of it
  (from (120, 1464) the script says "You must be next to the chest"; standing on it, a figure takes
  the click); `pointer.py look`, a slow press on it (163, 70), the look box's third button (236, 101)
  (`chestuse.sh [y|n]`: the answer to a non-thief's "Bash it open?"; checked 2026-11-17). `thief.py N LEVEL` / `thief.py N off` makes a thief in memory. The chest's look
  box: first button closes, second **moves the chest**, third uses it. The game's trap objects:
  +0Fh is the trap's descriptor (d6, reach, damage kind), DSUN.EXE 80A11h. Retrying a lock:
  [a lock barred until a level](PLAYTESTING.md#inventory-looting-selling-and-shops).
- **In a game from before 2.14.0** (`saves/trap-user`) the chest was the game's plain one and
  opened after any use; the Loader shuts it now (`pehtuclchest.watch`, a few seconds after
  loading). There, from beside it (walkto 184,1400; the eye on it at 204,90, the look box's third
  button 141,125), a non-thief gets "Bash it open?" (Y); `bashloop.sh N` repeats the use and Y until
  "breaking it open" (Lex's 15% came in a few tries), clicking messages only while `msgbox.sh` sees
  one (a click on the map walks the party off) and cancelling an EXIT menu an Escape brings up.

## Water for resting (an idea for later)

- [Idle figures](logs/2026-12-30-idle-figure-review.md). Draj market, west of (83,90), a clay pot by two barrels.
  In Tyr, a round vessel by the upper wall inside the Roost. Neither tested. No water or skins noticed in the
  shots of the pens by (106,20) or the desert by (42,52).

- [Dagolar's tunnels](logs/2026-12-29-sl-evening-play.md) (27h): a bowl beside the big oven, about (25,67), and a round basin west of the
  wall of flames, about (12,44), and a fountain by the statues, about (96,66). None drunk from.

- [Shattered Lands' second half](logs/2026-12-28-sl-second-half.md), Undermountain: bowls of water at the Outcast's home and
  by the rebels' fire, about (33,78). None noticed in Dagolar's castle, the Ssurran ruins or the Wyrm; a ring for
  resting in the druid's room of the upper castle, about (7,10).

- [The seed question](logs/2026-12-27-seed-question.md), the Sand Oasis (12h): the large pond in the middle, not drunk from.

- [Leftover items](logs/2026-12-23-leftover-items.md), Cedrilte (31): the well at (82,83) is foul until Degula's Tear is dropped in,
  and then the party drinks from it each time it comes by. No waterskin or jug noticed.

- [The continual lanterns](logs/2026-12-22-continual-lanterns.md), El's temple (Wake's 37h) round (44,44) and the Crypt's
  north end: no water, jug or waterskin noticed.

- [Item moves](logs/2026-12-22-isles-item-moves.md), the curse ruins (12): a small dark pot in the rubble of the burial court, not
  tried.

- [The code audit's look](logs/2026-12-22-code-audit-colours.md), Wake's area 36h: two basins and a jug by (85,21),
  not tried.

- [Draj's three maps](logs/2026-12-22-draj-maps.md), 46, 47 and 48 (17, 23 and 32 in the logs before 2026-12-23), open once the last
  battle is won. **The market (46)**: a roofed well before the obsidian smith's door (30-36, 60-65), its two well stones at (31, 65)
  and (34, 65). **The villa (47)**: the fountain in the court's pool (44, 46; the pool is 38-50, 40-52). The Loader's build gives both
  a drink when they are used (`areaart.at_home`): not seen in play yet, and the [first plays](logs/2026-12-22-draj-way-in.md) found that
  the well did nothing. **The pyramid (48)**: only the bowl in the Crystal Garden (65, 48), which drinks from people. No waterskin,
  and no jug to use, in any of them or in the pens (41).

- [Elven evenings](logs/2026-12-22-elven-evenings.md), the Elven Caravan (26) round its fire ring and Tyr's Shadow
  Square. No water, jug or waterskin noticed.

- [Act 2 house](logs/2026-12-21-isles-act-2-house.md), staged 24's hall, family rooms, sickroom and barracks.
  No water seen; the kitchen and the slave hold's trough not visited.

- [Draj's way in](logs/2026-12-23-draj-opens.md): **Teaquetzl (11)** has two wells, (64, 56) and (63, 79). **The fields (38)** have
  their canals and a stone well at (24, 82). **The sewers (40)** have only foul channels. **The old pens (41)** have a pool round a
  fountain (62-74, 81-93), seen on the map's picture only.

- [Draj's market](logs/2026-12-22-draj-market.md), 46 (17 in that log): the well above. The dye vats aren't for drinking.

- [Act 2 crossing](logs/2026-12-21-isles-act-2-crossing.md), staged 22 and 36.
  No water, jug or waterskin by the seal, on the crawl or at the isle's stair.

- [SL staging walk](logs/2026-12-21-isles-landing.md), 36, 24 and 16.
  No water source, usable jug or waterskin. The jars are scenery.

- [Staged SL tunnel](logs/2026-12-20-isles-crossing.md), 19, 1 and 22.
  No water or waterskins. The jars are scenery. The
  [safe fire](logs/2026-12-20-isles-rewards.md) at (38,72) in 19
  allows rest. The lantern, key and locker add no water.
- [Wake area 68](logs/2026-12-20-wake-ground.md), landing at (33,43).
  No water source, jug or skin visible from there.

The [Kraxis test](logs/2026-12-18-kraxis.md) covered only the west edge of
area 7 and part of the battlefield in area 10. No confirmed water on that route.

- [Round 7](logs/2026-12-18-area-items.md) and its [follow-up](logs/2026-12-18-area-round7-followup.md),
  test maps SL 1 and Wake 53 (pixels). The water point (a well in SL, Tyr's fountain 2951 in Wake) is
  at 1048,808. Use gives drinking narration, as at SL well 1332, and no jug or waterskin. The fire ring
  at 872,808 gives safe rest. No loose jugs or skins.

- [Borrowed area art](logs/2026-12-17-area-imports.md), 2026-12-17. No usable water,
  jugs or waterskins seen on the new paving at (61,60) or the sand at (76,86).
- [Grey Isles tests](logs/2026-12-17-area-creatures.md), 2026-12-17. No usable water, jugs or waterskins at the entrances.
- [SSI art camps](logs/2026-12-18-unused-ssi-art.md), 2026-12-18. No usable water, jugs or waterskins at either test door.
- [Book sheets and services](logs/2026-12-18-isles-stats.md), 2026-12-18.
  In the test maps only, a water point at pixel 1048,808 in area 1 or
  53 gives drinking narration. No new usable jug or waterskin.
- [Grey Isles galleries](logs/2026-12-18-grey-isles-assets.md), 2026-12-18. The market jars were scenery. No usable water or waterskins seen.
- [Outer isles](logs/2026-12-22-outer-isles-relief.md), 2026-12-22. Area 25 has a spring at (63,49), area 37 a trough at (32,48). Scenery only so far.
- [Act 2 maps](logs/2026-12-22-act-2-map-relief.md), 2026-12-22. The hold in area 24 has a trough at (77,66). Scenery only so far.
- [Borrowed speakers](logs/2026-12-17-area-import-scripts.md), 2026-12-17. No new water
  at the arrival squares. Both chests held a single weapon.
- [Area script tests](logs/2026-12-17-area-scripts.md), 2026-12-17. No usable water, jugs or
  waterskins at either quest entrance. The two test chests each held a Gythka.

- [Area editor tests](logs/2026-12-17-area-editor.md), 2026-12-17. No usable water, jugs or waterskins
  seen beside the doorway at (61, 60) in SL areas 2 and 1 or (76, 86) in Ravager areas 50 and 53.

- [Gladiator trade and award tests](logs/2026-12-18-script-slips.md), 2026-12-18. No new water,
  jugs or waterskins seen at the ssurran camp (region 5, 20,88), fallen Gedron (3, 74,76),
  the pens beside Kalzith or the Harbinger's Roost beside Reyhan.

- [Restored conversations](logs/2026-12-18-cut-content.md), 2026-12-18. No new water, jugs
  or waterskins identified by the visitors' circle, Ssovan's camp, the pens dialogue probe,
  Danya's farm, El's landing in the tunnels, the road at (79,4) in region 20 or the Lava Rift entrance at (61,3).

- [SL slot 32](logs/2026-12-19-walls.md), 2026-12-19. No water, jugs or
  waterskins seen near (50,50) in either test copy of area 38.

- [Shop check](logs/2026-12-18-shop-merge.md), 2026-12-18. The test layouts
  in SL 1 and Wake 53 have a water crate at (65,50). The matriarch at
  (57,53) sells only the cure.

The user's idea (2026-11-10): resting might one day cost water, which would need water and jugs on
sale or to find in every part of the game. Whenever a play reaches a new area, note in the test log
and here where water, jugs or waterskins are (a shop, a well, a body, a chest), with the region and
map position. Nothing is built for it yet.

- The slave pens (29h): a fountain at about square (68,94), where Pehtucl's ambush and Legcrusher's
  fetching take place (`fountain-user`, `legcrusher-fountain-user`); whether it gives water is
  unchecked. In `fountain-user` Lex carries a **Pot of Water** (item 104, type 60, value 1), so the
  game has such an item (2026-11-18).
- The arena (2Ah): no water, jug or waterskin seen on the platform or on the champions' bodies
  (2026-11-18).
- Wake of the Ravager, Tyr's Templar quarter (the offices, Oberhan's room, the Aurumvorax's room, the meeting room): no water, jugs or waterskins seen (2026-11-30, logs/2026-11-30-ravager-templar-quarter.md).
- Wake of the Ravager, Forest (01h): The Hero Flask holds water from the Pool of Heroism. Using one dose on Cleave revives him. The two western plants offer acorns and grapes. [Forest playtest](logs/2026-11-27-ravager-forest-plants-and-sickbeds.md) The northern tables carry jugs and cups. Their presence did not establish a refill action. [Forest dining rooms](logs/2026-11-27-ravager-forest-dining.md)
- Wake of the Ravager, Silt Sea Giants (41h). Velden’s workshop has blue troughs beside him and the anvil. Their use as drinking water was untested. [Workshop visit](logs/2026-11-28-ravager-silt-sea-giants.md)
- Wake of the Ravager, Volcano Core (3Fh). The orange channels at the spires are lava. No drinking-water source was identified on these visits. [Volcano Core playtest](logs/2026-11-28-ravager-volcano-core-spires.md)
- Wake of the Ravager, Forest (01h): the Roost test jump and overhead-map check did not establish a water source (2026-11-27).
- Wake of the Ravager, Veiled Alliance HQ (33h), Forest dining room and Mines 3 throne room: no water seen in the rooms looked at (2026-11-27, logs/2026-11-27-ravager-furniture-review.md).
- Wake of the Ravager, El’s Temple throne aisle and Ikibod’s workroom in Mosaic. No water source identified in these two rooms during the [furniture check](logs/2026-11-27-ravager-throne-and-workshop.md).
- Wake of the Ravager, the Mines laboratory shelf offers named chemicals. The northeast Yuan-ti storeroom holds barrels, jars and sacks. Drinking-water use was untested. [Room visits](logs/2026-11-27-ravager-mine-and-tunnel-shelves.md)
- Wake of the Ravager, the four Mines 3 kitchen boxes contain cooking poisons or scripted crate contents including spices. [Kitchen visits](logs/2026-11-27-ravager-mine-kitchen-and-chests.md)
- Wake of the Ravager, Mines 3. The kitchen kettle offers soup. The sealed laboratory safe yields a vial of greenish gas. Neither interaction supplied drinking water. [Room checks](logs/2026-11-27-ravager-mine-worktables-and-forge.md)
- Wake of the Ravager, the narrow side-facing counters in both Volcano levels and the Alliance rooms show the same grey jug painted into picture 3486. The visual check did not exercise a drinking-water action. [Counter visits](logs/2026-11-27-ravager-silver-furniture.md)
- Wake of the Ravager, Tyr: the Templars' storeroom and the Lyceum's south rooms (Sirah's door, the southwest room with the grey chest): no water seen. [Offices visit](logs/2026-11-29-recompiled-ravager-offices.md)
- Wake of the Ravager, Volcano 1 and 2. The grey jugs on the stocked counters and the bowls and goblets in the dining hall are painted into their tables. No drinking-water interaction was tested in these rooms. [Volcano room visits](logs/2026-11-27-ravager-volcano-furniture.md)
- Wake of the Ravager, the Yuan-ti tunnels’ vessel room has a grey jar and two bowls with turquoise and blue contents. Their use as drinking water was untested. No rest-water source was identified at the Mines racks or the Volcano 2 stand. [Room visits](logs/2026-11-27-ravager-racks-and-polearms.md)
- Wake of the Ravager, Mines 3 dining room and Elderbrain chamber. No rest-water source identified during the [encounter checks](logs/2026-11-27-ravager-mines-diners-and-elderbrain.md).
- Wake of the Ravager, El’s Temple scribe’s desk and the Mines 3 chest chamber. No water source identified in either room during the [basin and chest playtest](logs/2026-11-27-ravager-basin-and-chests.md).
- Wake of the Ravager, Mines 1 (38h), bedroom beside the worktable. No water source identified during the [bed placement check](logs/2026-11-27-ravager-furniture-joins.md).
- Wake of the Ravager, Crypt. The late portal puzzle has a font for making a rune with the staff. Drinking or refilling from it remains unverified. [Crypt playtest](logs/2026-11-28-ravager-crypt-shackles.md)
- Wake of the Ravager, Cloud. Two clay jars stand outside Melantha’s hut. A jug is painted on the table indoors. Their use as drinking-water sources is unverified. [Cloud playtest](logs/2026-11-28-ravager-cloud-hut.md)
- Wake of the Ravager, Jann camp. Two gold jugs and five goblets stand around the tray and cushions in the Sultan’s tent. Their use as a drinking-water source is unverified. [Jann playtest](logs/2026-11-28-ravager-jann-baskets-and-wagon.md)
- Wake of the Ravager, Mines 2. The western storeroom contains barrels, sacks and jars. No usable drinking-water source was identified there. [Storage room and railheads](logs/2026-11-28-ravager-mines2-rail-and-storage.md)
- Wake of the Ravager, Mines 1 and Under Tyr. The furniture rooms contain barrels, storage jars and a small vase. These room checks identified no usable drinking-water source. [Maps and DOSBox checks](logs/2026-11-28-ravager-mines1-and-under-tyr.md)
- Wake of the Ravager, Mosaic (3Ch), museum display room and Fletch’s bookcase. No water source identified during the [bust puzzle visit](logs/2026-11-27-ravager-mosaic-museum.md).
- Wake of the Ravager, Tyr (2026-11-29, logs/2026-11-28-ravager-recompiled-parity.md): **Acar's mansion** (the
  north-west, door at world ~620, 440) has goblets and jugs painted on the long dining table; **Boric's office**
  (the north-west-most building) has a stack of barrels and pots by its inner wall. None looked at.
- Wake of the Ravager, the first scene in Tyr (the street at the start): a red pot and a jug on the
  table of the room to the west; not looked at (2026-11-22, logs/2026-11-22-ravager-transfer-items.md).
- Wake of the Ravager, Tyr (2026-11-25, logs/2026-11-25-ravager-shops-scrolls.md): **Uhubito's caravan
  office** (the street's east side, world y ~1340-1420) has clay jugs by its counter and on the shelves at
  the back; **Shadow Square** (the city's west) has barrels, jars and sacks at the stalls south-west of
  Notaku's (world ~150-250, 1000-1100). None looked at; Notaku sells no water.
- Wake of the Ravager, the Draxans' ambush street in Tyr (2026-11-25, logs/2026-11-25-ravager-fight-keys.md):
  no water, jug or waterskin among Alt's marks there (a scroll, sandals, the bodies).
- Wake of the Ravager, the Pyramid (RGN034, by a jump, 2026-11-27, logs/2026-11-27-ravager-defiler-scrolls.md):
  no water, jug or waterskin on the screens seen during the Defilers' fight. The furniture survey also found no drinking-water source among the listed pieces. [Pyramid rooms and cabinet passage](logs/2026-11-28-ravager-pyramid-furniture.md)
- Shattered Lands, the sewers (28h, 2026-11-29, logs/2026-11-29-recompiled-sewers.md): the entry rooms and
  Churrr's: no water, jug or waterskin seen; the dry sewer drain on the entry room's north wall gave a shell.
  Mikquetzl's temple, the bone crank's wheel room (its chest: no water) and the Warren Chief's rooms and the
  Skull Temple: none seen either. The party carries an **Empty Water Pot** (Cromwell's pack since the pens), and
  the fire ring north of the chief is at (90, 46) (2026-12-24, [log](logs/2026-12-24-draj-rest-and-drain.md): it still
  rests after the war); the walkthrough's container of water to fill liquid holders at isn't reached yet.
- City of Draj, hemp fields and old pens: stone-lined ditches along the hemp's paths, not looked at up close, and a clay jug in the pens'
  corridor south of Ular Lael's cell, about (558, 947). Nobody sells water at either ([log](logs/2026-12-26-draj-white-jaguar.md)).
- Wake of the Ravager, behind Acar's tapestry: no water among the psurlons' stars (3Ch, columns 55 on) or in Ikibod's room, whose table has
  flasks and lamps ([log](logs/2026-12-30-house-gazit-second-half.md)).
