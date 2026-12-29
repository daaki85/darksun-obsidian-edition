# 29 December 2026: 3.0.4 with its features joined

Under test: the release branch with the species enemy, Wake's four cleric spells, House Gazit's quest, the area editor's doors and Recompiled's
colors, on Dark Sun Recompiled built from the same (clean convergence in both games). Test edits in memory, nothing saved.

| Game | What was done | What came of it |
|---|---|---|
| Shattered Lands | a half-elf cleric/ranger made: classes, KITS, sphere, discipline, DONE | Rescuer offered; powers, species enemy, weapon and View Character windows in order; 27 of 27 PSI (`MULTI_FIND`, `PSP_SCORES` and `WP_HARVEST` now in the tail) |
| Shattered Lands | `pens-after-arena`, Gerakis made a ranger in memory | the window opened on the map; Vermin picked and logged |
| Wake | Tyr's street at 1920x1080 | the lighter map, the party in its own colors, soft shadows |
| Wake | Shooting Stars and Mountainous Barrier by a 30th-level cleric in the thieves' fight | the stars struck (6d10, then 48 each); the rock rose and stayed. Both go through `CAST_FIRST`, with the conjured weapons' check |
| Wake | House Gazit's psurlons on Hard, placed by script in Tyr's street, a rested party of levels 6 and 7, weapons alone (`ravfight.py tabfight`) | won in 7 rounds, one member dead; six fell, as four from an earlier try stood on the map |
| Wake | the same on Hideous, five with 100 hit points each | lost in round 4; lost in round 4 again with the party at levels 8 and 9 |

**Learned**

- The psurlons' hit points double on Hideous (100 each). Weapons alone don't win there. Spells and powers were not tried.
- `startat.py --rav 50 78 86 --run HEX` puts foes in Tyr's street: commands 25h, 22h (18, the object, 7) and 8 for object -441; difficulty is the word at DS:143Ah
  (0 Easy to 3 Hideous).
- A display's lock file (`/tmp/.X56-lock`) outlives a restart of the container: Xvfb then says the server is active. Check the pid in it, then remove it.
- `ravfight.py tabfight` outside a fight opens the Effects screen.

Not played: Storm of Vengeance and Elemental Swarm on this build (played before it was joined), the editor's doors, House Gazit's story from its start.

Water: none new.
