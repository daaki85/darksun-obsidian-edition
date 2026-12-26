# 2026-12-21: Grey Isles Act 2, the pens, the glyph door and the choice

Under test: branch `claude/grey-isles-act-2-pens`. The staged tunnel (22), Merchants' Isle (36) and Tsalaxa
outpost (24) from `grey-isles/areas/sl/` were copied into `areas/sl/` for the play only. DOSBox 0.74 ran the
Loader's patched game from `selling-junk-celgor`. The party was moved with `startat.py 0x18 ...` and
`startat.py 0x24 63 33`. The only edits were the clock (`clockset.py 180000`, day) and the money (585 ceramic, so
the bribe could be paid). Nothing was saved. There were two runs: the first build, then the build with the
fixes below.

## The way in

- The pens' guard on the warehouse steps (99, 61), by day. "Halt! Nobody goes down there. House orders." I picked
  "We'll pay you for the way in." and got "A hundred ceramic. And you never heard it from me." The answer
  "Here's your hundred." shows only with 100 ceramic or more: with the save's 85 it was hidden. It took the money
  (585 to 485). Then "Say 'salt road' at the door, and the glyph won't touch you. I left the lock open."
- The glyph door (Use, the third button): "You say 'salt road', and the glyph goes dark. The door swings open!"
  The picture changed to the dark arch, and the party walked into the pens.
- **First build: the door flipped back at every look.** After opening, the door looked shut. A second Use (only
  "The door stands open. The glyph on it is dark.") showed it open, and a third shut again. The lever the switch
  is built from plays the scenery's animation script itself at every Use. So the explicit `toggle` cancelled it,
  and every look flipped it. **Fix:** the builder plays that script once more at the start of a switch on
  toggle scenery (`islesart.TOGGLES`). After that, only a `toggle` changes the picture. Second run: the door
  opened on the word and stayed open over a second Use and a jump back into the area. The hold's bars stayed
  shut. The tunnel's crawl seal (slice A) is built the same way and gets the same fix.
- The hold's bars (Use): "Bars and a chained lock close off the hold. Sleeping mats cover its floor." The first
  build said slaves slept there, but the hold has no slave figures, so the line now describes the mats.

## The choice

- The patriarch, after the pens were seen: "Have you thought about my offer?" now offers "We've seen your pens."
  He replies: "So you have been down to the cellar. The house trades in what sells. Say nothing, and this is
  yours." "You keep children in cages!" gets "They are ssurrans. In Draj, their young fetch a fair price at the
  arenas." "We'll keep quiet." gets "Good. The house remembers who serves it." Money went from 485 to 1,485. At
  the first meeting he doesn't offer this answer: it comes with the Met, Hired and Paid lines.
- The eldest young: "Unscaled ones. You come to take more of us to the arenas?" I answered "No. We came to get you
  out." He said: "Then let us go. We know the way home across the silt." I answered "Go. You're free." Then:
  "The young slip past you and up the stair, without a sound." All twelve left the map (none listed after).
- Up the steps (row 61): "Torches fill the warehouse. The captain shouts, 'Thieves in the pens! Kill them!'" Four
  house guards and the captain appeared. I fought it out (`PT_NO_EDIT=1 fightout.sh`): "Fight over: 4 rounds, 5
  kills; the party dealt 203 damage and took 3". The captain's talking figure in the barracks was gone. In the
  first build he stayed in his room, and in combat he had no path off his rug ("NO PATH FROM HERE"). So now he
  leaves when the alarm is raised, and the fighting captain comes with the guards.
- The pens' guard, talked to afterwards: "You let them go?! Guards! Guards!" He fought and died in 1 round.
- The patriarch: "Thieves! You robbed this house. Get out, before my guards finish you." The only answer is
  Goodbye.
- The isle's hall gate, by day, from (63, 33) on the isle: "The gate is barred. A guard on the wall shouts, 'No
  thieves in this house!'" The party stayed outside.
- **The barred gate showed the patriarch's face.** A message inside a `when` of a walk trigger didn't clear the
  last talker's face, as a walk trigger's own message does. **Fix:** a branch of a walk trigger is built as a walk
  trigger, and a test checks for the 54h before the gate's words. This is not replayed in the game. The same
  54h clears the face on every walk trigger already played.

## Not played

- The dead guard's key path: kill the guard instead of bribing him, then step on the stairs.
- A thief picking the lock, and the glyph without the word.
- Talking to the shaman, which waits for slice C.

## Water

None new. The pens have a trough (scenery only, no use).
