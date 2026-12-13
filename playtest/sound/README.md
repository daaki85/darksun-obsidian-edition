# The Sound Blaster's volumes, measured (2026-12-13)

A small DOS program that plays a test tone through the Sound Blaster at each setting of the card's
mixer, for reading off a recording how loud an emulator plays each. It needs no game. It was written
to make Dark Sun Recompiled as loud as DOSBox 0.74 (the owner's ask, 2026-12-13;
[the log](../logs/2026-12-13-recompiled-sound-levels.md)): the numbers below are what the recompiled
program's unit test (`tests/sb_mixer.c` there) demands of it.

- **`sbsteps.asm`**: a full-scale square wave (8-bit samples FFh and 00h, eight of each) through the
  DSP at 220h, IRQ 5, DMA 1, as a single-cycle DMA block at 11,111 Hz, the way the games' driver
  plays (and not the DSP's direct output: by its source, DOSBox's Sound Blaster 16 turns its sound
  channel on at a DMA block). One burst of 0.2 s for each setting, a third of a second apart: the voice volume
  (register 04h) at 00h, 11h ... FFh, then the voice full under the master volume (22h) 77h and BBh,
  the voice's left half alone (F0h) and its right (0Fh), 77h again, and the mixer's reset (00h).
- **`bursts.py RAW RATE`**: each burst's highest and lowest sample, left and right.

```sh
nasm -f bin -o /tmp/steps/dos/SBSTEPS.COM sbsteps.asm
cp /usr/bin/dosbox /tmp/steps/dbsteps      # another name: the kit's tools take a process named dosbox for the game
DISPLAY=:55 SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=/tmp/steps/steps.raw /tmp/steps/dbsteps \
    -conf $PLAYTEST_WORK/inst/__support/app/dosbox_darksun.conf \
    -c "mount c /tmp/steps/dos" -c "c:" -c "SBSTEPS.COM" -c "exit"
python3 bursts.py /tmp/steps/steps.raw 44100
```

## DOSBox 0.74-3 with GOG's settings (`sbtype=sb16`, `sbmixer=true`)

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

The voice full under the master volume 77h: 15,728; under BBh: 24,118. The voice F0h: left 32,512,
right 361; 0Fh the other way. After the mixer's reset: 32,512.

**The rule behind them** (DOSBox 0.74's `sblaster.cpp`): a nibble n is the volume 2n + 1 of 31 (a
Sound Blaster 16; a Pro sets the low two bits, which gives the same for an odd nibble), each step
under 31 takes 1.3 dB off the voice ("the soundblaster manual says 2.0 Db steps but we'll go for a
bit less", its comment), the master volume is linear, and an 8-bit sample is worth 256 times itself.
The games write 77h at their own SOUND EFFECT VOLUME (63 of 127: 20.8 dB down), 99h for a sound
played at 80 (15.6 dB down) and FFh at the bar's top. DOSBox-X takes 2 dB a step, so the same 77h is
32 dB down there: why the Loader starts Shattered Lands a notch up in DOSBox-X (`sfxvolume`).
