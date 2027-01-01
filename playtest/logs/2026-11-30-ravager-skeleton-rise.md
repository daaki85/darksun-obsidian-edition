# The Crypt's bone piles rising, stock and redrawn (2026-11-30)

**Under test:** the sequel's Giant Skeleton redraw (picture 1602, the bone pile object 1343, and the
skeleton it becomes) as it rises from the floor of the Crypt (RGN043), recorded in the game for
RAVAGER.md's "The sequel's figures redrawn" (the user asked for the rise from the bones, not the
catalogue's walking GIF). Wake of the Ravager in DOSBox, `ravload.sh ravager-roost`; the stock run
with `RAV_SKIP=figures`. No save was made after the edits below.

**Steps** (the whole run: [riserec.sh](files/2026-11-30-skeleton-rise/riserec.sh) OUT.mkv HEX):

1. `ravjump.py 0x43 95 46` to the Crypt, by the stone portal; the opening talk closed with space.
2. Up six steps onto the portal's area trigger (95,40); Down a step back off it.
3. The camera set to 1400,504 over the room's bone piles ([cam.py](files/2026-11-30-skeleton-rise/cam.py),
   DS:1408h) and the view redrawn by opening and closing USE (24,20).
4. The script buffer patched in memory ([membuf.py](files/2026-11-30-skeleton-rise/membuf.py)): the
   trigger runs GPL 20 at offset 1377, and the last-run GPL sits in DOSBox memory (0x6f5c8 in the mod
   build, 0x6f5b8 stock); the code written there, `22 8f 05 91 05 3f 8f 00 8f 00` then `15 31`, is
   request 22h 5 (an object's state turned) on -1343, which plays the pile's six-frame rise.
5. Up a step onto the trigger again, recorded with ffmpeg x11grab (640x480 at 30 frames a second, 16 s).

**Seen:** in both builds all seven piles rise together; stock draws tall white skeletons with glowing
yellow ribcages, the mod the redraw at Shattered Lands' size with a sword and round shield, ribcage
lit. Each rise takes about 16 game frames. The GIF (`docs/developers/ravager-skeleton-rising.gif`, 204 KB) is
slowed to 90 ms a frame.

**What did not work:** patching GPLDAT2.GFF on disk (the script is cached once read); writing a map
record's step (+18h) or frame (+12h) (it does not animate); request 22h 9 (transform) swaps the pile
for the Giant Skeleton (-418) at once, with no rise.

**Water:** none in that room of the Crypt.
