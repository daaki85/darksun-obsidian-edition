# Docs review, 2026-12-08 (evening, after the lights)

Daaki's ask, after the last merge of the lights work (mod #677, #678; Recompiled #163, #165): the full review again,
redundancy, irrelevancy and bloat first. Six reviewers split by file ownership (release record and Loader; the four
split player pages with FEATURES, RAVAGER and HOW-THE-GAME-WORKS; the reference pages; the DEVELOPMENT pages and
playtest/; every picture, both repositories; Dark Sun Recompiled), each editing only its own files, then a
cross-check, the manual and patch notes regenerated, and the whole suite run (3,803 passed, 344 skipped, without the
games' files; CI runs them with both). Nothing was played. The reviewers' notes are summarised here.

## The short answer

- **Morning's split held up.** The four player pages repeat each other little; two rules had stayed in the wrong page
  (the night's to-hit rule in MAGIC, AD&D's turning table in HOW-THE-GAME-WORKS) and are moved. PLAYING-WITH-THE-MOD
  lost the one heading that wrapped the whole page.
- **The afternoon's changes had gaps.** #676 (combat log colours) was in no page and no changelog; it is now in the
  CHANGELOG, PATCH-NOTES, LOADER's accessibility, PLAYING-WITH-THE-MOD, RAVAGER's every-feature table and
  DEVELOPMENT-SCREENS. Seven merged pull requests had no CHANGELOG entry (#662, #670-#673, #675, #676); Recompiled
  had five without one (#151, #153, #157, #158 together, #161, #164) and #132 again sat under an older release.
- **Wrong facts fixed:** ITEMS listed Darts +1 as the game's (the mod makes it: `worldgear.DARTS_1`); the night bow
  example's numbers (needs 13+ hits AC 2 at THAC0 15, not "AC 1 against AC 3"); the torch's slot ("a hand", either:
  `lightslot.SLOTS`; the morning's unverified item); the dice log's dodge line under Spells and without its indent.
- **Repeats cut to links:** ITEMS' sequel bracers and Shadowseeker detail (ITEMS-RAVAGER holds them), two passages of
  ITEMS-RAVAGER that repeated RAVAGER's "Taking the party", KITS' sequel paragraph repeating "Past 13th level",
  GAME-BUGS' two rows of items with no picture made one, the Look box's fields and the defence modes' detail.
  The CHANGELOG's #677/#678 entries trimmed to the "short" rule. Recompiled: STATUS' own list of 0.2.0's changes
  (differed from the README) now links the release notes.
- **Added:** `immunity.py`'s DEVELOPMENT section (morning's open item); the lit-target bit (`LIT`, `lit_things`) in
  DEVELOPMENT-GRAPHICS; the acid table's mod-made sequel-kind weapons; Recompiled: #162/#164 in WIDE-SCREENS, #163 in
  RAVAGER-WIDE-MAP and DESIGN, the Decomp Buddy ping in RELEASE, four debug switches in DESIGN, Launch/Build in
  START-HERE.

## The twelve parts

1. **Redundancy**: above. Still there, proposed: PATCH-NOTES names the Eternal Light Coin's chest twice and the
   carried lights in two sections; window sizes and full-screen keys in three places (README, LOADER, DICE-LOG's
   intro); RAVAGER's bracers, materials and darts' rate paragraphs repeat ITEMS-RAVAGER and WEAPON-SPECS.
2. **Irrelevancy**: history cut from DEVELOPMENT-GRAPHICS ("until 2026-12-08 it drew only…"), DEVELOPMENT-INTERNALS'
   memory table (an 11-19 measurement), Recompiled PLAYING (the builder's history). Two RAVAGER.md pictures carry
   developer labels baked in ("in PR #274 now", "Approved 1753"): to recrop.
3. **Bloat**: shipped pages roughly level (moves, not cuts); HOW-THE-GAME-WORKS 73 to 70 KB. Further cuts need
   structure (below).
4. **Inconsistency**: Darts +1 settled (above). Code comments in `gamepatch.py` (lines 134, 594) say a shop pays
   "half"; `prices.py` pays 60% (code, passed on).
5. **Placement**: the turning table to MAGIC; the night's to-hit to PLAYER-GUIDE#hitting; the thri-kreen dodge row to
   the dice log's Fights; two playtest logs into the dated table of logs/README.md.
6. **Patch notes**: PATCH-NOTES now carries #676, #678, the clock from 08:00 and the cards' paintings; the elementalist
   sphere name left out as too small. The open release pull request #669 edits the same CHANGELOG, PATCH-NOTES and
   README: it will need this merged into it.
7. **The Loader**: LOADER.md and README checked against `dsloader/` (`__main__.py` switches, `.bat` targets, Alt keys,
   the reports' figures); `test_optionstable` passes; nothing left in the wrong page after the split.
8. **The other documentation**: every link and anchor (`test_doclinks`), every playtest tool in TOOLS.md, every module
   in the module map, the helpers' figures (`test_dsclog_room`, `test_dsclog2_room`). Recompiled: every runtime path
   and `DS_*` switch named exists.
9. **Missing**: added as above. Still missing: `dsclog.asm`'s entry-layout comment stops at +188 (lacks +190, the
   round); the mod has no picture of Day and night.
10. **Screenshots**: 79 mod pictures and 13 of Recompiled's opened. #676 dates every combat-log picture: the monster
    red is `#FF8484` in the Loader (`dicelog.png`, `dicelog-readable.png` still `#FF7070`) and the game's panel now
    replaces an area red under 4.5:1 (`combat-log.png`, `combat-log-detail.png`, `combat-log-expanded.png`,
    `combat-log-live.gif`, `recompiled-wide-view.png`; Recompiled's `wide-arena-night-fight.png`). #677/#163 date
    Recompiled's README picture `wide-tyr-day-night.png` (the torch barely shows). No mod picture is at night.
    Low: `kalzith-body.png` (Cilla before #503), `inventory-ranger.png` (old DAM order), `ravager-shop-panel.png`
    (Kalzith's old page), `fogbolt.png` and `recompiled-wide-view.png` break the picture rules. Orphans: none in the
    mod; Recompiled's `picker-hover.png` and `build-question-hover.png` are current but unused.
11. **Tables**: the doc-parsing tests pass; ITEMS' Darts +1 and acid rows fixed; 14 prices, KITS' sequel rows and
    PEOPLE's champions spot-checked against the code.
12. **Features**: FEATURES' day-and-night entry names the night's rules; the combat log's readable colours are in
    the pages FEATURES links. RAVAGER's every-feature table had "—" for the combat log's colours; filled.

**Is anything missing?** For players, only the pictures above. **Are items where they belong?** Yes, after the two
moves; the open structural questions are below.

## Proposals (not done)

1. Retake the six mod pictures #676 dated (in hand as a follow-up), and Recompiled's `wide-tyr-day-night.png` and
   `wide-arena-night-fight.png`.
2. MAGIC.md: drop its single "## Magic" wrapper heading as PLAYING-WITH-THE-MOD's was (needs `test_tables.py:194`'s
   `### Spell slots` changed).
3. The shop rule (CHA price table, 60%, buying back) lives in CHARACTERS#ability-scores; PLAYING-WITH-THE-MOD#shops
   only points to it. It reads better under Shops.
4. DEVELOPMENT-SCREENS (135 KB): the combat-log part (about 15 KB) to a page of its own. PLAYTESTING's
   spell-by-spell findings (about 9 KB) to a RESEARCH page. RESEARCH-RAVAGER-AUDIT's dated notes to HISTORY.md.
5. The root README's "What's new" to the last two releases; its "Documentation" list to three links.
6. Recompiled: WIDE-SCREENS' pointer section (6 KB) to a short list of rules; `docs/playtest/kalzith-shop.md` to
   `docs/research/`; put `build-question-hover.png` in PLAYING's first-start step, delete or retake `picker-hover.png`.

## What could not be verified

Race and DEX adjustments and initiative (game data); "about half as far again" for the lights (from the commit);
the sequel's Darts +1 price; ITEMS-RAVAGER's "Where" column; whether ITEMS' "Kalzith sells the Bracers of Defense"
still holds on a later shop page; whether Recompiled #164 reaches Wake of the Ravager (the code isn't limited to one
game; the entry names Shattered Lands).
