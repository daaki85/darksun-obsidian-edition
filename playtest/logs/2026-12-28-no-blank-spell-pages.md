# 2026-12-28: CHOOSE A SPELL without empty pages, both games

DOSBox, this branch's helpers and Loader. Memory edits for the test, never saved: the members 400 XP short of a level, whole
spell levels known, one preserver knowing every spell. The XP came from a talk's award: Reyhan in Wake (`ravager-roost`),
Celgor in Shattered Lands (`selling-junk-celgor`).

| Who | Known | Opens on | LEVEL goes to |
|---|---|---|---|
| Wake, preserver to 12th | All of levels 6 and 4 | 5 | 1, 2, 3, 5 |
| Wake, Shinobi to 23rd | All of its levels 6, 5 and 2 | 4 | 1, 3, 4 |
| Wake, preserver | Everything | No window, the level up goes on | |
| Shattered Lands, preserver to 11th | All of levels 5 and 3 | 4 | 1, 2, 4 |
| Shattered Lands, Shinobi to 13th | All of its levels 4 and 2 | 3 | 1, 3 |
| Shattered Lands, preserver to 11th, first build | Everything | **An empty window on level 5**, and LEVEL stayed there | |
| The same, mended | Everything | No window, the next member's opens | |

A Scholar's second pick opened as it should, in both games.

**The empty window's cause**: `PROBE_PICK_ANY` counted the ten new priest spells, of 6th level, as spells the preserver could
learn, from 11th level on. It now looks no higher than 5th.

Not played: a plain thief past 20th level in Wake (its pages are the Shinobi's code; unit test), and Dark Sun Recompiled.
