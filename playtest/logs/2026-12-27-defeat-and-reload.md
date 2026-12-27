# 2026-12-27: a defeat, a reload, and no autosave (both games)

Codex's fix for an autosave after a defeat with a banner still due, played on Dark Sun Recompiled with autosaves on.

| Game | Steps | Seen |
|---|---|---|
| Shattered Lands | `fountain-user`, the speech clicked away, the party at 1 hit point, G on each turn and F5 pressed all the while, "YOUR PARTY HAS BEEN DEFEATED", LOAD SAVED GAME, the same save, 12 seconds | no autosave (2 of 2) |
| Shattered Lands | the same load, then the ambush won | "Auto 15 Macro, 08:55 fight", as it should |
| Wake of the Ravager | `ravager-after-ambush`, `startat.py --rav 0x32 91 13`, the sword on the Draxan at the top of the room, the party at 1 hit point, G and F5 to the defeat, the save loaded again, 15 seconds | no autosave (1 of 1); F5 then made its quick save |

- `hp.py` and `startat.py` switch autosaves and quick saves off in `settings.json`: switch them on again before looking for an autosave.
- **A SAVE file copied to another number in Wake** shows the view of that number's last save (the roster keeps the view's limits),
  so the party isn't in the picture: no good for a fight test.
- In Wake the sword reaches only somebody close with a clear way. Whoever turns gray under it can be attacked.
- **The still view, wide** (1920x1080, the ambush at the fountain): the picture stood while the turns went round and Tab chose a foe; the
  wheel's drag moved it and H brought it back to the member whose turn it was.
