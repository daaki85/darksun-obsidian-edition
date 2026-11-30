# The weapon window's WEAPON OF CHOICE for a Swashbuckler, both games (2026-11-29)

**Under test**: branch `claude/weapon-of-choice-title`. DSCLOG's and DSCLOG2's PK_WORD give "WEAPON OF CHOICE"
when the pick would give no skill (SPEC_OF_SHEET's SPEC_PLAIN: a Swashbuckler's, a warrior's THAC0 alone), and
LV_TITLE_OF "PICK A WEAPON OF CHOICE," to match; DSCLOG2's LV_DUE holds a Spellarcher to one weapon spec at every
level. Both helpers rebuilt with nasm before the play.

## Shattered Lands

1. A fresh container: `setup_game.sh`, `setup_ravager.sh` (dosbox, xdotool, innoextract were there; `pip install
   unicorn capstone` for the emulated tests). Xvfb `:55`, this session's flock holder.
2. `kitbegin.sh` (a fighter kept in slot 1, VIEW CHARACTER, window 320x240). NEW in slot 2 (right click 112,52,
   NEW 158,57): fighter off (250,29), thief (250,69), KITS (232,138), NO KIT off (240,106), Swashbuckler
   (240,114): `creation()` classes [8], kit 1. DONE (278,182): the weapon window comes up first (a thief has no
   spells), the long sword, dagger and short sword alone in use.
3. Off the slots: **PICK A WEAPON OF CHOICE,** / the name ([shot](img/2026-11-29-weapon-of-choice-sl-title.png)).
   The pointer on the long sword (72,35, moved with no click): **WEAPON OF CHOICE / LONG SWORD**
   ([the docs' picture](../../obsidian-edition/docs/weapon-of-choice.png)). **PASS.**

## Wake of the Ravager

4. `ravcreation.sh 0` (the Loader's start, CREATE CHARACTERS, NEW; its ROLLS 0 ends in a ZeroDivisionError on
   the mean, harmless). With `ravclick.py`: fighter off (255,29), thief (255,69), KITS (234,138), NO KIT off
   (250,106), Swashbuckler (250,114) (`ravkits.py page`: classes [8], kit byte 1), DONE (271,182).
5. The weapon window: **PICK A WEAPON OF CHOICE,** / the name; the pointer on the dagger (`ravclick.py 143 32
   none`): **WEAPON OF CHOICE / DAGGER** ([shot](img/2026-11-29-weapon-of-choice-ravager.png); the sequel's
   window is 640x480, `import -window` of its pid's window). **PASS.**

## The Spellarcher past 13th

Read in the code, not played: DSCLOG2's LV_DUE gave a half-elf fighter/preserver 2 from 13th fighter level, the
Spellarcher too, but WP_KINDS offers it the bow alone and WP_LESS_MINE takes away the bow it has, so WP_ASK
returned with nothing to offer (no window, no default filled). Now LV_DUE itself gives a Spellarcher 1 at every
level (`test_ravkits.test_spellarcher_one_spec`, levels 1-30, against a kitless half-elf fighter/preserver's 2
from 13th). Shattered Lands' LV_DUE gives every fighter 1 at any level.

## Learned

- The pointer can be put on a slot without a click by kitdrive's relative moves (its `click` without the press);
  `ravclick.py X Y none` does it in the sequel.
- A Swashbuckler made at DONE goes straight to the weapon window in both games (no spells to pick first).
