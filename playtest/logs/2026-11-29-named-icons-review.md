# Codex's named item icons: the review plays (2026-11-29)

**Under test:** branch `claude/custom-item-icons` (7656806c, Codex's): `dsloader/namedicons.py` redraws Gutterknot,
Drakejaw, Glasshewer, Thornwall, Gutterward, Ironbulwark, Hayneedle and Nightsliver, and the Bracers of Defense
get four pictures by AC (6, 5, 4, 2: 2502 and new 2730-2735). Against `origin/obsidian-edition` (b1927b8f, #355).

## Set-up

- Container set up fresh (`setup_game.sh`, `setup_ravager.sh`; innoextract had to be installed first).
- Start-up tests on both games' files: `test_start_files.py`, `test_icons.py` (with `DSUN_OBJECTS`), `test_ravicons.py`,
  `test_docicons.py`, `test_worldgear.py`: all pass on the branch.
- `loadsave.sh fountain-user`, window 320x240, `buildcheck.py` OK, each build in turn.

## Shattered Lands, the inventory

Jenna's twelve backpack items written as the twelve Loader items (`setitem.py N rec=HEX`), the inventory opened on
her, six grabs 0.4 s apart, the changing pixels counted over the pack:

| Build | Pixels that shimmer, all 12 icons |
|---|---|
| obsidian-edition (before) | 139 |
| the branch (after) | 19 |

Each new icon has one or two cycled pixels (`*` and `+` in its pattern); Ironbulwark went from 36 to 1, Gutterward
16 to 2, Thornwall 17 to 2, Hayneedle and Nightsliver 13 to 1. The #347 play set three cycled pixels as the least a
magic icon shows (`ravicons.SHINE_LEAST`). The shapes read well at game size: four bracer tiers that tell apart,
Gutterknot's knotted head, a thin white bone blade for Hayneedle.

## Wake of the Ravager (the Loader's built pictures, not a running game)

`ravicons.from_files` and `ravitems.picture` on both builds: the sequel's Bracer, Bracer +1 and +3 take the new AC 6
picture (+1/+3 get their green/blue shine from `ravicons.shine`: 20 cycled pixels); the twelve carried over by a
transfer keep their 1-2. Shattered Lands' bright gold 66 and 185 become the sequel's sand 193 (peach rims on the
bracers, Thornwall's crescent); 45, 64 and 65 stay gold.

## Result, round one

Changes needed (shimmer, the sequel's gold): Codex note `codex-notes/2026-11-29-named-icon-shimmer.md` in the
project files, sheets beside it. Not merged. No water noted (no new area).

## Round two: Codex's fixes (54ef37a2)

`namedicons.sprite` now walks each marked edge through the run by `(x + y)` as `icons.glow` does; gold inks are 45,
64, 65 (`A`, `o`, `g`); a new test asks every Loader magic icon for at least 4 cycled pixels (it also raised the
Boots of Speed, the Warden's Helm and the Veiled Robe, whose glints are now the water run 11-14). ITEMS.md, the
manual and `icons.py`'s header describe the drawn icons.

- Cycled pixels per icon (from the game's data): Gutterknot 8, bracers 10/12/12/14, Drakejaw 4, Glasshewer 5,
  Thornwall 18, Gutterward 16, Ironbulwark 20, Hayneedle 4, Nightsliver 5: about a tenth of each.
- The whole suite with both games' files (`DSUN_OBJECTS`, `DSUN_SL`, `DSUN_WOTR`): 3,558 passed, none failed.
- **Shattered Lands**, the same twelve in Jenna's pack: **128** changing pixels (139 before the redraw, 19 in
  round one), each icon shimmering in its run.
- **Wake of the Ravager, in the game**: `heirsave.py` (now taking `rec=HEX`) gave Lex ten of the items and Jenna two,
  `python -m dsloader.ravtransfer` made them the Loader's objects 22502, 22730-22734, 22554, 22556, 22494, 22590,
  22592, 22586, 22588, 22572; `RAV_LOADER=1 RAV_MENU=1 sh ravstart.sh`, ADD both, START GAME, "Lead on!", the
  Draxans' ambush, I. `ravburst.sh` + `cellshimmer.py`: the bracers, Drakejaw, Nightsliver and Ironbulwark fire,
  Gutterward and Hayneedle the water's blue, Gutterknot and Thornwall green, Glasshewer violet. Golds stay gold.
- Found: **the roster's inventory from the title menu doesn't cycle the palette** (no cell changed in 43 grabs);
  the same items shimmer once a game is started.

Result: pass. Merged into obsidian-edition with this log. Sheets: project files
`codex-notes/2026-11-29-named-icons/round2-*.png`.
