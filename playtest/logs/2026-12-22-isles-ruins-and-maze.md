# 2026-12-22: Grey Isles ruins and maze, first play of the drafts

Acts 3 and 4's drafts (private repo, `grey-isles/drafts/`) placed with `place.py` on Codex's maps of
21 December (before the reworked maps of PR 1272), on a local branch; nothing in this log changes the
maps. Save `selling-junk-celgor` (Gerakis, K'ratchek, Cermak, Cilla), moved with `startat.py`. Memory
edits for the test (never saved): the ring and the relic (objects 4603, 4602) and the Face-Binder (4613)
given by `giveobj.py`, word 177's bits, Ruler fallen cleared for the wait, HP lowered for the wait.
Pictures: `pr-assets` 83931be5, `pr-ruins-maze/`.

## The fault found first: no saved numbers left

With every draft placed, the start left the tunnel, the Cliff, the Druid's isle and every map after them
out ("No whole number left for a counter"). Each one-time search took a whole saved number, and SL has
47 free. A search now takes a bit of its layout's `Finds` word (this branch). After the fix all twelve
layouts build, with word 197 still free.

## The ruins (area 12)

- Night with starlight (clock 01:00, words 181 and 182 both 1). Walking to the black door crossed the
  ambush row: "'Leaving so soon?' the daughter calls. Then all six faces run like wax." The daughter and
  her five became six doppelgangers at once (01). `fightout.sh`: 4 rounds, 6 kills.
- The door's Look box says "Lever"; its third button: "The ring and the relic turn in the stone by
  themselves. The black door slides open!", the scream, 3,000 XP (02). Word 176 = 26 (fight, opened,
  shown). The door's picture sat half a figure right and down (the toggle anchor PR 1272 fixes).
- The stairs moved the party to the maze's foot (10, 13).
- Water: none seen in the ruins' yard or by the door.

## The maze (area 21)

- The device stand's Look box says "Junk". Its use with a full pack: the text, then "You can't carry any
  more! You put everything back.", and Device taken stayed clear (right). Given by hand after that.
- The black glass at row 60, then the mirror (Look "Lever"): "You make yourself look until the end..."
  (03); word 177 = 18592, and the glass opened.
- The patriarch's talk offered "Look at this." with the Face-Binder in Cermak's pack (a party test). The
  reply clicked was "We've heard enough": the ruler and both courts changed together, the ruler with 7
  mirror images (04; AC -6, THAC0 9). The look pointer had paused the game until the walk arrow came back.
- `fightout.sh` (1 HP each turn): 15 turns, the ruler killed. Walking onto row 79 then gave "The thing on
  the floor changes face after face..." and 15,000 XP: the `gone` test after a reveal works. The way out
  at row 71 took the party back to the ruins' door.
- Not played: the bound form ("Look at this."), the prisoner, the dark hall's traders, the lost-way rooms.
- Water: none seen.

## The pilot's wait (area 12)

"We'll wait here a while.": "You sit down by the skimmer...", and the clock moved 7,200 s (two hours,
05). The wait is a full rest: spells came back and HP rose (Gerakis 50 to 94). The dice log calls it
"rests 8 hours". It can be chosen again and again until the ruler falls.
