# Sound levels: Dark Sun Recompiled against DOSBox 0.74 (2026-12-13)

**Under test**: Daaki's answer of 2026-12-13, "have recompiled match the dosbox levels": the recompiled
program's Sound Blaster now follows DOSBox 0.74's volume rules (its branch `claude/sound-levels-as-dosbox`,
pull request 195).
The same sounds are played in the same game on both and the recordings compared, in both games.

**Builds**: the mod at `obsidian-edition` after its pull request 792 (8380bd28), with the kit as
the branch `claude/recompiled-sound-levels` has it; DOSBox 0.74-3 (apt's) with GOG's configuration, as
the kit starts it; the program built from `claude/sound-levels-as-dosbox` (Recompiled's pull request
195), its `build/ds1o` and `build/ds2o` of 19:31 UTC.

**Result**: the program is as loud as DOSBox 0.74 in both games. The same sounds come out within
0.02 dB RMS of DOSBox's (8 of Shattered Lands', 30 of Wake of the Ravager's, at the game's own
volume and at the Loader's full volume; one within 0.04), a test tone at each of the volume's
sixteen steps gives the same numbers to the sample, the sequel's CD music is within 0.06 dB and
Shattered Lands' FM music within 0.2 dB. Two things had to change in the program for it: the
card's mixer had to act (part 1's first column against its second), and a sound's samples had to be
joined by straight lines as DOSBox joins them (the second against the third). After Codex's review of
the program's pull request the volumes cross between its threads as one number, and the sounds
measured again came out the same (part 6).

## 1. Shattered Lands: eight sounds on both (20:15 to 20:22 UTC)

`pens-after-scar` loaded on each (`loadsave.sh`; the window 320x240; `buildcheck.py` same but its usual
lone `label_put`), then `soundlevels.py 104 106 23 53 96 0 5 60` (new in the kit: each sound through
DSCLOG's SOUND_REQ, 3 s apart, measured in the recording). The game's SOUND EFFECT VOLUME is its own 63
(the mixer's voice register 77h). DOSBox has no music here (GOG's copy sends MIDI to a synthesizer, and
the container has none); the program ran with `DS_MT32_PORT=1`, which silences its music the same way.

| sound | DOSBox 0.74: loudest sample, loudest 400 ms RMS | the program, samples held: | the program, straight lines between samples: |
|---|---|---|---|
| 104 | 2,963, -26.70 dBFS | 2,988, -26.23 | 2,964, -26.70 |
| 106 | 2,967, -31.22 | 2,988, -31.10 | 2,946, -31.23 |
| 23 | 2,984, -31.19 | 2,988, -30.06 | 2,953, -31.19 |
| 53 | 2,814, -34.22 | 2,988, -31.70 | 2,839, -34.23 |
| 96 | 2,913, -33.51 | 2,964, -30.82 | 2,817, -33.51 |
| 0 | silent | silent | silent |
| 5 | 2,988, -34.70 | 2,988, -34.69 | 2,984, -34.71 |
| 60 | 878, -39.27 | 887, -38.93 | 879, -39.28 |

- **Before the change** the program played every sound at one fixed level, 8,128 for a full sample
  (-12.1 dBFS), whatever the mixer held: 8.8 dB louder than DOSBox at the game's own volume.
- **With DOSBox's volume rule alone** (the middle column) the loudest samples agreed, but the hissing
  sounds were still louder: 53 by 2.5 dB and 96 by 2.7 dB. The cause: DOSBox's mixer draws a straight
  line from each sample to the next (`MixerChannel::AddSamples`), and the program held each sample's
  level until the next. A held level keeps all of a hiss's energy; a line takes some away.
- **With the lines too** (the last column) every sound's RMS is within 0.02 dB of DOSBox's, and each
  lasts as long (1.37, 1.54, 2.05, 1.47, 0.79, 0.15, 2.70 s on both). The loudest samples differ by up to
  0.3 dB: the two record at different rates (44,100 and 49,716 Hz), so they catch a line at different points.
- The program's own music (FM, when not silenced) is in `recomp-sl-fm-music.raw`: see part 4.

## 2. Wake of the Ravager at the game's own volume: seventeen sounds on both (20:24 to 20:31 UTC)

`ravload.sh ravager-after-ambush` in DOSBox and `RAV_NO_MUSIC=1 ravload_recomp.sh ravager-after-ambush` on
the program (no CD music under the sounds on either: DOSBox with the kit's data-only cue, the program's
folder without its `MUSIC` link), then `soundlevels.py --sequel 1 2 3 5 10 20 30 40 50 60 70 80 90 100
110 120 130`. The kit's start does not write the roster's volume as the Loader's launch does, so the
loaded game has the save's own 63: the mixer's 77h, and 99h for the sounds the game plays at 80.

| sound | DOSBox 0.74: loudest sample, loudest 400 ms RMS | the program |
|---|---|---|
| 1 | 5,364, -33.31 dBFS | 5,421, -33.32 |
| 2 | 5,364, -28.34 | 5,389, -28.34 |
| 3 | 5,364, -23.25 | 5,430, -23.26 |
| 5 (alone, later) | 2,849, -37.79 | 2,958, -37.80 |
| 10 | 2,303, -35.00 | 2,291, -35.02 |
| 20 | 1,595, -38.65 | 1,514, -38.66 |
| 30 | 1,929, -50.02 | 1,936, -50.04 |
| 40 | 2,987, -31.65 | 2,982, -31.66 |
| 50 | 2,965, -33.34 | 2,964, -33.35 |
| 60 | 2,608, -40.29 | 2,603, -40.30 |
| 70 | 1,548, -49.51 | 1,572, -49.53 |
| 80 | 2,940, -36.62 | 2,938, -36.62 |
| 90 | silent | silent |
| 100 | 2,988, -34.70 | 2,987, -34.71 |
| 110 | 2,913, -33.10 | 2,856, -33.11 |
| 120 | 2,436, -34.78 | 2,442, -34.79 |
| 130 | 977, -43.90 | 937, -43.94 |

- Every sound within 0.04 dB RMS, the two levels (77h and 99h) both.
- **A trap: the sequel's sounds 1 to 3 are loops, played at volume 80.** `SOUND003.VOC` goes on for
  more than five seconds (25,000 bytes at 10,989 Hz, played again and again), and the driver's mixer
  write for it is 99h. A sound asked for while a loop plays may stop the loop and write 77h first
  (the program's trace at 52.5 s: `out 225 77` twice, then the sound), may not play at all, and the
  sounds after it may keep the loop's 99h with no mixer write (76.6 s and 79.7 s in the same trace:
  sound 40 at 5,423, 5.2 dB up). Both engines did each of these, by when the request fell. So sound
  5, asked for 3 s after sound 3, first read 4,411, -32.63 in DOSBox and 2,948, -37.80 on the
  program; the window also catches the loop's tail (the recording lags the request by some tens of
  milliseconds). Asked for alone on both (after another plain sound) it is the row above. **For a
  level, ask for a sound from silence or after a plain sound, never after 1 to 3.**
- `DS_TRACE_OPL=1` on the program shows each mixer write with the driver's call: `ADV 8 +0CAD (0000
  0050 ...) -> 0225:0099` is the set-volume call with volume 80.

## 3. Wake of the Ravager at the Loader's full volume: thirteen sounds on both (20:35 to 20:39 UTC)

The same with `RAV_FULL_VOLUME=1` (new in `ravload.sh` and `ravload_recomp.sh`: the roster's SOUND EFFECT
VOLUME written full, as the Loader's launch does, `sfxvolume.set_roster`): what a player with the mod
gets. The mixer's voice register is FFh.

| sound | DOSBox 0.74: loudest sample, loudest 400 ms RMS | the program |
|---|---|---|
| 5 | 31,249, -16.99 dBFS | 31,830, -16.99 |
| 10 | 25,266, -14.20 | 25,771, -14.21 |
| 20 | 17,484, -17.85 | 18,060, -17.85 |
| 30 | 21,149, -29.22 | 20,949, -29.22 |
| 40 | 32,757, -10.85 | 32,675, -10.85 |
| 50 | 32,512, -12.54 | 32,512, -12.54 |
| 60 | 28,600, -19.49 | 29,480, -19.49 |
| 70 | 16,981, -28.71 | 17,703, -28.71 |
| 80 | 32,248, -15.82 | 32,243, -15.82 |
| 100 | 32,767, -13.90 | 32,756, -13.90 |
| 110 | 31,943, -12.30 | 31,457, -12.30 |
| 120 | 26,713, -13.98 | 26,685, -13.98 |
| 130 | 10,717, -23.10 | 10,254, -23.11 |

Every sound within 0.01 dB RMS, at full scale on both. Before the change the program played these
12 dB down (a full sample at 8,128), so with the mod the sequel's speech and effects were 12 dB
under its CD music on the program while level with it in DOSBox.

## 4. The music

- **Wake of the Ravager's CD music** (20:39 to 20:42 UTC): the title menu, 58 s on both. DOSBox with
  `RAV_CD_MUSIC=1 RAV_MENU=1 ravstart.sh` (new: the cue with the CD's music tracks, GOG's `game.ins`
  with its `music\TrackNN.ogg` paths made `MUSIC/TrackNN.ogg`; apt's DOSBox 0.74-3 plays the OGG
  tracks through SDL_sound), the program with `RAV_MENU=1 ravload_recomp.sh` (new: stops at the
  menu; its log: `[cd] play track 2`). The two recordings lined up (`files/2026-12-13-sound-levels-cdmatch.py`:
  the program's 5.95 s later, r = 0.996): the program at 0.9935 of DOSBox's samples (-0.06 dB), RMS
  -17.50 against -17.48 dBFS left and -18.18 against -18.16 right, the loudest sample 28,425 on both.
  Before the change the program played a track at 28,000 of 32,767: 1.4 dB down.
- **Shattered Lands' FM music** (20:42 to 20:46 UTC): GOG's copy sends its music to an MT-32 by MIDI,
  which this container cannot hear and the program does not play by default; the program plays the
  Sound Blaster's FM music instead (its own stand-in for `SOUND.CFG`: `sbp2fm.adv`, ADV 11, the file
  GOG's Wake of the Ravager comes with). **For the same driver in DOSBox, put the sequel's
  `SOUND.CFG` in Shattered Lands' folder** (`cp $WORK/rav/SOUND.CFG $WORK/inst/SOUND.CFG`; GOG's put
  back after). The opening on both, no key pressed, each recorded for 75 s and on until it was
  stopped (`files/2026-12-13-sound-levels-fmmatch.py` lines them up by their loudness: 87.7 s shared):
  RMS -28.81 dBFS in DOSBox, -28.61 on the program (+0.19 dB), each ten seconds within 0.34 dB. The two emulate the chip
  differently (DOSBox's own, Nuked OPL3 in the program: its right channel is the left a sample
  later, so left and right differ there and not in DOSBox), which is the rest. Before the change the
  program's FM music was 6 dB down (DOSBox counts the chip's samples twice).
- `recomp-sl-fm-music.raw` (the program's first run of part 1, music on): the music's peaks reach
  14,688 beside effects at 2,988. That balance is DOSBox's with the same driver.

## 5. Every step of the volume: a test tone in DOSBox (20:47 UTC)

`playtest/sound/sbsteps.asm` (new: a 5 KB DOS program, no game): a full-scale square wave through the
Sound Blaster's DSP, a single-cycle DMA block as the games' driver plays, once for each mixer setting.
Run in DOSBox 0.74-3 under another name (`dbsteps`, a copy of the program) with GOG's
`dosbox_darksun.conf` and SDL's disk driver; `playtest/sound/bursts.py` reads each burst's highest and
lowest sample.

| voice (04h) | highest, lowest | | voice (04h) | highest, lowest |
|---|---|---|---|---|
| 00h | 361, -364 | | 88h | 3,996, -4,028 |
| 11h | 488, -492 | | 99h | 5,393, -5,436 |
| 22h | 662, -668 | | AAh | 7,274, -7,332 |
| 33h | 892, -900 | | BBh | 9,814, -9,892 |
| 44h | 1,206, -1,216 | | CCh | 13,243, -13,348 |
| 55h | 1,627, -1,640 | | DDh | 17,863, -18,004 |
| 66h | 2,194, -2,212 | | EEh | 24,098, -24,288 |
| 77h | 2,964, -2,988 | | FFh | 32,512, -32,768 |

Voice FFh under the master volume (22h) 77h: 15,728; BBh: 24,118. Voice F0h: left 32,512, right 361;
0Fh the other way. After a mixer reset (00h): 32,512. These are the numbers of DOSBox's own
arithmetic (`sblaster.cpp`: a nibble n is the volume 2n + 1 of 31, 1.3 dB a step under 31; the master
linear), and the recompiled program's unit test (`tests/sb_mixer.c`) now demands them of the program's
real mixer, DSP and output, to the sample: it passes.

## 6. After Codex's review: the volumes cross threads as one number (21:27 to 21:31 UTC)

Codex's review of the program's pull request found that the four volumes (the voice's and the FM's, left
and right) went from the game's thread to the sound device's as four plain numbers: a data race, and a
frame rendered while a driver wrote the mixer could have half of the change. They now cross as one number
(`runtime/audio.c`; its test `tests/audio_gains.c` has one thread write the mixer while another renders
two million frames: before, a third to five sixths of the frames were mixed ones on a quiet machine,
and ThreadSanitizer named the race; after, none, and ThreadSanitizer reports nothing).
The program rebuilt, and six of the sounds again, as in parts 1 and 3:

| | sound | before this change: loudest sample, loudest 400 ms RMS | after |
|---|---|---|---|
| Shattered Lands, the game's own volume | 104 | 2,964, -26.70 dBFS | 2,964, -26.70 |
| | 106 | 2,946, -31.23 | 2,962, -31.23 |
| | 53 | 2,839, -34.23 | 2,979, -34.23 |
| Wake of the Ravager, the Loader's full volume | 40 | 32,675, -10.85 | 32,721, -10.85 |
| | 50 | 32,512, -12.54 | 32,512, -12.54 |
| | 100 | 32,756, -13.90 | 32,747, -13.90 |

Every RMS is the same to 0.01 dB (the loudest sample moves with where a line is caught, as between the
two engines).

Two things about the kit, found by running it from a fresh checkout (a git worktree of this branch):

- **`ravload_recomp.sh` needs the Loader's copies of the sequel** in the mod's `dos` folder (`DSUNLOG2.EXE`
  and the rest), which `ravstart.sh` makes with `RAV_LOADER=1`. A checkout that never ran it has none: the
  program ran the plain game under the mod's build (`no function at D70D2` in its first tenth of a
  second) and the script stopped with "not the mod's build". The script now makes the copies when they
  are missing (tried with `DSUNLOG2.EXE` taken away: "the Loader's copies made: ok", then the title menu).
- **`session.py stop $WORK/dsun.pid` leaves a program `ravload_recomp.sh` started** (it was not started
  through `session.py`, so it has no owner record): `kill $(cat $WORK/dsun.pid)`.

## 7. What was changed, and what is left

- **The recompiled program** (`claude/sound-levels-as-dosbox`): the mixer's voice, FM and master
  volumes act by DOSBox 0.74's rule; an 8-bit sample is worth 256 times itself (was 64); a DMA
  stream's samples are joined by straight lines; the FM chip's samples count twice; a CD track plays
  at the level it was recorded at (was 28,000 of 32,767); the volumes cross from the game's thread to
  the sound device's as one number (part 6).
- **The kit**: `PT_AUDIO` records the program too (`start_recomp.sh`, `ravload_recomp.sh`: SDL's disk
  driver, 49,716 Hz); `soundlevels.py`; `RAV_FULL_VOLUME`, `RAV_CD_MUSIC`, `RAV_NO_MUSIC`, and
  `RAV_MENU` for the program; `playtest/sound/`; `ravload_recomp.sh` makes the Loader's copies of the
  sequel when a checkout has none.
- **Not done**: the MT-32 and the UltraSound (not behind the card's mixer in the program; no level to
  compare here); the game menu's MUSIC VOLUME bar was not moved on either; DOSBox-X was not measured
  again (its rule is its own: 2 dB a step, hence the Loader's notch for it). The program's `--wav`
  writes an empty file while a sound device is open (its pump leaves the writing to the device's
  callback, which does not write the file): the kit records through SDL's disk driver instead.
- No memory was edited and nothing was saved; the games' folders are as they were (`SOUND.CFG` put
  back, checked: `mt32mpu.adv`). Water: no new area reached.
