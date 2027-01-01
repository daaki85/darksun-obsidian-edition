# Round 2, part 2 · Release review

Obsidian Edition 3.0.8 `2b0613434abffe1edef120071db8a46e3fbe7bcb`  
Recompiled 0.3.8 alpha `82b2de8b0823b2d824d156b5bee8c8efbee788a2`  
Linux, 1920 × 1080 wide. Fresh build after deleting the game and transfer build directories.

Reviewed the mod from `fe9fbb406` through the commit above, excluding the editor and playtest tools. Paths below start at `obsidian-edition/`. The timing tests used the project's RaisingTests stand-in. They establish what happens for those event orders, not how often a player encounters them.

1. **Wake can still charge maximum HP twice if old records outlive the map guard.** In `dsloader/deathrules.py` lines 575–582 the first sample one second after the last map read becomes the new baseline. If that sample still holds the dead companion and the next holds the raised one, lines 482–495 treat it like a scripted raising after 20 passes without a roll. Lines 519–547 subtract HP again from the already reduced maximum. Simulating a slow transition with the stale sample at 1.1 s gave 40 → 36 → 32, no second d100, CON still 15. The new regression test replaces the stale copy before the first eligible sample. In Shattered Lands the consumed cast prevents that replay.
2. **Shattered Lands can miss a real raising at a transition.** In `dsloader/dicelog.py` lines 4700–4710 and `dsloader/deathrules.py` lines 473–503, 572–582 and 594–598, the cast and dead-to-alive change must meet within a short window. Start reading the next map before the poll that sees the raised companion and the map reset forgets both. Waiting 21 passes between cast and result also lost the cast. Both simulations left 40 maximum HP, no survival roll and no weakness. Ending combat alone gave 36 HP and all four effects. A durable record of the completed raising would avoid both timing assumptions.

3. **Wake Heal tells the player a corpse was healed.** At `dsloader/dicelog.py` lines 6685–6693 the sequel formats the d4 without checking the target. Four casts on dead Clk'whrr all said “healed to all but” while the portrait stayed at 0/54. Living results matched the roll.

4. **Zero-bonus cures don't explain a dead target.** `dsloader/dicelog.py` lines 237–243 and 5608–5628 use the dice bonus as a Boolean. Cure Light Wounds and Blood Flow have a zero bonus, so the dead-target check is skipped, and a pending cure is recorded despite the failed healing. Wake's table at `dsloader/ravlog.py` lines 317–327 has the same zero. Blood Flow does give an unaffected message on its separate saving throw. The new test exercises only the +3 handler. Check the spell identity independently of the bonus.

**Distant attacks.** The signed test in `dos/shared_routines.inc` lines 4918–4925 stops on the first zero in uninitialised space or on the negative terminator. The writer in `dsloader/foeways.py` lines 67–104 limits the rows, pads with FF and writes the turn last. I found no infinite walk for either supported input. There is no explicit end address. A malformed list with no terminator can read beyond the buffer. An endless loop would need every fourth byte pair throughout the wrapping segment to stay positive and never match.

I also checked the tint, psionic book and script changes with their tests. No further player-facing findings. The full test run passed 519 tests and 463 subtests.

Played by Codex
