# Test log: the sequel's rest cures by sphere, Reflected Image's icon (2026-11-29)

Under test (branch `claude/ravager-parity-followups`): DSCLOG2's RP_FIND asking RP_KNOWS (the game's 62C00h, 588h:25h,
as the USE screen's list) before a priest casts at rest, and EF_ICON (site 108, 8ADB1h) giving Reflected Image's
Effects cell the spell's own icon.

## Found first: the rest's casts had stopped on a spread party

The first run (`ravload.sh ravager-roost`, the route below, test edits as on 2026-11-22) rested the party with **no
casts at all**, not even Ar'Anda's Cell Adjustment: `helpervars.py rp_spell rp_best` read 0 and 0, so RP_PASS never
ran. REST_PRE skipped on "a fight", read from DS:13FAh, and that byte reads 1 (the party not in one figure, as SL's
DS:1168h) on the map too since PARTY_LOAD spreads the party after a load. SL's REST_PRE asks PP_FIGHTING (the fight's
state, 3C10h:19h) instead. DSCLOG2's three other "in a fight" checks read the same byte: Turn Undead's new-turn reset
(TU), the Boots of Speed's AC 2 (PROT_AC) and SWEPT_NOW. All four now call PP_FIGHTING as SL's do; the byte is
PARTY_APART, used only by the spreading.

## In the game (the Roost, the Loader, the dice log on, about 21:45-22:15 UTC; nothing saved)

The route: Reyhan "1 3 4", Space, a right-click for the arrow, Left 4, Down 9, Right 14, the arrow on the second
doorway's steps (game 254,92 then 254,104 with the camera there), 6 (the party in one figure: the arrow keys move
only the leader), Up 7 (1968,1332, beside the ring), then **5** (the party spread again: DS:13FAh 1, the case under
test), the test edits (every member's HP 10, Terrannus status 1, both priests' slots 3 for levels 1-4, Gerakis
Poisoned), the look pointer on the ring's edge (276,131).

- "At rest: Thy'rokh casts Neutralize Poison on Gerakis (4th-level slots: 2 left)", then Cure Serious Wounds
  twice by Thy'rokh, then Cure Light Wounds three times by Terrannus and three by Thy'rokh, then Ar'Anda's Cell
  Adjustment until her PSP ran short. **Terrannus, an earth cleric with three 4th-level slots, cast neither
  Neutralize Poison nor Cure Serious Wounds** (the druid's spells; on 2026-11-22 he cast both): RP_KNOWS at work.
  rp_spell 248 and rp_best 7 after.
- **Reflected Image's icon**: Ar'Anda taught Reflected Image (sheet +3Fh = 08h), cast from USE (175,59) on her
  portrait: "Mirror Images on Ar'Anda", 1 charge. EFFECTS (122,171): the cell has the spell's own teal icon, as on
  USE, and "REFLECTED IMAGE (1 CHARGE)"; ef_icons 1.
  ![the icon](img/2026-11-29-ravager-parity-followups-icon.png)
- Ended: DOSBox and the dice log by pid.

Water: nothing new (the Roost's jug as before).
