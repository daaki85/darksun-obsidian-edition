# 27 December 2026 · Asking about a Celgor who died in the arena

**Under test**: branch `claude/ask-about-lost-celgor`. Times are UTC. Nothing was saved after a memory edit.

- 03:15 DOSBox, `pens-after-arena`. The number 138 loads as 7 (a game from before the show); set to 6 in memory (he died in
  the show). The Trustee: Who else is in the slavepens?, "What was Celgor like?", his new answer; the question gone after.
  Dinos: "What do you know about Celgor?", his new answer; gone after. The combat log panel stood over Dinos: `panel.sh hide`.
- 03:22 Dark Sun Recompiled, 1920x1080, a new game. The show's Defiler held at 1 hit point in memory: he died, 138 at 2, and
  6 once the party reached the pens (`startat.py 0x29`, the arena's waves skipped). Nobody in his pen. Both answers again.
- 03:29 A second new game, the Rampager held at 1: 138 at 5, Celgor in his pen. Dinos: "The defiler who killed the
  rampager?...", the Trustee: "Keep clear of that one. A defiler, and he killed a rampager. Mind you, he never gave me any
  trouble." Both as before. With flag 772 set by hand (Celgor killed in the pens) the Trustee says "He beat a rampager and
  died anyway."; the flag put back.
- Seen on the way, not this branch's: with Celgor there the Trustee's Look box read level 10 and 16/45 hit points
  (branch `claude/celgor-own-sheet` mends it).
- No "no function" in `dsun.log`. No water, jug or waterskin met.

**Learned**: to see either end of the opening show, hold one fighter at 1 hit point from the fight's start, then jump to the
pens with `startat.py 0x29` once the number 138 says how it ended.
