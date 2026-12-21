# 2026-12-21: Cilla and the party award (a level-up's spell pick holds the award)

Under test: why Cilla (slot 4, preserver/druid/thief) seemed to get nothing from a party award (GPL 21h to 7FFEh)
in [the Act 1 follow-ups](2026-12-21-act-1-follow-ups.md#cilla-and-party-awards). Build: `obsidian-edition` at
e8355f59, DOSBox 0.74, `selling-junk-celgor`, never saved. The award: `kalprobe.py 217ffe03e8` (21h, 7FFEh, 1,000)
and the pens' defiler's Talk (`openshop.sh`'s first 16 lines). Each sheet's XP (+0) and highest XP (+4) polled
from memory as fast as it can read.

## Result: no bug, the award waits for the spell pick

The award reaches Gerakis, K'ratchek and Cermak within 0.3 s; Cermak's 1,000 takes him to 3rd level preserver
and the game opens CHOOSE A SPELL ([img](img/2026-12-21-party-award-pause/award-held-at-cermak-pick.png)). Cilla's
share comes only when a spell is picked: 13 s later in this run, "XP: Cilla +366" and her 3rd druid level
([img](img/2026-12-21-party-award-pause/cilla-share-after-pick.png)). EXIT and Escape don't close the pick
without a choice, so a player can't lose the share; a test that reads the XP, or reloads, with the pick up sees
her unchanged. In the follow-ups every award took Cermak past 5,000, so the pick was up each time.

Polled (sheet XP, highest XP), slots 0-3:

    .427 (8984, 8984) ...                          Gerakis
    .441 ... (4086, 4086) ...                      K'ratchek
    .712 ... (5929, 5929) ...                      Cermak: his level-up, CHOOSE A SPELL
    +13 s, spell picked: ... (4220, 4220)          Cilla
    then the dice log's prime requisite bonuses (+100, +22, +100, +33)

Earlier in the session a second Talk "gave Cilla the award alone": the pick from the first award was still up,
and that Talk's clicks closed it.

## The code (DSUN.EXE, both unchanged by the Loader)

- GPL 21h's handler (file A8BCh): for 7FFEh it walks the party with 1A0A:02E5h (the next slot after DX whose
  creature +6 is negative) and gives each the award routine 4251:005Ch (file 6B817h).
- The award routine: slot to creature and sheet (1A0A:32EFh: the party's slot table, 3 bytes a slot at +0C36h of its
  segment, kind 2 and the creature, then the creature's +4), creature +1Ch at most 2 and +1Dh bit 0, XP / classes added to +0 (2,000,000,000 at most), +4
  raised to it if lower (the highest reached: lower than +0 for every member in this save, so not a block), then a
  far call (0628:0057h) that runs the level-up, its spell pick included, before the walk goes on.
- Wake of the Ravager's award routine (file 744xxh, sheets 42h bytes from DS:19C5h) is the same shape, the
  level-up call after the XP: the same wait, read from the code, not played.

## Not played

- Wake of the Ravager in the game (the code read only).
