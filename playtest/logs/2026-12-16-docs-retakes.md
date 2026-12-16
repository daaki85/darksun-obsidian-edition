# 2026-12-16: two docs pictures retaken (Codex's documentation review)

Under test: nothing changed in the game; two pictures Codex's review named as out of date.
Build: branch claude/docs-reorganise (the mod at 2.21.5 plus docs-only changes), DSCLOG as committed.

## The Loader's dice log on the opening show (`docs/dicelog.png`)
- Xvfb :55 started by hand at 1440x900 (start.sh's own is 1024x768), then `start.sh`, its text dice log
  stopped by pid, `python3.12 -m dsloader view` (apt python3-tk). The window 1320x780 at 0,0.
- Old picture's fault: "Defiler takes 8 from Fireball" after a failed Acid save (the attribution bug fixed in
  2.21.5).
- The show now has Celgor (his switch on by default) and he wins most shows: the first run (5 rounds) had no
  acid at all. The second run (9 rounds) had round 7: the Rampager's hit, "Defiler fails vs Acid", his Ashen
  Robe +1 CORRODED, "Defiler takes 20 from Acid, now 25/45 HP". Kept that view.
- **Lead (not fixed here):** when Celgor won, the log's last lines read "Rampager is killed" then "Defiler
  takes 7 from Magic Missile, now 18/18 HP": his hit points went 25 -> 18 as the show set him back to his
  pens record, and the log took the drop for damage from the last spell. Reported to Daaki.
- Driving the window under Xvfb (no window manager): keys reach the Find box only after `xdotool
  windowfocus --sync` on the Loader; the mouse wheel didn't scroll the dice pane, the scrollbar's down arrow
  (1297,757) does, a line a click; Return in an empty Find box takes the last highlight away. DOSBox moved to
  x 1325 before the grab.
- To re-run one show with the window attached: a scratch script did start.sh, the text log stopped,
  Reconnect (1121,71), Clear (1243,169), DOSBox to 0,0 and raised, the title's two clicks, S, the seal,
  25 boxclick.sh.

## Dark Sun Recompiled's picker (`docs/img/picker-hover.png`, darksun-recompiled)
- Built the plain Shattered Lands only (BUILDING.md's hand steps for build/ds1, then cmake; about 12 minutes
  on 4 cores with submodules and SDL2 installed), game/ds1 and game/ds2 linked to $WORK/inst and $WORK/rav.
- `./build/cmake/dsun` with no arguments: the picker, 600x412, five rows (the Obsidian Edition rows found the
  mod checkout remembered in dsun.ini): rows 1, 2, 4 "Build", row 3 "Launch" with Rebuild, row 5 Transfer.
  The mouse over row 3 (250,240) lights it; row 1 keeps Return's edge. `import -window` has no pointer.

Water: no new area.
