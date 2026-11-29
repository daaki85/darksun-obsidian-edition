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

## Water

No new area reached.
