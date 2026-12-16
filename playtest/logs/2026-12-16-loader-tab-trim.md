# The Loader's tabs trimmed: both games (2026-12-16)

**Under test.** Daaki's choice (2026-12-16): All fields and Memory tools hidden behind Options' new **For developers**
switch, the Dialogue tab folded into the Journal tab (each talk with its portrait, **Name speaker...** and the
right-click on a name), and the Spells tab taken out (the manual's MAGIC.md has the spells). Branch
`claude/loader-tab-trim`.

**Set-up.** Xvfb `:55` 1440x900. `apt-get update` first, then `apt-get install -y python3-tk dosbox xdotool
innoextract` (python3-tk had "no installation candidate" before the update), `setup_game.sh`, `setup_ravager.sh`.
The window: `/usr/bin/python3.12 -m dsloader view` from `obsidian-edition/`.

## Shattered Lands

- `PT_NO_LOADER=1 sh start.sh` (no text dice log, so the window is the one Loader), then the window. DOSBox moved to
  (1110,650). The title menu took S only as a click on START GAME (`click.py 160 75`); the seal at (262,165); eight
  `boxclick.sh` 3 s apart ran the opening show to its autosave ("Auto - 15 Macro, 08:08 - after a fight").
- Tabs with the switch off: **Characters** | **Dice log**, **Journal**, **Options** (at 0,0: y 116, Dice log 760,
  Journal 843, Options 925 before the divider is dragged). [Journal](files/2026-12-16-loader-tab-trim-sl-journal.png):
  the Announcer (twice), Celgor and the Announcer, each with the game's portrait at 2x.
- Right-click on "Celgor" (820,542): the name box; "Celgor the Defiler" typed and Enter: the line took the name at once
  ([renamed](files/2026-12-16-loader-tab-trim-sl-renamed.png)). **In a Tk entry Ctrl+A goes to the line's start, not
  select-all** (Ctrl+/ selects all): the reset typed nothing over the name, so `speakers` was taken out of
  settings.json by hand afterwards.
- Options, For developers ticked: All fields and Memory tools at once, Alt letters shown, the divider moved for the
  Memory tools' buttons ([developer](files/2026-12-16-loader-tab-trim-sl-developer.png)); unticked: gone again, and
  `developer_tabs` false in settings.json.
- Keep a journal unticked (the click took on the label at 790,159, not the box at 731,159): after the next pass the tab
  showed the note "The journal isn't kept..." and this session's talk ([off](files/2026-12-16-loader-tab-trim-sl-journal-off.png)).
  Ticked again: the journal's own entries back.
- New docs pictures from this game: `docs/dicelog.png` (Find "Round 7", Escape, the divider dragged from 727 to 640,
  one wheel step down) and `docs/journal.png` (the window started again after the rename, wheel up to the day heading;
  the six grabs' cursor test at (661,545): grab 2 had none). `docs/options.png` from an export at `/opt/obsidian-edition`
  on Xvfb `:57` 1400x4200 with all eleven sections open (`developer` added to `options_open`): the logs pane starts at
  x 628 now that Memory tools is hidden, so the crop is x 620-1316, y 100 to 10 rows under Restore defaults (696x3540).

## Wake of the Ravager

- `ravload.sh ravager-after-ambush`, then `view --pid 7179`. **The sequel's DOSBox window is 640x480 after ravload**:
  at (1110,650) it is mostly off a 1440x900 screen and grabs show a corner; (800,420) fits.
- Uhubito's talk from where the save starts: L to hide the combat log panel, `ravclick.py 240 140` (twice: the first
  took the mouse) walked into his office, two right-clicks for the look pointer, the view scrolled, him at game
  (232,118), the Look box's first button (134,146), then "Who are you?" (40,165).
- [Journal](files/2026-12-16-loader-tab-trim-rav-journal.png): Uhubito's two talks, the replies, "You chose: Who are
  you?", **with his own portrait**. The first try showed his name alone: the old Dialogue tab never had the sequel's
  faces either (`art.GameArt` reads Shattered Lands' install). Now `art.sequel_portrait` reads the sequel's GPLDATA.GFF
  PORT pictures (PLNR, 72 by 72, `wotrart.decode_plnr`) in its RESOURCE.GFF's palette `PAL 1000`, shown at 1x (SL's
  32 by 32 at 2x). A first journal draw right after attaching showed Shattered Lands' last entries above Uhubito's
  until the sequel's save was read (the chain followed after the next window start: 2 entries).
- For developers ticked: [All fields and Memory tools](files/2026-12-16-loader-tab-trim-rav-developer.png) reading the
  sequel's creature record; switched off afterwards in settings.json.

## Checks

- Whole suite under `xvfb-run python3.12 -m pytest tests` (no game files): 4,400 passed before the fixes below; the
  failures were the stale manual pages and two tests' bare windows (no `keep_journal`, `_images`): fixed.
- Start-up tests with both games' files: 5 passed.
