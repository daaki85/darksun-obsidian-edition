# Three redrawn Isles figures, 2026-12-22

Under test: the new SL sheets of `giant`, `patriarch` and `ruler` (`art/grey-isles/sl/`). Shattered Lands,
DOSBox, save `selling-junk-celgor`, `startat.py 37 65 49`, each run in its own copy of the kit and the game.

- All three stand side by side on the giants' isle with the right feet and shadows, old and new sheets shot from
  the same spot.
- Hostile, 25 HP each, the party on Guard: the giant walks, swings and hits, the ruler walks, hits and is
  killed, the giant is killed. No crash, no missing frame. The patriarch stood still in that fight; his attack
  frames were only checked as pictures.
- **A test layout with moved or added people crashes on entry** ("The game stopped with an error") when an actor
  has no matching row in `objects`: each actor needs `[null, [x, y, 0, 0, {the same art}]]` there, at the same
  x, y. Remove the row with the actor too.
- A walk trigger that reveals somebody runs for every member who steps on it: guard it with a flag, or copies of
  the figure appear.
- Water: none seen near the camp.
