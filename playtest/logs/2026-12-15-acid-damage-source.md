# 2026-12-15: the dice log's source for the rampager's acid

**Under test:** branch `claude/acid-damage-source` (dicelog.py `_fixed_damage`, `_spell_in_snapshot`), new games'
opening shows from `start.sh`, DOSBox 0.74-3, window 320x240.

**Before** (2026-12-14's shows on 2.21.5's Loader): after Celgor's Fireball, a failed save against the acid read
"Defiler takes 20 from Fireball", and the acid that killed him "takes 5 from Fireball (all it had: 28 rolled)":
Fireball's unused rolls of 40 and 28 matched (20 = 40 / 2; 5 <= 28). The acid's power (spell 178) has no dice in
its record, only a flat 20 (`spell_damage`: base 0, step dice 0, bonus 20), so it had no roll of its own to match.

**After**, four shows: every acid loss with a line named Acid ("takes 20 from Acid" on a failed save, "takes 10"
on a made one, "takes 5 from Acid, now 0/45 HP" for the blow that killed him). One failed save in show 7 read
"Defiler now 15/45 HP (-20)" with no source: the second claw's attack roll came in the same pass and shut the
spell's window before the pass's records, read before it, were told. That is fixed too
(`test_power_loss_read_before_the_next_attack` gives that same line before the fix); it is too rare to wait for
in a show.

Also seen, not changed here: the Loader's 45 HP for Celgor reads "Defiler regains 27 HP from Fireball" when his
Fireball's window is open; and one blow's acid passing his images reads "a spell from its own side -> no image
takes it" (the wording of the images' check for a power riding a blow that got through).

Water: nothing new.
