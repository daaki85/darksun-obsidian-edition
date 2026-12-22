# 2026-11-29: party members kept off a creature's feet

The user saw, in the trailer's Obsidian Edition clip (1:35), the half-giant Gerakis drawn half inside
Reyhan in Wake of the Ravager's Harbinger's Roost. Both games, the Loader's build of
`claude/party-spread-free-squares`.

## Why it happened

Reyhan's feet are at (1728, 1394), where four squares meet; the game gives the taken mark (tile 40h)
only to square (108, 87). Out of a fight each member walks to a square worked out from the leader's by
its facing; the formation's own test saw (107, 86) or (108, 86) as free, and a member resting there is
drawn into him. A member whose square is taken walks toward the leader's square instead and stops where
its way ends: once beside Reyhan, once inside the leader.

## The fix, played

- **Ravager, `ravager-roost`** (`ravload.sh`): at load no member rests within 16 pixels of Reyhan's
  feet. Walked round him with the arrow keys in five legs (left, right, below, back beside him),
  a 4-second watch (now `onfeet.py --rav 4`) after each: none on a creature's feet in any of them.
- **A member stepping to and fro** found on the way: the first build's choice of a free square round
  the leader counted the member's own goal as "another member's", so it left a square it stood on for
  its neighbour and back, every half second. Fixed (the member's own goal left out of that test);
  played again, the party stood still once the leader stopped.
- **SL, `pens-after-arena`**: the slave pens' gladiator (thing 248) stands between squares at
  (1612, 295). `walkto.py` to (1630, 312), (1600, 320), (1620, 280), (1640, 300) beside him, the
  checker after each: none on his feet; the party stood still at the end (three samples alike).
- Nobody else moves differently: the marks are only on while the routine walks the party, and the
  creatures' own walks (the Trustee, the people about Tyr) go on as before.
- The start-up tests on the real game files passed (3 of 3); DSCLOG's upper-memory room 38 paragraphs
  spare (the margin 32).

## Still so

- The leader the player walks onto someone's feet stands there (only the members' squares are
  chosen).
- In `ravager-roost` the leader is party object 2; object 1 is an undrawn empty slot that never moves.

Water: nothing new (the Roost was already noted).

## Follow-up, the same evening: the skips counted from the wrong place

On the recompiled program the opening bout crashed about 83 s in (a stack overflow, then "Null pointer
assignment"). Both helpers' site dispatchers return just past the site's number (site + 3), and every
skip is counted from there; FR_SKIP and FR_OUT_SKIP had been counted from the site's end. So
`formation_out` with the loop done went on in the middle of the "jmp" back (F9 FD: STC, STD), leaving the
direction flag set, and `formation_site`'s "goal already" path landed on "add sp,4" past its two pushes,
4 bytes off the stack (SL; in the sequel mid-instruction). DOSBox had not shown it in the plays above.
Fixed (FR_OUT_SKIP 5; FR_SKIP 42h in SL, 41h in the sequel, both written as target less site + 3), and
played again: SL's opening bout through to the arena fight (`topartyfight.sh`), the Roost walked round
Reyhan in four legs with `onfeet.py --rav` after each (none on his feet), and the recompiled program's
bout run (see darksun-recompiled).
