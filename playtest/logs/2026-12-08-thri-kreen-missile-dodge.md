# 2026-12-08: the thri-kreen's missile dodge, both games

*Branch `claude/thri-kreen-missile-dodge`. Daaki's ask: "From 7th level, they dodge spells the game marks as
missiles ... This is untested so far."*

**The rule in the code**: SL 7A9FDh (the sequel's 8654Eh), called from the "can it affect the target" routine
(7A085h) when its missile flag is set: the target's sheet race 8 (+18h; the sequel's +12h), its level (508:2Ah;
the sequel's 98:154h) 7 or more, and a d20 (1d20, 538:89h) over 8: the hit does nothing (60%, not 55%). The flag
comes from the weapon attack (58B00h: 1 for a shot or a throw), so it is **arrows, sling stones and thrown
weapons**, not spells. Before any saving throw, and no word in the game.

**The dice log** (the Loader only): the d20 known by the code after it (`DiceLog.DODGE_RETURN`, SL
`83c4043d08007e05b80100eb0233c05e`, its "33c05e" tail telling it from the same bytes at 8408Ch; the sequel's
`ravlog.RavDiceLog.DODGE_RETURN` `83c4043d08007e04b001eb02b0005e` at 86599h), and after a dodge no
"takes none of the damage" line.

## Shattered Lands (DOSBox, `fountain-user`)

`foeset.py N race=8 lv=9,9,0 hp=200` for the four (memory only, autosave and quick saves off), the speech
clicked away, every party turn passed (`passto.sh 99`) so the Arena Guards shoot:

```
Arena Guard attacks Lex with Wooden Bow (1d8): d20 = 14, needs 13+ (40%), hits AC 2, target AC 3 -> HIT
  Arena Guard hits Lex for 2: 1d8 = [2]
    Lex (a thri-kreen of the 7th level or higher) dodges a missile: d20 = 11, needs 9+ -> dodged: it does nothing
...
  Arena Guard hits Jenna for 7: 1d8 = [7]
    Jenna (a thri-kreen of the 7th level or higher) dodges a missile: d20 = 3, needs 9+ -> not dodged
  Jenna now 193/24 HP (-7)
```

29 bow hits, 29 dodge rolls, 15 dodged; a dodged hit took no HP, an undodged one did. The Guard's club, the
Templar's sword and the Templar's Cause Fear rolled none. (The first build printed "it does nothing" and then the
old "Lex takes none of the 2 damage: a protection or resistance took it"; the line now says "dodged: no damage" and
the hit is dropped from the unhurt list.)

## Wake of the Ravager (DOSBox, `RAV_LOADER=1 sh ravstart.sh`, the Draxans' ambush in Tyr)

Before the walk up the street: Gerakis given a bow and 24 arrows (`ravsetitem.py 14 700::2 13 701::1:24`),
the party's levels 18 (`ravkits.py levels M 18`) and HP 400 (`ravmem.py hp=M:400`). Once the fight began, the
Draxans' sheets (12, 14, 16) made race 8, level 9; Computer Control for all four.

```
  Gerakis hits Draxan for 4: 1d6 = [4]
    Draxan (a thri-kreen of the 7th level or higher) dodges a missile: d20 = 11, needs 9+ -> dodged: no damage
  Gerakis hits Draxan for 5: 1d6 = [5]
    Draxan (a thri-kreen of the 7th level or higher) dodges a missile: d20 = 19, needs 9+ -> dodged: no damage
  Gerakis hits Draxan for 4: 1d6 = [4]
    Draxan (a thri-kreen of the 7th level or higher) dodges a missile: d20 = 8, needs 9+ -> not dodged
  Draxan now 4/70 HP (-4)
```

**Found on the way**: Draxans made thri-kreen get the kreen's paralysing bite (the sequel's special attack 305):
with the party at its own levels they paralysed all four and the fight was lost ("YOUR PARTY HAS BEEN DEFEATED");
at level 18 the party saved. Computer Control shot only with the bow given (Ar'Anda's sling and Thy'rokh's
chatkcha unused), and `ravitems.py --bow15` did not show in the THAC0 (needs 13-16+).

## Water

No new area.
