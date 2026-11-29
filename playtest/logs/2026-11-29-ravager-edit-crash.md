# 2026-11-29: Wake of the Ravager quit in character creation (EDIT, then a portrait click)

**Under test**: the user's crash report (DOSBox-X closed after about 2 minutes of NEW/EDIT with class and race
changes), on `obsidian-edition` at b13bcde4 and on 10523ff2 (before PR #371), stock DOSBox, `RAV_LOADER=1
RAV_MENU=1 RAV_NOEXIT=1 RAV_STDOUT=1 sh ravstart.sh`, the Loader's dice log attached with `ravdice.py`.

## Found

- **The repro**: NEW, DONE (the weapon and power pick windows: 120,60 three times), the dice log attached, the
  member right-clicked (70,56), EDIT (107,57), the portrait (40,60) clicked once: the game quits with
  **"Illegal Op (gpl=49)"** (and Borland's "Null pointer assignment" on the DOS screen). The same on the build
  before PR #371: older than it.
- **Only with the kits rule on**: `RAV_RULES_OFF` halves narrowed it to 0x10000 (RULE_KITS). A dice log started
  without settings writes the ported rules into DSCLOG2's header, kits among them; without the dice log
  (ravstart alone) the header's rules are 0, so no kits, and the same clicks never quit. **A creation test of the
  sequel wants the dice log attached** (the Loader always has it).
- **NEW doesn't**: 8 race changes in NEW took the same path (KP_RACE reopening the disciplines' window: wanted
  3022, the window up 19504) and the game went on.
- **The cause**: KP_RACE (site 68, after the race routine's default class) reopened the disciplines' window
  through the creation overlay's stub (6BF3Fh) from inside the INT, with the interrupted overlay code's way
  back only in the INT's frame. The window's opening goes through other overlays, which can move the creation
  screen's overlay; in EDIT (the roster's overlays loaded first) it moved, and the IRET went back into whatever
  was there. DSCLOG2's CR_DRAW callers already push the way back as a far call's with BP (a frame the overlay
  manager fixes up).
- **The fix**: FRAMED (DSCLOG2) calls a routine in such a frame; KP_RACE's reopen and KP_CLASS's three panel
  changes (the disciplines reopened, a kit page opened, VIEW PSIONICS back) go through it. After it: the repro
  survives, the kits panel (KITS) follows the race change in EDIT, NEW with kit pages and class changes, and
  DONE into the party column.
- The dice log's "now 155/84 HP" (current over most) right after it attaches to a just-made member is its HP
  tracker's first look at the new member, not the game's numbers (the rosters looked at after DONE showed current = most); left as it is.

No water: no area reached.

## Shattered Lands' EDIT, and the dice log's HP lines (the same day, later)

- **Shattered Lands quit the same way**: `kitbegin.sh` (start.sh's dice log: the kits on), the member right-clicked
  (64,52), EDIT (110,57), the portrait clicked 8 times (a half-giant), then (250,26), which took FIGHTER off: the
  game stopped within 0.3 s (GAMEEND.TXT "Return code 01h, video mode 13h"). Without the Loader attached
  (`PT_NO_LOADER=1`: no kits) the same clicks went on, the panel turning to VIEW SPHERES. PROBE_WP_CLASS and
  PROBE_RACE_PANEL reopened the disciplines through the creation overlay's stub from inside their INT, as the
  sequel's KP_CLASS and KP_RACE did.
- **The fix**: DSCLOG's own FRAMED, WP_REOPEN_DISC and WC_BACK; PROBE_WP_CLASS's three panel changes and
  PROBE_RACE_PANEL's reopen go through it. After it: the repro survives (VIEW SPHERES up), FIGHTER back (KITS), the
  kit page, CLERIC with the page up (the clerical sphere's page, VIEW PSIONICS), 6 portrait clicks back to a human
  (KITS), DONE to the roster.
- **The dice log's HP lines** ("now 155/84 HP", "0 HP (-72)"): its HP, PSP and score trackers saw the creation
  screen's numbers (the die pressed rolls new levels and scores) as changes. They now only record while the screen is
  up (Shattered Lands' `creating()`; the sequel's `creation_up()`: the panel's windows DS:1134h, 1138h, both 0 in
  play, checked on `ravager-arslan`) and at the first look after it, and an HP record seen under another name is a
  first look. The sequel's EDIT repro with the dice log: no HP, PSP, score or max HP lines (earlier runs had 23 to 39); the SL run
  above: none.
