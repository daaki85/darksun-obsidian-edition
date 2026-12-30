# Questions asked twice, and two log faults (2026-12-30)

From Codex's playtest of 3.0.5, with its saves. Both games on Dark Sun Recompiled 0.3.5, 1920x1080, with quick saves and autosaves off.

| What | Before | After, seen in play |
| --- | --- | --- |
| The market's grate in Draj, No, then a step on (Shattered Lands, issue 2007) | asked at row 51 and again at row 50 | asked at row 51 alone |
| Out to the north and back onto the grate | | asked once again |
| Save on the grate after No, load, a step inside | | no question |
| Leave the grate after that load, and come back | | asked again |
| Yes | | the party climbs down to the sewers (area 28h, square 121,41) |
| Matthias and Zontorra as their fight starts (Wake of the Ravager, issue 2004) | `Zontorra gives Blinking to Matthias` | `Blinking on Matthias`, `Immune to Missiles on Matthias: missile attacks miss it` |
| A rest with CON 20 (Shattered Lands) | `+8` with no reason | `Ulf regenerates 8 HP (CON 20), now 72/76 HP` |

- **Why the grate asked twice**: the game runs a walk box's script at every square the leader steps on inside the box (SL 938Eh, caller 20087h), not only on
  the way in. The other places with such a question, 14 on seven maps, were found by reading the maps and not played one by one. Tests cover the way
  a question is built.
- **Why Zontorra was named**: Wake's scripts give effects with command 22h and request 23. The last number of it stands where a spell has its caster: 0 in
  12 scripts, 1 in 4 (GPL 164 and 238). Shattered Lands' scripts have no such request.
- **Not faults**: the Announcer repeats his order after No to "Yell something back" in the original game too (SL GPL 2 at 102Dh), and "Arena fights" counts
  one a trip, not one a wave.
