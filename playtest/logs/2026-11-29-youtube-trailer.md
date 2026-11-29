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

## Water

No new area reached.
