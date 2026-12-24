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
