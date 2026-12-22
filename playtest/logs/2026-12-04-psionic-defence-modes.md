# Test log 2026-12-04: the psionic defence modes (PSI_DEFEND), both games

Build: branch `claude/psionic-defence-modes` (PR #588): DSCLOG site 148 (5D761h), DSCLOG2 site 129 (61EE0h).
Memory edits only (powers known, PSP, WIS, a target's side for the click); quick saves and autosaves off
(`settings.json` for Shattered Lands, a `sitecustomize.py` holding `QuickSave.keys`/`.auto` False for `ravdice.py`:
`ravquick.py` keys FFFF FFFF). Nothing saved. `buildcheck.py psi_defend pd_try pd_score`: same as the EXE.

## Shattered Lands (`fountain-user`, the ambush's fight)

The game refuses a party member as a power's target ("can't cast Ego Whip there: not a creature that spell
can be cast on"); the target's creature +1Dh/+1Eh made 2/2 (a foe's: party 01 00) for the click takes it, put back
at once. Powers given by `setmem.py power=M:P` (8, rank 1). WIS: Lex 6, Jenna 20, Ester 19, Seneca 22.

| Attack | Target's defences | Seen |
|---|---|---|
| Jenna's Ego Whip on Seneca | Mental Barrier (20, 3 PSP); Ester's Fortress (16) | `Seneca's psionic defence (Mental Barrier, 3 PSP): d20 = 1`, PSP 55 -> 52 |
| Ester's on Jenna | Tower (18, 6), Thought Shield (17, 1) | `(Tower of Iron Will, 6 PSP): d18`, PSP 43 -> 37 |
| Seneca's on Jenna, PSP 0 | none payable; Ester's Fortress two squares away | `(WIS - 7): d13`: the Fortress not lent from two squares |
| Seneca's on Lex (WIS 6, Mind Blank) | Ester's Fortress a square away (16); Seneca's own (19) two squares away | `(Intellect Fortress from Ester, 4 PSP): d16`, Ester pays 192 -> 188 |
| Seneca's on Ester, PSP 3 | Tower (17, 6) unpayable, Fortress (16, 4) unpayable, Thought Shield (16, 1); Seneca (3 PSP left) can't lend | `(Thought Shield, 1 PSP): d16`, PSP 3 -> 2 |

## Wake of the Ravager (`ravhold.sh` with `RAV_LOADER=1`, the Draxans' ambush)

Only Ar'Anda could cast (the others' powers crossed out: hit this round, or their class); her WIS written 25 on
her turn for the checks (the creature's WIS and PSP go back to the sheet's at a round's start). Target's side
(+15h) 7 for the click. Powers by byte 2 (rank 1).

- **First run: the defence worked but the dice log had no line for it** (Terrannus paid 3 PSP, 31 -> 28, no
  defence line, nor any power check's): DSCLOG2's filters lacked DSCLOG's random(low, high) one (RANGE_FILTER),
  so neither roll was recorded in the sequel, ever. Fixed: the filter and DSCLOG's psionic-callers check
  (88h, 8Ah, 5Ah after "add sp,4") in DSCLOG2's rand stub, and `RavGameData.power_score_parts` from the sequel's
  own tables (SL's places would give garbage). The second run:

| Attack | Target's defences | Seen |
|---|---|---|
| Ar'Anda's Ego Whip (a failed check) | | `Ar'Anda#0 uses Ego Whip: power check d20 = 19, needs 15 or less -> it fails`, `power score 15 = 18 WIS - 3 Ego Whip` |
| on Terrannus (WIS 19) | Mental Barrier (17, 3); Gerakis's Fortress unpayable (PSP 3) | `(Mental Barrier, 3 PSP): d17`, PSP 31 -> 28 |
| on Terrannus, PSP 2 | Barrier unpayable, Thought Shield (16, 1) | `(Thought Shield, 1 PSP): d16 = 16 and 10`, PSP 2 -> 1 |
| on Terrannus, PSP 0 | Gerakis (WIS 22, a square away) lends Fortress (19) | `(Intellect Fortress from Gerakis#3, 4 PSP): d19`, Gerakis 27 -> 23 |
| on Thy'rokh (WIS 19), far from Gerakis | none | `(WIS - 7): d12 = 8 and 11 ... -> resisted` |
| on a Draxan | a monster's | `Draxan#23's psionic defence: d8 = 6` (no mode named) |

No crash or Illegal Op; both games' DOSBox up to the end. No new area: no water to note.
