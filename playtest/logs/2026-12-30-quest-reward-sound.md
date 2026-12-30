# 2026-12-30 The sound of a quest's experience, silent in the arena

**Under test:** `gamepatch`'s `quest_sound` (branch `claude/quest-reward-sound`), from Daaki's play: water given to Semyon paid
the experience, but without the reward's sound.

**The scripts are right.** GPL 5 at 193h sets 750 and calls GPL 74 at 87h, which pays the party, prints "Each party member receives" and
plays sound 53 (EDh).

**The game's bug.** The sound routine (3172:0742h) skips a digital sound whose priority, the byte at +6 of its descriptor, is lower than
the playing one's. 53 has 1. The crowd's 36, 37 and 58 have 2, and GPL 2 starts 58 as the party comes into the arena: a clip of 3 seconds the
file itself repeats 100 times. Every award there is skipped until another sound ends the loop. The patch gives 53 the highest any has, 10.

**The sequel** has the byte at +8, and it is 1 for all 241 sounds: none holds back another.

**The play** (save `arena-celgor-user`, at the arena's gate; the award run as his script does it:
`startat.py 0x2a 30 10 --run 1602ee8710140087004a`, the sound recorded with `PT_AUDIO`, matched against the game's own clips):

| Build | The reward's 53 | The crowd's 58 |
|---|---|---|
| DOSBox, before | r 0.02 | playing |
| DOSBox, with the patch | **r 0.99** | r 0.96, up to the reward |

The crowd's loop ends when the reward plays, as it does at any blow or cheer.

**Awards with no sound call of their own** (not changed): about a dozen of Shattered Lands' (the "Congratulations! The party gains 2000 Exp!"
kind: GPL 47, 62, 66, 68, 75, 76, 91, 92, 97, 100, 101) and some twenty scenes of the sequel's. Their scripts pay without sound 53 or 221.
