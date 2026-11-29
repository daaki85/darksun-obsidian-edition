# 2026-11-29: footage and music for the YouTube trailer

**What for:** a 1:47 trailer of the mod (thread "Make a YouTube trailer for the mod"); tools in
[trailer/](../trailer/README.md). No memory edit, no save made (`autosave` and `quick_save` off in
settings.json for the session).

## Shattered Lands with the mod

- `pens-after-arena`: the party walked west and back with `rec.sh` running (`pens_walk`).
- `fountain-user`: Pehtucl's ambush played out with `KEEP_HP=1 fightout.sh` while recording (`fight1`,
  `fight2`). With `scroll.py -60 -80` the view ended on an empty corner for most of the fight: leave the
  camera alone for footage, it follows the turns.
- A new game from `start.sh` with `topartyfight.sh`, then `KEEP_HP=1 fightout.sh`, recorded whole (7 min,
  `newgame`): the menu, the decree scroll (16-30 s), the opening show fight with the combat log (40-55 s),
  the party's arena fight with the Sligs and the floating chance to hit (1:30-1:55).
- The inventory (I, then I again) and the creation screen (CREATE CHARACTERS, a right-click on slot 1,
  NEW; the portrait clicked six times through the races, then the class buttons at x 250, y 11/27/35/59/67).
- `PT_NO_EDIT=1 arenatrip.sh` from `pens-after-scar` did not get to the arena: "rests: 0 calls: 0", and
  toarena.sh then walked to the gap without a call to answer (the rest never happened; the guide's
  restalarm warning about the pointer). The new game's arena was used instead.

## The Loader's window

- `python3 -m dsloader view` needs Tk: the container's python3 (3.13) has none, `python3.12` with apt's
  `python3-tk` has. On its own display (`Xvfb :56 -screen 0 1600x1000x24`) it opens at 1320x780 and finds
  the running DOSBox itself. **Its Dice log tab stays empty while start.sh's own dice log follows the game**
  ("The game is already started or followed by the dicelog command"): kill that one by pid and press
  Reconnect (1121, 71), then it attaches and fills as the fight goes.

## The original game, for the before-and-after splits

- A copy of the extracted game (`/tmp/stock`) run by DOSBox with GOG's `dosbox_darksun.conf` (its autoexec
  cut off; `output=surface`, `scaler=none`, `cycles=fixed 35000` to match the mod's pace) and an autoexec of
  `mount c /tmp/stock`, `c:`, `dsun.exe`: the window is 320x240, so `rec.sh`, `click.py` and `state.py`
  work on it as on the mod's game. Started with no click it plays the whole intro: SSI, the AD&D logo, the
  title (18-30 s), the sword and Athas with the lightning (45-58 s), the lore scroll (66-84 s), then the
  menu. The same save (`pens-after-arena`, copied in) loads there with the kit's clicks.
- A new game in it stopped at the arena's gate: key 6 and clicks south (160,165) didn't walk the party in
  (no dice log there for topartyfight.sh's checks). The splits used the save instead: the walk and Cermak's
  inventory (his portrait, 14,112), the same in both.

## Wake of the Ravager

- `RAV_LOADER=1 RAV_MENU=1 ravstart.sh`, then S: its window is 640x480 at 192,184 (moved to 0,0 and
  recorded at 640x480, halved with nearest-neighbour). The opening (the claws round the orb, 6-55 s), the
  first talk in Tyr (60 s on), then 3 and Return x4 into the street ambush, fought with `ravfight.py
  tabfight 160` and `ravdice.py` attached.

## Music

- Shattered Lands' music is General MIDI and can't be heard in this DOSBox (no MIDI device), so it was
  made from the game's own data: RESOURCE.GFF has 23 `GSEQ` chunks and CINE.GFF 4 (26-29), each an XMI;
  `xmi2mid.py`, then fluidsynth with FluidR3_GM. GSEQ 26 (CINE) opens near silence and builds to a first
  big hit about 33 s in. `LSEQ` and `PSEQ` sit beside them (the other music devices' versions).
- Ravager's music is the CD's audio: 40 Ogg tracks in its `MUSIC` folder (Track02-Track41).

## v3: the party clear of the log panel, and the sequel's new look (same day)

The user's notes on v2: shots with the party under the in-game combat log panel, the sequel's Shattered
Lands figures hardly shown, scenes that didn't show their feature well.

- **The panel covers the bottom right** (x 135+, y 120+ of 320x240), and in `fountain-user`'s ambush and
  much of the arena's Sligs fight the party stands under it. A second new game's arena fight
  (`start.sh`, `topartyfight.sh`, `rec.sh`, `KEEP_HP=1 fightout.sh`: `newgame2`) had the party left of the
  panel for the whole fight: the log, the chance to hit (`15+ (30%), behind 13+` at 19.5-21.5 s, the
  host's taunt over the screen from 22 s) and "Miss" with "Psychic Crush" over the figures (10-14 s).
  Check the panel's place in a frame of the take before cutting; `panel.sh hide` sent during
  `fightout.sh` didn't take (the panel stayed up).
- **The stock sequel** (plain `ravstart.sh`, no `RAV_LOADER`; `python -m dsloader.ravager narrow` on the
  folder first, run from `obsidian-edition/`): `xdotool key --window` reaches the Loader's copy but not the
  plain game at the Tyr talk; `xdotool windowfocus` then plain `xdotool key` works in both. Its opening
  ambush (3, Return x5, `ravfight.py fight 70`) and the same in the mod's copy look alike shot for shot,
  but the mod's four small figures bunch into one in the street: the inventory made the better split.
  `ravager-after-ambush` loaded in the stock game (`ravload.sh`'s clicks without `RAV_LOADER`), I, the
  portraits clicked (`ravclick.py 28 25` and `28 83`), then the same with `ravload.sh`: the stock party
  figures and paintings beside the mod's (`rav_stock_inv`, `rav_mod_inv`).
- **The Shattered Lands party in the sequel**: `ravtransfer.transfer(save, rav, inst, launch.DOS_DIR)`
  with `pens-after-arena` (the roster kept first and put back after), `RAV_LOADER=1 RAV_MENU=1
  ravstart.sh`, CREATE CHARACTERS (`ravclick.py 160 92`), a right click on each slot (70,56 120,56
  70,117 120,117), ADD (+70,+14), the list's ADD (252,46); EXIT (266,168), S. Cilla's party then walks
  Tyr into the ambush, and loses it (3rd-level characters against the sequel's Draxans).

## v4: the user's list of what to show (same day)

- **Whirlwind**: a new game (`start.sh`, `topartyfight.sh`), on Cilla's turn `sheetbyte.py 3 0x22 5`
  (an air druid) and `spellsetup.py 3=12`, U, the CLERIC kind (150,171), LEVEL five times to 6
  (Heal, Harm, Blade Barrier, Whirlwind, Restore Youth at x 176-248, y 59), Whirlwind (230,59), a Slig
  (128,120): the funnel and its name over her, the party beside it swept too. Then `HEAL=1 KEEP_HP=1
  fightout.sh` and `arenawaves.sh` (Cilla stayed dead: healparty.py doesn't raise one at 0 HP).
- **Semyon in his pen** didn't come: flag 770 set in memory in the pens (or before `leavearena.sh`, when
  gameflags.py found no place for the flags and set nothing) doesn't place him; the pens' master script
  places him as the party enters the region, so it takes the arena's own rescue (or the flag set in the
  arena with the flags in place, then the walk to the pens).
- **The large dice**: in the pens, I, a right-click on Gerakis's right hand (66,92): the Bone Long Sword's
  box with `1D8-1/1D12-1`, cropped close by `compose.py`'s new `crop` ([x, y, w, h] in 320x240, 4:3).
  `setitem.py 22 155` (a metal lotulis) said "no item record for 155 in SEGOBJEX.GFF": the sequel's weapons
  aren't plain records there.
- **The sequel's inventory again** after #398 (the thief skills and AGE where Shattered Lands' are), and
  `ravager-roost` in the stock game and the mod's copy: Reyhan's inn, the bed, table and chairs lower and
  the people at Shattered Lands' scale.
- An `ffmpeg x11grab` recording stopped writing at 283 s of 400 while still running (DOSBox restarted under
  it): stop it with `kill -INT`, and keep takes short.

## v5: the user's notes on v4 (same day)

- **Two figures on one square in Reyhan's inn** (`ravager-roost`): the save has the leader alone on the map
  beside Reyhan; the mod's whole-party-in-view spreads the others at the load and puts Gerakis on Reyhan's
  square. A control with `RAV_SKIP=figures,class_outfits` shows the same overlap. One step (Left held 1.2 s)
  takes the party off him: then Reyhan is his small self. Passed to its own thread.
- **The sequel's panel shows AGE only with the dice log attached**: `ravdice.py 880 OUT` in the background
  after `ravload.sh`, then I. Without it the panel had no AGE line.
- **Toggles on camera** (`toggles`, a new game's arena fight, Cermak's turn): the pointer moved onto a Slig in
  four `click.py X Y none` steps 0.25 s apart reads as a glide and brings the ring and `14+ (35%)`; R twice
  (the crosses off, then on: the log says each); L twice (the panel away about 3.5 s). Then `toturn.sh 3`,
  `panel.sh hide`, Whirlwind on the beetle at the left (32,120) clear of the party (`whirl2`).

## v6: items across, new weapons, thieves and Haste (same day)

- **The sequel's weapons at creation** (`newweapons2`): `kitbegin.sh`'s first steps (a human fighter, NEW, DONE)
  bring the weapon window; `click.py X Y none` on the new kinds names each (the two-hand sword 211,100, lotulis
  245,100, double spear 75,134, trikal 109,134, javelin 143,134, darts 177,134). A fighter can't take the trikal
  or the double spear (gladiators only): a click on them does nothing. The lotulis took (`starts with a plain
  stone lotulis`).
- **Items SSI's transfer turned into coins** (the walkthrough's import list: Hornblade, Drake Armor, Shimmer
  Armor, Drake Shield, Storm Ring, Iron Necklace, a Necklace; Draketooth a wooden Longsword, the Belt of Might a
  leather chest piece): a copy of `trap-user` with the nine records of Lex's backpack (items 243, 244, 242, 241,
  293, 2, 8, 21, 104 of SAVE 7) made those objects (`worldgear.game_object_item`, the link, flags and slot kept,
  as `setitem.py` does), in the work folder only (an edited save: never in `saves/`). Loaded in Shattered Lands,
  the pointer on each pack cell names it in the bar (`sl_items2`). `python -m dsloader.ravtransfer SAVE
  $WORK/rav` (no SL folder: CHARTRAN's way, every one a money bag) and the plain game: COINS, WOODEN LONGSWORD,
  LEATHER ARMOR (`rav_stock_items`); the roster put back, `ravtransfer.transfer` and `RAV_LOADER=1`: each item as
  itself (`rav_mod_items`). Both sweeps hover the same twelve cells on the same clock (`ravclick.py X Y none`,
  x 192/213, y 25-117), so the split lines up. Put the roster (and `dos/RAVITEMS.GFF`) back after. The user saw
  the pointer rest on an empty cell ("BACKPACK"): the takes `rav_stock_items2` and `rav_mod_items2` visit only
  the nine cells filled in both (192,25 213,25 213,43 192,62 213,62 192,80 192,98 213,98 192,117), 1.3 s each.
- **The sequel's title menu with the Loader**: `ravclick.py`'s first move there didn't take (the pointer read
  stayed 158,99) and a click started the game instead; **C** on the menu opens CREATE CHARACTERS.
- **Picking a pocket** (`pocket2`): `pens-after-scar`, the walk to Kurzak (ROUTE above), `pocket.sh 108 108
  Kurzak` until a success (the second: "Cilla lifts a metal short sword from Kurzak unnoticed", 200 XP).
- **Haste's aging** (`haste3`, `haste_after`): a new game's arena fight. A caster hit before its turn has its
  icons crossed ("YOU WERE HIT"): Cilla couldn't, so `spellsetup.py 2=9 29` and `toturn.sh 2` for Cermak; I (AGE
  18), U, LEVEL to 3, Haste with a slow press (a quick click didn't take), a click on Cermak (144,104): one cast
  hastes all four, each a system shock and a year (the panel: "Cilla ages 1 year (Haste): now 24"); the
  inventory then shows Cermak at 19.
- **The backstab** is the playthrough thread's `sl-skull-temple-backstab.mkv` (Cenna, the Skull Temple),
  cropped close.
- Music: v5's bed to 120 s, then RES 12 again from 10 s crossfaded in (5 s), faded out over the last 5 s.
  Each segment comes out 4 frames short (14 of them): the chapters run about a second early by the end.

## v7: a shorter opening, smoother music, creation (same day)

- **STORE and RECALL** (`storerecall2`, padded 1.5 s with `tpad=stop_mode=clone` because the take ended just
  after the recall): a new human fighter, the die (152,96) clicked until the dice log said `add up to 104`, then on
  camera STORE (115,190), the die twice (102, 102), RECALL (176,190): 104 and 35/35 back. The dice log prints no
  line for a recall: its last `hit points` line (29) is the last roll's, while the character got the recalled 35.
- **Psionic powers at creation** (`psipick`): DONE, the long sword in the weapon window, then on PICK A PSIONIC
  POWER the pointer on each icon names it (LEARN DETONATE, DISINTEGRATE, PROJECT FORCE, BALLISTIC ATTACK, CONTROL
  BODY); four clicks at (123,62) take four, the row closing up. Cropped to the window.
- **The opening** 4.5 s shorter (black 0.5, the sword 4.5, the scroll 3.5); CIN 26 now from 21.1 s, so its big hit
  still lands on the title card at 12 s.
- **The music** (`trailer/bed.sh`): v6 jumped about 7 dB from Track02 (about -21 dB mean) into RES 12 (about -14)
  over a short fade. Now each piece is levelled (CIN +2.5 dB, Track02 0, RES 12 -3), with 3-4 s crossfades, and
  Track02 comes back from 8 s under the Ravager section (a 5 s crossfade) instead of RES 12 restarting.
- **Even pixel rows** (the user's note: the speech box's letters looked uneven). DOSBox's 320x240 window repeats every
  sixth row (rows 5, 11, 17...), and scaling that 4x kept the uneven rows, which shimmer once the video is scaled down.
  `compose.py` now takes every clip back to the game's own 320x200 first (`geq` picking the window's row floor(1.2 Y);
  the sequel's 640x480 grab every second column and row floor((Y+0.5)*2.4)), then 4x whole pixels across and the
  height stretched to 4:3 smoothly (1280x800 nearest, then 1280x960 bicubic). `TRAILER_MODE=exact` gives square
  pixels instead (1600x1000). Players see 4:3: GOG's DOSBox and the Loader both set `aspect=true`. The game's own
  font draws W like an H with a bar: that is in the game. `crop` stays in 320x240 numbers.
- The weapon-window and psionic shots: close crops read as too zoomed (the user); the weapon window at a light crop
  (280x210) with one line on top, the psionic picks uncropped. The powers window opens over the weapon window: the
  game draws it there.

## v8: class portraits, new items, weapon traits, the sequel's monsters (same day)

- **The portrait follows the class** (`classpics`): `kitbegin.sh`'s start (the stock roster copied in, the
  title, CREATE CHARACTERS (165,92), a right click on slot 1 (64,52), NEW (110,57)), then `kitdrive.click`: a
  human's class clicked off before the next (x 250: gladiator 37, preserver 45, cleric 13, thief 69), fighter
  back, six portrait clicks (40,60) to the half-elf man (a portrait click gives the new race fighter), then
  thief (fighter/thief), thief off and preserver (fighter/preserver), and fighter off (it takes the second
  class off too), cleric, ranger (cleric/ranger). Eight portrait clicks from the half-elf man wrap round to
  the human man.
- **New items** (`newitems`): `pens-after-arena`, `giveobj.py 0 2660 2562 77 2585 2598 202 2629 2627 2625`
  (Kreenfang, Drakejaw, Galefang, Gutterward, Skycutter, Boots of Speed, Great Sword +3, Trikal +2, Javelin
  +1: the Loader copy's RDFF chunks whose item names one of `names.NAMES`), I, the pointer on each (x 193,
  y 22-112, then x 215, y 22-58), a right click on Kreenfang for its box. Member 0 there is Gerakis. Only
  some of the mod's items have an RDFF of their own; the rest are written into the game's objects.
- **Weapon traits** (`cah3`, `cah_log`): `fountain-user`, `setitem.py 43 21` (Lex's short sword made plain
  cahulaks; the leather shield left in the other hand), the fight (160,30), `toturn.sh 0`, the panel's level
  clicked to Detail (275,128) and expanded (+, 309,128), Tab and Return. The tangle came in the third of six
  tries (save against petrification needs 10+). The tangle's line is in **Detail and the All filter only**
  (Short leaves it out; Saves, Party and Damage too). Expanding left the panel scrolled back (a Latest chip):
  click the chip (230,169), then drag the scrollbar's handle (308, about 160) a game pixel a line to bring
  the lines wanted up, the chip covering the bottom row.
- **The sequel's monsters, stock and redrawn** (`drakes_stock`, `drakes_mod`): `ravload.sh ravager-roost`
  (with `RAV_SKIP=figures` for the stock pictures), the window moved to 0,0, `ravjump.py 0x42 85 15`, the look
  on Reyhan (two right clicks and a click at 150,128), Space at the orb, then a **click** (160,100) on the
  Cloud's flying-drakes picture (Space didn't pass it), `ravfight.py fight 50`. The fight starts 0.5 s after
  that picture goes; the party falls in about 25 s in the stock game and 30 s in the mod's (never saved).
  Put `rav/CHARSAVE.GFF` back after (`ravload.sh` copies the save's roster in).

## v9: psionic powers before the weapon window (same day)

- After mod PR #422 the creation's pick windows come one at a time (preserver spells, psionic powers, then weapon
  specs), each taken away after its picks. `psipick2`: the human fighter's DONE (278,182), the pointer on each power
  (123 + 17k, 62), four clicks at (123,62): three powers, then the weapon window alone (the fourth click took a
  weapon there). Recorded on DOSBox (the recompiled program didn't have the fix yet).

## v10: spells, powers and weapon specs in one creation (same day)

- The user: the weapon window went by too fast, and preserver spells belonged there too. `create4`: the half-elf
  man (six portrait clicks), preserver added (fighter/preserver), DONE (278,182). The windows come one at a time:
  CHOOSE A SPELL (icons in rows from 113,71, 17 apart; a pick closes the row up, four picks), PICK A PSIONIC POWER
  (123 + 17k, 62; three picks), then the weapon window (the six new kinds hovered, the lotulis taken; the dice log:
  "starts with a plain stone lotulis"). A single-class preserver gets no weapon window, so a fighter/preserver
  shows all three. The take's idle stretches (my checks between steps) are cut out in the spec (four segments).
- **`kitdrive.click`'s third argument is not a hover**: anything but 'right' clicks the left button, so a
  'none' there picks (v7's and v9's psionic hovers picked powers). Hover with `click.py X Y none`.
- The earlier weapon-window shot (`newweapons2`) is dropped: this one covers it with the caption.

## Water

No new area reached.
