# Priest spells in armour, both games (2026-12-28)

Daaki: a preserver/cleric in armour should still cast clerical spells. Branch `claude/priest-spells-in-armour`,
DOSBox, autosave and quick save off (every member below is a memory edit; nothing was saved).

## Shattered Lands (`fountain-user`, Pehtucl's ambush)

Seneca made a 9th level fire cleric and preserver, in leather with a scale chest piece.

- USE, MAGE: both spells crossed, NO SPELLS IN ARMOUR; a click says YOU CANNOT CAST SPELLS.
- USE, CLERIC: no cross, SPELLS LEFT. Magical Stone cast on the Templar (a miss, rolled in the dice log).
- Quick spells (a right-click on the top left icon): Magical Stone cast, 4 damage; the preserver spell refused,
  YOU CANNOT CAST SPELLS.
- Lex, a preserver of two classes with no armour on: the MAGE page not crossed.
- Seen, the game's own and left: this panel, as it opens (557DEh on), crosses a spell only for want of slots, so the
  refused preserver spell isn't crossed there. The redraw at 55F4Fh asks the test.

## Wake of the Ravager (`ravager-after-ambush`, the street)

Terrannus made a 7th level half-elf earth cleric and preserver, in his leather.

- USE, MAGE: crossed, NO SPELLS IN ARMOUR, YOU CANNOT CAST SPELLS. CLERIC: no cross; Cure Light Wounds on Gerakis,
  143 to 145 hit points.
- Quick spells: the preserver's crossed and refused, Cure Light Wounds and Bless not; Bless cast (its slot used).
- As an elf he casts from both lists in leather: the helper takes an elf of the own party for Ar'Anda, whose light armour
  never stopped her spells (`OWN_LIGHT`), so a test of this rule needs another race.

## For the next play

- The quick spells' queue is six **words** a member (the spell's number and 1): SL DS:4AFDh + 1Eh a member, Wake
  DS:445Eh + 22h a member. In Wake the panel is the leader's: keys 1-4 choose who leads.
- A hit before a member's turn crosses out all its spells and powers for that turn: look at another turn.
- Don't use the bytes after the fourth member's row as scratch (SL DS:4B75h): with a wrong word there no aimed spell
  goes off.

## Humans who changed class to or from preserver (the same day, branch `claude/dual-class-armour`)

Daaki's choice: by the book for these too. Before, only a human with a warrior class was stopped. DOSBox, memory edits, nothing saved.

- Shattered Lands, `fountain-user`: Jenna, a human in leather, made a 9th level fire cleric who was an 8th level
  preserver. MAGE: both spells crossed, NO SPELLS IN ARMOUR. CLERIC: no cross, and a first-level spell cast (9 left to 8).
- Wake of the Ravager, `ravager-after-ambush`: Terrannus, a human in leather, made a 7th level earth cleric who was a 6th
  level preserver. MAGE: crossed, NO SPELLS IN ARMOUR. CLERIC: Cure Light Wounds on Gerakis, 143 to 150 hit points.
