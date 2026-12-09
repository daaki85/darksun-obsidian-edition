# 2026-12-09: no READ LANG. on the Effects screen in Recompiled's wide view

Under test: branch `claude/wide-effects-read-lang` (mod #684). The helpers' new `EF_WIDE` byte (DSCLOG +307,
DSCLOG2 +2079), which the Loader's `widesheet.publish` sets for a game it started wide, leaves a thief's
`READ LANG.` line off the Effects screen. The wide inventory's Skills already show the chance as READ. Daaki's
picture showed Cilla's Effects in the wide view with `READ LANG. 5%`.

Build: the mod's helpers rebuilt with nasm 2.16.01 (DSCLOG 9d49ad69, DSCLOG2 ddd07c76); Dark Sun Recompiled
`main` (9f24774) built with `tools/build_all.sh` on carried lists. The window was 1920x1080 on an Xvfb of
1920x1200, `SDL_RENDER_DRIVER=software`, `PT_TARGET=recomp`.

## Shattered Lands, wide (`PT_WIDE_SHEETS=1 loadsave.sh pens-after-arena`)

- E on the map opened the Effects screen (Gerakis first). Cilla's portrait (window 765,620) showed only
  `SHADOW-WALKER`, with no `READ LANG.` line: [picture](files/2026-12-09-sl-wide-effects-cilla.png).
- The inventory icon (535,900) opened the wide inventory. Its Skills list ends `READ 5`, the same chance:
  [picture](files/2026-12-09-sl-wide-inventory-cilla.png).
- `dsun.log`: no `no function`.

## Wake of the Ravager, wide (`PT_WIDE_SHEETS=1 ravload_recomp.sh ravager-roost`, then `widedice.py`)

- Ar'Anda (Preserver/Psionicist/Thief, portrait at 510,320) showed `SHADOW-WALKER` and `LIGHT ARMOUR
  CASTING`, with no `READ LANG.` line: [picture](files/2026-12-09-rav-wide-effects-aranda.png).
- In the wide inventory, Skills ends `READ 40`: [picture](files/2026-12-09-rav-wide-inventory-aranda.png).
- `dsun.log`: no `no function`.

## The 4:3 picture keeps the line (`DS_WIDE=0`, a plain dice log)

- Wake of the Ravager: Ar'Anda showed `READ LANG. 40%`, `SHADOW-WALKER` and `LIGHT ARMOUR CASTING`:
  [picture](files/2026-12-09-rav-43-effects-aranda.png).
- Shattered Lands: Cilla showed `READ LANG. 5%` and `SHADOW-WALKER`:
  [picture](files/2026-12-09-sl-43-effects-cilla.png).
- The first Ravager try used `widedice.py` with `DS_WIDE=0`, and the line was gone. That was correct
  behaviour for the test, not a fault: `widedice.py` stands for a Loader that started the game wide, so it sets
  `EF_WIDE` whatever the program shows. For a 4:3 check, attach `python3 -m dsloader dicelog --pid PID` (from
  `obsidian-edition/`) instead.
