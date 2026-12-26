# 2026-12-22: a layout's additions to the game's own talks and scenes

Under test: the area builder's `hooks` and flag-reading `questions` (branch `claude/area-builder-tools`), and the
tribe village's sinkhole. A throwaway layout on area 12 held two questions for Laussa (GPL 78), a scene in her
place, and two ssurran hunters for the last battle (GPL 62). Saves `selling-junk-celgor` (Shattered Lands) and
`ravager-roost` (Wake of the Ravager), DOSBox, autosave and quick save off. Never saved. Memory edits: word 197,
flags 270 and 276, word 49, and the foes' HP in the battle.

## Laussa (area 10)

- Both questions sat above "Who are you?" with word 197 at 1. The first gave 100 XP, set its flag and left the menu.
- **First build: her other questions vanished after ours.** The body was a script of its own, called with 14h. The
  game clears every local when it loads another script and again on the way back (DSUN.EXE file offset D0BEh, from
  9BC8h; only once some yes/no local has been set). Her menu shows a line only while its local is set. Now the body
  sits in GPL 78 itself, and all five lines stay.
- The second question ended the talk without her farewell ("May you always find prey."). Her state (word 65) went to
  1 as after any talk, so her next greeting comes from another part of the script: the scene that replaces her talk
  has to go before 281, not before "What do you wish of me".
- With its flag set, that scene showed our line and her talk never opened.

## The last battle (area 10, back from the ancient city)

- Reached without the story: flag 270 on and word 49 at 1 (the summoned creatures beaten) or 2 (the commander),
  then `startat.py` to another area and back to 0x0A. The battle is in area 10 itself.
- Word 49 at 1: our narration, then the two hunters beside the party, then the game's own "Before you can reach the
  commander, some templars and their troops cut you off!". They took turns in the fight and fell (hp.py had set them
  to 1 HP too). The game went on to Wyrmias.
- Word 49 at 2: hunters brought in at (70, 30) stood by the party at (85, 22) after the commander's opening.
- Water: none seen.

## Wake of the Ravager

Reyhan (GPL 140, before 48): our narration once, then his own welcome and all five replies. The second talk opened
with his welcome alone.

## The village sinkhole (area 16)

With Gerakis, a gladiator, leading and Cilla, a druid, last: "The silt to the south is too smooth. A sinkhole! You
find a way around it." at column 8, word 172 at 1. The old test read the leader's class only.

## Found by the whole-set check, not played

The ruins' black stairs lead to (10, 13) in the maze and a move on the giants' isle to (49, 32). Both squares are
solid rock since the maps were reworked.
