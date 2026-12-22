# 2026-11-29: spell areas over creatures, and the EXP label

Branch `claude/trails-over-creatures`, Shattered Lands in DOSBox, `fountain-user` into Pehtucl's ambush.
The sequel was not played: its two patches (`area_over_figures` at 7EC07h, `label_end` at 6CE37h) are
checked by the tests only.

## Spell areas over creatures (`area_over_figures`)

- With the fix: Ester cast Stinking Cloud on the Templar. The cloud was drawn over him and the creatures
  inside it rolled their saves ([picture](img/2026-11-29-stinking-cloud-over-templar.png)).
- Control: the patch's replacement set back to the game's bytes for one run, the same cast. The cloud
  also covered the Templar, and the creatures inside rolled saves too, in both runs.
- So one cast shows no difference. What the fix changes is the area's pieces laid on squares where
  a creature stands: those are what a lasting area (Stinking Cloud, Web, Cloudkill...) affects again on
  later rounds, and what a wall marks as blocked. That part is read from the code, not seen in play.
- The first control grab missed the cloud: the view moves to the next combatant about 0.7 s after the
  cast. Lex was hit before his turn (icons crossed out), so the turns were passed with `passto.sh 0`.

## The EXP label (`label_end`)

- View Character showed "EXP: 7433 (9000)" with the space; the multiclass lines fit too
  ("EXP: 3636 (4000 F/D)", [picture](img/2026-11-29-exp-lines.png)).
- Only a seven-figure XP with three class letters could reach the panel's edge, and that was close
  before the fix too.

## Water

No new area reached.
