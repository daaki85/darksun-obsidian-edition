# 24 December 2026 · Travel time between areas, and waiting at a fire ring

**Under test**: branch `claude/travel-time-and-waiting`, both games in DOSBox (Shattered Lands from `pens-after-arena`, Wake of the
Ravager from `ravager-roost`), the jumps by `startat.py`, the clock read by `clockset.py`. Times are UTC. No save was made.

- 16:15 SL 38 to 10: +2 hours, 10 to 7: +6, "The party traveled 2 hours." and "... 6 hours." in the panel. 41 to 38, 7 to 11 (no neighbours): none.
- 16:16 The ring in the pens' fire room: the look did nothing. FAULT: a script run from its first byte ends at the 19h every game
  script opens with. The menu's script has none now. Two menus of five lines, the first with "What do you do?" over it.
- 16:22 Wait two hours: 08:21 to 10:21. Until dusk: 18:00, the room dimmed. Until dawn: 06:00. FAULT: "waited 1 minute, until
  dawn" for 12 hours (the seconds' low word read as signed). Fixed. Gerakis +3, +11 and +18 HP: his CON 22 regenerating, as at a rest.
- 16:24 Rest for eight hours: the priests' cures, the night's healing, "The party rested 8 hours."
- 16:26 The skimmer: 36 aboard (49), no time; 49 to 25, 4 hours; 25 to 12, 6; 12 aboard and off at 36, 6. "... 4 hours by skimmer."
- 16:27 20 to 26 at (73, 80), the Rod's square: no time.
- 16:28 11 to 10, set out at 15:47: arrived at 19:47, the night's colours on.
- 16:31 Enlarge on Gerakis (881 seconds left), then 38 to 10: "Enlarged ends on Gerakis" on arrival.
- 16:33 Wake 1 to 50: none. FAULT: the rule was not among those ported to the sequel (ravager.RULES_PORTED). Then 2 hours each way.
- 16:37 The Roost's room, rented: the menu came up, and a wait would have used up the paid night. Rests at once there now.
- 16:43 50 to 59: 48 hours, "The party traveled 2 days with the caravan."
- 16:44 Volcano 1's ring: its own script, a rest of no hours, no line about hours.
- 16:47 Area 51's ring: the menu, until dusk: 18:00. FAULT: "The party rested 9 hours." after it (left over from the volcano's rest
  of no hours). Fixed: only a jump of the clock right after a rest counts, and a wait or trip ends the watch.

## A wait of eight hours or more is a rest (17:05 to 17:15)

- FAULT, found by reading: the wait's way out of the rest was counted from past the site's NOPs, but a site's way back is the
  byte past its INT and number. The wait came out two bytes early, in the middle of an instruction. Right now in both helpers.
- 17:06 Shattered Lands, the pens' ring, 08:21 until dusk: the cures, "THE PARTY RESTS", each member's 8 hours, then "The party
  waited 10 hours, until dusk, and rested."; the clock on 18:00. Then four hours from the submenu: 22:00, one line, nobody healed.
- 17:12 Wake, area 51's ring, 10:00 until dawn: one rest's healing and "The party waited 20 hours, until dawn, and rested.",
  06:00. Then four hours: only the clock, and Gerakis's own regeneration (CON 22).
- 17:14 Shattered Lands with `travel_time` off: 41 to 38 to 10 took no time and gave no line; on again, 2 hours each.
- LESSON: the test suite opens its Loader and editor windows on `$DISPLAY`. On the game's display they cover it (a black grab, and
  the clicks go to them): run the suite with a display of its own.

## On Dark Sun Recompiled (17:30 to 18:05)

- Shattered Lands (4:3, `DS_WIDE=0`): the pens' ring until dusk, a rest of 10 hours; two hours; 41 to 38 to 10, two hours; the
  fountain fight won by hand, then again under Computer Control with ten right-clicks: every turn played, won in 5 rounds.
- Wake: area 51's ring until dusk from 09:00, a rest of 9 hours; two hours; Tyr to the caravan's desert, "2 days with the caravan";
  Raenika's garden under Computer Control with the right-clicks. No missing function in any log.
- LESSON: `loadsave.sh`'s two clicks at 15,255 fall outside the wide program's picture and may not skip Shattered Lands' opening:
  click inside it (150,150) until the title's menu is up, then load.
- 18:06 Shattered Lands in DOSBox, everybody at 1 PSP: a four-hour wait gave K'ratchek 48 (the others up to their most). PSP comes back
  with the clock, 1 for each 300 seconds, in a wait or a trip too: the game's own rule, found by the docs check.

## Codex's three issues (18:27 to 18:43)

- #1562, Shattered Lands: a quick save made on the skimmer bound for the merchants' isle (boarded elsewhere), then a new crossing boarded at that
  isle, and the save loaded during it. Without the fix the party landed at 08:22, no time passed and no line; with it, 12:22 and "The party
  traveled 4 hours by skimmer." The helper's note went from 36 to 49 within 0.1 s of the load, 7.7 s before the landing.
- #1561, Wake: the clock an hour before Thy'rokh's birthday (8 Thaumast), then Tyr to the caravan's desert. The birthday line came.
- FAULT, found there: the line said 7 and the sheet still held 6. A trip's hours pass as the map is read in, and the game puts the party's sheets
  back 1.6 s later. The look for birthdays now waits while the map is read in (`_map_loads`), in both games' logs. Played again: the age stays.
- LESSON: read the value back from the game some seconds after a line says it changed; the line alone proves nothing.
- LESSON: with `quick_save` off F9's page opens on the ordinary saves, so Return loads SAVE01, not the newest quick save.
- LESSON: a game loaded on the skimmer lands by itself after some 8 seconds.

## A save with nearly the same clock (#1562 again, 19:36 to 19:42)

- Shattered Lands, watched without a pause: the skimmer boarded at the merchants' isle, then the save made aboard loaded, its clock 2 seconds
  ahead: no jump to see, so the note stayed at 36 and the landing took no time (08:22).
- What tells a load: DS:0BC9h (4 while a map is read in) goes 4, 1 as the party boards, and 4, 1 again on area 49 only for a load. A landing
  has 4 with the region still 49 for 0.09 s, then the isle's number, so the note is cleared only when the map is up again.
- With the fix, the save's clock 5 seconds ahead: the note cleared 0.16 s after the map was up, 0.9 s before the pilot landed; 12:22, 4 hours.
