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
| Recompiled, before (the priority set back to 1) | r 0.01 | r 0.04 |
| Recompiled, with the patch | **r 0.20** (0.15 and over is there, under the music) | r 0.02 |

The crowd's loop ends when the reward plays, as it does at any blow or cheer.

**Awards with no sound call of their own.** Most awards go through a reward routine that plays the sound just before it pays (Shattered
Lands' GPL 74, the sequel's GPL 27). These paid by themselves, without it. Daaki, 2026-12-30: "Yes, both games", so they have it now
(`scriptfixes._heard_awards`; `ravscripts`' `reward_sound_*`, `village_xp` and `kimindi_has_her_pick`):

- Shattered Lands (53): GPL 47, 62, 66, 68, 75, 76, 91, 92, 97 (three), 100, 101, and the two awards the mod added, GPL 69 and 79. GPL 92 asked
  for 52, which no other script plays, where GPL 91 has the same scene: a slip for 53.
- Wake of the Ravager (221): GPL 1, 9, 14, 37, 70, 74, 109, 110, 118, 187 (two), 188, 198, 246, 268, 272, 274, 300, 301, 313, 319. GPL 1 and
  268 asked for sound 75, which the game doesn't have.
- Left silent: small ones to one person for a skill (50 to 1,000 XP), such as finding a door or mixing a potion.

**Before the award, not after it**: after it, the windows of a new level came first, and the sound only when the last was closed.

| Heard | The reward's sound |
|---|---|
| Shattered Lands on Recompiled, the oasis cleared: `startat.py 0x2b 40 40 --run 14005d005b`, the box clicked away | **53 r 0.24** (58: 0.01) |
| Wake of the Ravager in DOSBox, Quelles' 75,000: `startat.py --rav 51 8 63 --run 14013c006d` | **221 r 0.99** (12, 59 and 65: 0.08 or less) |

The other scenes were checked in their scripts (`tests/test_sounds.py`, HeardAwardTests), not played.
