# 2026-12-01: the sequel's attacks of opportunity (#507) and the Chitinward arm piece (#528)

Under test: branch `claude/aoo-pair-helper` (PR #507) with #528's DSCLOG2 change, ARMOUR_WORN taking
the Chitinward's arm piece as armour (not bracers), as SL's DSCLOG has it. Wake of the Ravager, save
`ravager-after-ambush`, DOSBox 0.74, the sequel's dice log on. Nothing saved.

## What was seen

- The street fight after the ambush. Ar'Anda walked one square out of a thief's reach: the log said
  `Ar'Anda#0 walks out of Thief#18's reach: an attack of opportunity (2 more this round)` and the
  thief's swing followed. The rule works in the sequel as in SL.
- The bare-handed path (AOO_MAY) was not reached in play: `ravitems.py 3 --unhand` moved Gerakis's right
  hand to the pack, but he holds a Longsword +1 in the off hand, so he stayed armed and swung his weapons
  (RESEARCH-MEMORY.md's items note now says so). The emulator tests cover that path.
- The Chitinward's arm piece wasn't worn in play (no thri-kreen gladiator in this party); the helper's
  GL_ARMOUR is checked under the emulator instead (`test_the_chitinwards_arm_piece_is_armour`: the
  sequel's arm piece and body piece armour, a plain bracer type not), and the Loader's
  `test_chitinward_is_armour_in_both_games`.

## Water

No new area reached.
