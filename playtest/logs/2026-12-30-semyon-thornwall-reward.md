# 2026-12-30 Semyon's reward for Thornwall

**Under test:** `semyon.py`'s reply "We found what was in that crate." paying 250 XP a member, once, with the reward's sound (branch
`claude/semyon-thornwall-reward`).

**The play** (DOSBox, save `semyon-rack-user`, autosaves off; Thornwall carried set by hand, `gameflags.py 758=1`; `startat.py 0x29 97 47`):

| Step | Seen |
|---|---|
| The talk | the reply is offered, with his portrait |
| The reply picked | "So that's what had the guards so nervous!", then "Each party member receives 250 experience points!" |
| The sound | 53 r 0.99 in the recording between the pick and the last line (37, for comparison: 0.01) |
| The experience | 137 on each sheet: 125 (250 between two classes) and 12 for high scores |
| After it | his portrait and "A weapon like that is wasted on Draj's templars. Put it to good use when we break out.", then the menu without the reply |
| A second talk | the reply isn't offered, the experience as it was; long number 19's word 239 is 4096 (bit 12) |

Not played: picking Thornwall up off the rack (unchanged), and Dark Sun Recompiled.

**Learned:** the eye on Semyon wants a point about 24 above his thing's map position; at the position itself it is crossed out. The Look box opens at the
pointer, so its lips move with the view: `talkface.sh`'s search for the health bar finds them.
