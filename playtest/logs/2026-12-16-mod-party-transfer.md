# 2026-12-16: the picker's party transfer keeps the mod's items

**Under test**: Dark Sun Recompiled's picker, with the Obsidian Edition beside it, handing **Transfer a party**
to the Loader's `dsloader transfer` (darksun-recompiled and mod branches `claude/mod-party-transfer`), against SSI's
own CHARTRAN. Daaki: "the game's own transfer utility knows only the original items ... a pretty big issue".

**Build**: dsun built with the transfer utility alone (`build/ct`, `GAME_BUILDS=build/ct`: the picker needs no game
built), run from `darksun-recompiled/` so it finds `../darksun-obsidian-edition/obsidian-edition`; `PYTHON=python3.12`
(the container's python3 has no tkinter). The Loader's dos folder made first with `launch.prepare_patched_game`
(the transfer reads `dos/SEGOBJEX.GFF`). Save: `saves/trap-user` (Lex, Jenna, Ester, Seneca).

1. The picker shows six buttons: the two games with the mod, the two plain, **Transfer a party** marked OBSIDIAN
   EDITION ("The mod's Loader: every item, kit and weapon spec kept") and SSI's ("the original game's items only,
   the mod's lost"). [Picture](img/2026-12-16-transfer-picker.png). The first wording ran past the button's edge
   and was cut down.
2. Button 5: the picker closes and the Loader's "Whose party?" save window opens; the save typed, the Loader's
   report lists each member's items "made for the sequel by the Loader" (Lex: Shocking Arrows, Ring/Protection,
   Short Sword, Pot of Water). Closing the report brings the picker back (dsun's log: "the Loader's party transfer
   is done").
3. In Wake of the Ravager (DOSBox, `RAV_LOADER=1 RAV_MENU=1 ravstart.sh`, `ravdice.py` attached): CREATE
   CHARACTERS, ADD Lex, the inventory: the Shocking Arrows in the quiver slot, the ring worn, the short sword in hand.
4. Control: `chartran.sh` on the same save, its roster put in the sequel's folder, the same clicks: money bags in
   the quiver slot, the ring slot and the pack, a plain bow (126 "NEW: 900" lines in its DEBUG.DAT).
   [Before and after](img/2026-12-16-transfer-lex-before-after.png).

**Lessons** (in the guide's Recompiled recipes): Tk's file dialogs under Xvfb take typed text only after
`xdotool windowfocus --sync` and `type --window`; a key left down in Xvfb by xdotool made the picker choose its lit
button as it opened (a KEYDOWN in its first events): `xdotool keyup Return` before starting dsun again.
No new area: no water to note.
