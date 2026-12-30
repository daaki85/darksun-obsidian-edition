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

**The portrait, played again the same day.** Daaki: "I don't think this should be Semyon's portrait." The game's reward routine (GPL 74 at 87h) and the
Tari chief's talk (GPL 125) open the narration's box (2Ah) first, which shows the stone sun, and the talk sets its portrait again (54h) after. Now the
mod's own do too. Seen in DOSBox: Semyon's 250 and Dinos's 100 (a cooked vulture given with `giveobj.py 0 2636`) under the stone sun, then each man's
portrait and his menu as before. The Tari Guardian's skull shares the code and wasn't played. Some of the game's own awards inside a talk keep the
speaker's portrait (GPL 46, 68, 97, 101).

**On Dark Sun Recompiled** (wide view at 1920x1080, the same save and steps): the reply, his answer, the 250 under the stone sun, his portrait back, then
the menu without the reply; 137 on each sheet. No "no function" line in `dsun.log`. The sound wasn't recorded there.

**The Grey Isles and Draj** needed no change: all 145 experience lines in the area files are `message` actions, which clear the portrait (54h 0) and
bring the speaker's back (read in `areastory.py`; seen in the Isles' pictures of 2026-12-23, not in Draj's).

Not played: picking Thornwall up off the rack (unchanged).

**Learned:** the eye on Semyon wants a point about 24 above his thing's map position; at the position itself it is crossed out. The Look box opens at the
pointer, so its lips move with the view: `talkface.sh`'s search for the health bar finds them.
