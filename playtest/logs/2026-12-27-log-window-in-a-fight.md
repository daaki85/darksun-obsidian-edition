# 2026-12-27: the combat log's window that went away in a fight (both games)

The release's build on Dark Sun Recompiled, in the wide view.

| Game | Steps | Seen |
|---|---|---|
| Shattered Lands | `fountain-user`, three rounds of the ambush; R, a drag of the view, H; the pens; the names under Alt; F5 and F9 | all right |
| Wake of the Ravager | `ravager-after-ambush`, `startat.py --rav 0x32 91 13`, Escape, a blow at a soldier in the house, G for each turn | before: the log's window went away while the soldiers acted. After: it stayed (4 of 4 fights) |

- **Why**: the GUARDS window, up for a moment as a turn is held, makes the Loader take the log's window away. The helper puts it back from
  the map's main loop, which doesn't run while the foes act. 3.0.0 has the fault too.
- **The mend** (`dicelog.py`, `_window_hides_panel`): in a fight on Dark Sun Recompiled the Loader leaves the log switched on while a window of the
  game's is up; the program itself doesn't draw the log over one. DOSBox still has the fault: its mend belongs in the helper.
