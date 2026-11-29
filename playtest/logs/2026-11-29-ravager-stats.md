# 2026-11-29: Wake of the Ravager, THAC0 and saves as they stand (DSCLOG2's STATS)

Under test: branch `claude/ravager-true-thac0-saves`. The inventory panel, View Character and each weapon's
damage line should show the Loader's numbers (the weapon in hand, gear, spells), as Shattered Lands' do, and the
sheet's again with the Loader silent.

Set-up: DOSBox 0.74-3 on Linux, `ravload.sh ravager-templar-offices` (the Loader's start, `RAV_LOADER=1`); the
dice log `RAV_NO_SAVES=1 python3 ravdice.py 3000` (it answers STATS from its pass). No memory edit; nothing saved.

1. **Control, no dice log yet**: I (the inventory), Thy'rokh: `THAC0: 15` (the sheet's), `PPD 7`, no `T` on the
   weapon lines. ![before and after](img/2026-11-29-ravager-stats-before-after.png)
2. **The dice log attached**, Escape and I again: `THAC0: 8` (the +1 Gythka in hand: STR, its plus, the spec),
   `PPD 5` (CON 19's +2 on paralysis, poison and death, as the game's save adds it), `+1 Chatchka ... T10`,
   `+1 Gythka ... T8`. (The AC, the DAM line's +11 and `AGE: 8` changed too: the Loader's rules set on attach, not
   this change.)
3. **An item moved**: the gythka clicked into the pack (game 65,97 then 195,79 with `ravclick.py`): at once
   `THAC0: 10` (the chatkcha, now the only weapon; Shattered Lands' panel takes the first weapon ready the same
   way) and its line `T10`; the gythka back, `THAC0: 8` again. So RS_SYNC's request was answered before the redraw.
   ![item moved, View Character](img/2026-11-29-ravager-stats-item-view.png)
4. **View Character** (the inventory bar's first icon, 170,187): `THAC0: 8`, `PPD 5`, as the panel. Ar'anda
   (preserver/psionicist/thief), Terrannus and Gerakis looked at too (their portraits at 70,56, 117,56, 117,127).
5. **A thief's skills**: Ar'anda's inventory (74,171 from View Character): `THAC0: 14`, `PICK 90 LOCK 74 TRAP 65
   SLNT 85 HIDE 73 CLMB 94`, weapon lines `T13`, `T17`, `T14`.
6. **The Loader silent**: the dice log killed, 7 s waited, the panel drawn again (another portrait, then hers):
   `THAC0: 17` (the sheet's), the same six skills (no kit or effect on her: the Loader's and DSCLOG2's own agree),
   no `T` on the lines. ![thief, with and without the Loader](img/2026-11-29-ravager-stats-thief.png)

Not played: a spell's change (Bless, Barkskin) and a ranger's two skills (no ranger in this party): the Loader's
numbers are the Characters tab's (`weapon_hits`, `saves_now`), and `tests/test_ravstats.py` runs RS_RANGER and the
rest in an emulated CPU. Water: none looked for (no new area).
