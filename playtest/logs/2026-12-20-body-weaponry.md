# Body Weaponry's arm as a broadsword (2026-12-20)

What was tested: the psionic power Body Weaponry now makes the arm a broadsword in both games (unarmed
attacks cut for 2d4, or 1d6+1 against a large creature) and carries a new description (branch
`claude/body-weaponry-broadsword`).

## Shattered Lands

- Ester (Battle Dancer) with Body Weaponry, both swords moved out of her hands (`itemedit.py`, slot
  bytes 20 and 21).
- Against a man-sized foe: `2d4 = [1 + 3] -1 weapon ...` (as before).
- Against a Guard (large in the size tables): `1d6 = [5] +1 Battle Dancer (1d6+1 for 2d4: Body
  Weaponry on a large target)`.
- The USE screen's description box shows the new text in six lines:
  [picture](files/2026-12-20-body-weaponry-sl-description.png).

## Wake of the Ravager

- Thy'rokh with Body Weaponry, his gythka moved to the pack through the inventory screen.
- Before the Draxans were enlarged his claws rolled 2d4 and the bite 1d4+1, unchanged.
- With the Draxans Enlarged (`ravkeys.py effect C 32`; Draxans are man-sized in the size tables):
  `Thy'rokh hits Draxan for 9: 1d6 = [1] +1 Body Weaponry (1d6+1 for 2d4: Body Weaponry on a large
  target) +7 STR 19`. Dice log excerpt: [files/2026-12-20-body-weaponry-rav-dice.txt](files/2026-12-20-body-weaponry-rav-dice.txt).
- The description box was not pictured: Thy'rokh doesn't know the power (his Metabolic page holds
  Life Draining, Adrenalin Control and two more). The built copy's SPIN 248 carries the new text
  (checked in Python on the Loader's resources).

Not seen directly in either game: the damage kind (slashing) of the cut; the code sets it as the
thri-kreen claws' path does.

## The spells like it, as the books have them (both games)

Daaki's pick on 2026-12-20: the spells that part from the *Player's Handbook* and the *Complete
Psionics Handbook* made to work as the books say. Dice log excerpts:
[files/2026-12-20-spells-books-dice.txt](files/2026-12-20-spells-books-dice.txt).

Shattered Lands (Ester, a fire cleric made 13th-14th level, at the arena's Guards and the Templar):

- **Spiritual Hammer**: `Ester hits Templar for 14: 1d4 = [1] +2 weapon +1 Battle Dancer +2 Spiritual
  Hammer (level 13) +8 STR 20`; the hit needed 8+ against the Tab preview's 10+ (the preview does not
  count the plus: left as it is).
- **Flame Blade**: on a living Guard `+4 weapon` only; on the Templar made undead (race 9 in memory)
  `+2 Flame Blade on undead`.
- **Entangle**: `Entangle lasts 10 rounds (... dice 10d1)`; effects.py showed Stuck (8 rounds) two
  rounds on.
- **Summon Insects**: an Insect Swarm (50 HP) fights on the caster's side: the text now says so.
- **Psychic Crush**: the guards' psionic defence resisted every try, so a made save was not seen.

Wake of the Ravager (Thy'rokh, `ravlevel.py set 2 5500000 1 3,0,0 20,0,0`, a fire cleric of 20th level;
the Draxans Paralyzed with `ravkeys.py effect C 69`):

- **Spiritual Hammer**: `Thy'rokh hits Draxan for 11: 1d4 = [1] +1 weapon +2 Spiritual Hammer (level
  20) +7 STR 19`, needing 8+. A thri-kreen's later off-hand swing with it in the same attack had no
  plus (the hook works on the call's first swing, as `SIZE_DICE`).
- **Flame Blade**: the hammer item's type made 47 in memory (the hammer can't leave the hand while the
  spell lasts), the Draxans' sheet race 9: `Thy'rokh hits Draxan for 15: 1d4 = [2] +4 weapon +2 Flame
  Blade on undead +7 STR 19`.

Lessons: in Shattered Lands the hands are item slots 3 and 10 (`itemedit.py 2 3 slot=22` empties the
right hand); a caster hit that round ("YOU WERE HIT", crossed icons) can't cast: cast first in the
round. In the sequel a readied chatkcha in slot 2 stops a cast with "Failed, missile weapon in hand":
move it to the pack on the inventory screen (U, then VIEW INVENTORY); the spell's own weapon then
sits in slot 2 and can't be moved; the USE screen names a spell in its bottom bar while the pointer
is on its icon.

## The rest, played (2026-12-20 evening)

- **Magical Stone on undead**: both games already double the stone (Shattered Lands 79C5Ah: spell 4Bh and the
  sheet's race 9, x2; the sequel 83461h, spell 79h). Played in Shattered Lands: a living Guard took the 2 rolled; with
  a test hook adding 1d4 on undead, the Guard made undead (race 9 in memory) took 14 from 3 + 4, so the hook was
  dropped. The dice log now names it: "(doubled: Magical Stone against an undead)".
- **Insect Plague, Shattered Lands** (Ester taught it with `spellsetup.py 2=9 132`, level 5's third icon at 212,59):
  each creature's turn in the cloud rolls its save; failed, "takes 1 from Insect Plague" and Afraid; either way
  No Spell Use for a round. Rounds 1 to 4 for Arena Guards and the Templar.
- **Insect Plague, Wake of the Ravager** (Terrannus made an air cleric of 20th level: `ravlevel.py set 1 5500000 1
  1,0,0 20,0,0`, `ravmem.py slots=1:5:3`; level 5's third icon, 214,59; aimed at the thug beside the party, as the
  thief up the street had NO LINE OF SIGHT): with its record's dice made 1d1 alone, each thief took 1 and was Afraid
  every round, no save. With Shattered Lands' save byte too (+1Fh A1h): "Thief's saving throw vs Insect Plague
  (spell) ... failed", 1 damage; "saved", none. Five rounds and more.

Lessons: Wake's `ravgo.py` reports "stuck" once the thieves' talk box is up (it walked there): look at the window.
`shot.sh` grabs Shattered Lands' window only: for the sequel use `import -window` on DOSBox's window. On Dark Sun
Recompiled, `resthere.sh`'s coordinates need `DS_WIDE=0` (the wide view moves the ring), and `ravgo.py` and
`ravfight.py` don't follow the program: walk with `ravclick_recomp.py` clicks and fight with Computer Control.
## Dust Cloud and Psychic Crush's made save (2026-12-21, Shattered Lands)

From `sh tofight.sh 20` (fountain-user, every foe held, Ester's turn); memory edits, never saved.

- **Dust Cloud blocks a cast through it.** Ester (`spellsetup.py 2=9 115`, priest page 4, first icon)
  cast Dust Cloud on the Templar: a cloud of copies over the party's end of the street. The live
  walk map (DS:0556h) then had 71 squares with bit 80h (the sight block) under the copies, rows 86-95,
  x 53-68, with gaps between them ('.' squares: the block is only under each copy, not the whole
  area). Lex (`spellsetup.py 0=9 8`), the view dragged east (`viewto.py 1000 1500`), aimed Magic
  Missile at an Arena Guard beyond the cloud (screen 224,150): "Lex can't cast Magic Missile there: no
  line of sight". Control: the 71 bits cleared in memory, the same click cast it (25 to the guard).
  So the cloud blocks a line that crosses one of its squares; a line through a gap, or a target on a
  square of its own with no block (Ester shot inside the cloud on 2026-12-20), can still be reached.
- **Psychic Crush's made save does nothing** (`psychic_crush_negates`). Jenna taught it in memory
  (`setmem.py power=1:22`: power 160 = 138 + 22), the USE screen's discipline button (197,171) once
  to Telepath (it opens on Metabolic every time), the first icon; one Arena Guard freed of its hold.
  Fail: "takes 4 from Psychic Crush". Made (d20 13 +2 WIS = 15, needs 13): "saved: no damage (not 1)",
  its HP still 26.
- Tricks: the view jumps to whoever acts, so read the target's map place (foepos screen + camera)
  and `viewto.py` it before each aim.
- **The sequel's Spiritual Hammer in the off hand**: read in the code, not played. The attack routine
  runs once for each weapon (its item at [BP+12h]), so the hammer's swings in the off hand are a
  call of their own: SPELL_BLADES's "the call's first swing" test passes there too, and the plus is
  given. No change.
