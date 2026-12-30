# The log's order, Look on the grates, KITS through a window (2026-12-30)

From Codex's playtest of 3.0.5. Dark Sun Recompiled, 1920x1080, except where DOSBox is named. Quick saves and autosaves off; hit points, a foe's claw
damage and one death were test edits.

| What was tried | Before | After |
| --- | --- | --- |
| Shattered Lands, Codex's save, a mastyrial's sting on members with 2 hit points | "Ulf has died", then "Ulf falls Out Cold, bleeding at -2 HP" | 11 of 11 deaths by poison: the fall, "takes 30 more damage, now at -3x HP", "has died" |
| Wake, Codex's save, the Great Feyr's fight: a real fall, then 30 points written into memory as a failed save would do (no foe at hand has such poison) | Not played | "Lanthazla takes 30 more damage, now at -33 HP", "Lanthazla has died" |
| Wake with no mod, DOSBox: Look on a grate of the Garden | An empty picture | Nothing changed |
| Shattered Lands, creation, WEAPONS closed with EXIT on a slowed game | KITS and pieces of the board in 2 to 3 of 3 closings | None in 6 |
| Wake, the same | Not filmed | None in 5 |

What was learned:

- **The death was real.** The log holds the "falls" line for one pass, and the poison killed in between, so the death came out first.
- **One who bleeds to -10** gets both "is at -10: X dies" and, later, "X has died". Left as it is.
- **Look's picture limit**: a thing with buttons that is wider than 85 or taller than 43 dots shows no picture (Wake 99F0Eh, Shattered Lands 8BBB7h).
  The grates (picture 1563) are 64x64, the cabinet (2546) 64x59. The campfire fits and shows.
- **A poison death on demand**: the mastyrial's claws set to 1 point of damage and the member at 2 hit points. Hit points written late count as one blow.
- **A window's last pictures on a slow computer**: stop only the thread named "game" with ptrace in short bursts (run 5 ms, stop 15 ms) and film at 30 frames
  a second. A program that is slow all over doesn't show them.

Three things Codex saw once:

- **A fight beginning out of sight after a rest**: made to happen, and no fault. The click that ends the rest's window, pressed twice, lands on the
  Garden's floor. The party walks there by the long way, from (38,9) to (90,10) in about 8 seconds, and meets a Great Feyr. The view stays, as Daaki
  chose ("Never move by itself"); H finds the party.
- **A raised ranger acting after falling unconscious**: Codex's log shows the end of the fight taking off No Attacks, Can't Cast and Stuck, and the ranger acting in
  the next fight. Codex saw it before issue 1965's mend, which puts them back. A new test has the case of a raised one who is Out Cold when the fight ends; it passes. Not played again.
- **The picture behind Look doubled** (at the Garden's cabinet): not made to happen. In Codex's picture all four quarters of the wide map show the same ground, with the
  right scenery over it. One drawing of the wide map probably took its ground from a single view, and nothing is drawn again behind an open box. Escape puts it right.
