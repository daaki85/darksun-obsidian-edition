# Cloudkill and Blade Barrier by the book, 2027-01-02

**Under test**: branch `claude/cloudkill-blade-by-book` (issue #2099, findings 70 and 71; Daaki's picks), both helpers as built there. DOSBox, both games as the Loader starts
them, the dice log on. Memory edits for the test only, nothing saved.

## Shattered Lands (`loadsave.sh fountain-user`)

1. **Cloudkill** (Lex, `spellsetup.py 0=12 hp=300 57`, the party's levels set in memory, one cast on all four):

   | Level | Who | The log | Result |
   |---|---|---|---|
   | 4 | Seneca | none allowed | dies |
   | 5 | Jenna | "−4 Cloudkill on 5 HD", failed | dies |
   | 6 | Ester | d20 15, no adjustment, saved | no damage |
   | 12 | Lex | none allowed | the whole 7 |

2. **Blade Barrier, the first two builds failed**. The helper cleared its note "the blades are rising" at `PROBE_MOVE`, taken for a turn's start, and then asked `WHOSE_TURN`. The creature
   after the caster still got a second save as its turn began, and a caster who had saved was hurt at the next round. `PROBE_MOVE` is at the ROUND's start, for every creature in a loop, and the
   game writes `WHOSE_TURN` after the areas' damage of a turn's start.
3. **Blade Barrier, the build that went in** (Ester a 12th-level cleric in her own wall with Lex and Jenna): all three saved as it appeared (rolls 14, 20 and 14). In round 2 none of them was hurt, the caster first
   in the order and Jenna right after. From round 3 to round 5 each took the whole 8d8 as their turn began, "none allowed".

## Wake of the Ravager (`logs/files/2026-12-27-ravager-spell-casts-start.sh`, then the `-fight.sh` with `WHO=1 LIST=57 P1=1`)

4. **Blade Barrier** (Terrannus an air cleric; LEVEL five times, the second icon, two clicks): Thy'rokh failed (8, needed 14) and took 32, then 42 at his next turn with no save. Draxans who walked in took 36 and 49, "none
   allowed". A third wall over Ar'Anda, her saves set to 1: saved as it appeared, unhurt at her next turn, 31 with no save at the one after.
5. **Cloudkill** (Ar'Anda; levels set): Gerakis, 4th, died with no save; Thy'rokh, 5th, "−4 Cloudkill on 5 HD", died; Terrannus, 6th, saved and took nothing; two Draxans (9 hit dice) took 9 and 5, "none allowed".

What was learned is in the guide: [PLAYTESTING-SPELLS.md](../PLAYTESTING-SPELLS.md#spheres-slots-and-what-a-cast-does).
