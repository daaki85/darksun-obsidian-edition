# Docs review before 2.21.5 (15 December, evening)

Scope: everything merged since 2.21.4 (mod #784 to #896; Recompiled #193 to #213), both games, checked against the
code. Four reviewers by file: the release record and READMEs; the player's pages; the developer and playtest pages;
Recompiled's docs. No play: every claim was checked against the code, the tests and the playtest logs.

## Fixed here

- CHARACTERS.md's races table and its sequel note still gave dwarves and halflings a poison save bonus only: since
  #868 the bonus by CON counts against poison, wizard spells and rods, staves and wands, in both games.
- RAVAGER.md's "CON as in AD&D" row said the sequel is the same: its second saving-throw routine names no spell and
  gives the bonus on paralysis/poison/death and rod/staff/wand saves (GAME-BUGS.md#saving-throws).
- DICE-LOG.md: the power's own damage line (#864, `takes 20 from Acid`) and the dwarf's or halfling's save bonus
  (`+4 dwarf CON 17`) were missing.
- LOADER.md, README.md, DEVELOPMENT-INTERNALS.md: the Loader's status line during Recompiled's first-start build
  (#871) was described nowhere.
- DEVELOPMENT-INTERNALS.md: the freeze report's redaction and whole-line log tails (#873/#874), the memory folder
  setting (#878), and two game bugs left alone that #876's play found (the walking-music latch, the cutscene request).
- DEVELOPMENT-SCREENS.md (combat log keeps its place past 200 lines, #870); DEVELOPMENT-CONTENT.md (Celgor's show
  outcome kept until the numbers' table is there, #892).
- CHANGELOG.md: #850, #894 (Codex's tests) and #866 (the morning's docs review) had no entry.
- playtest/logs/README.md: three logs and four pictures were not indexed; six loose links moved into the table.
- The manual made again.

## Sent to the release thread (its files)

The 2.21.5 notes: the torch is looted from Celgor's body (his Bone Dagger is taken with Kalzith's switch on); the
board's second click starts a kind over only once all are picked; the sequel's save conversion takes the quick saves
(SAVQ) too; the DOSBox-X memory-read bullet in player words; the two Ravager-folder bullets merged. The 0.2.5 notes:
the date (15 December), the WEAPONS entry lists, an unsourced Windows timing.

## Checked and correct

Celgor's numbers (16 of 20 shows, his spells, AC and XP), the dwarves' and halflings' save bands, New spells
mid-game, the Sunstroke fix, the combat log's 200 lines, the Shinobi weapons, the music volume (159 to 100), the
board offsets +172 to +174, the helper sizes, every local link and anchor, every `--help` the docs quote.

## Not verified

In-game screens and coordinates in the playtest guides; the Ashen Robe dropping when Celgor dies.
