# Obsidian Edition: DOSBox-X or GOG's DOSBox

An engine is the program that runs your game. DOSBox-X and GOG's DOSBox both let your computer run DOS games.
Use this page to check [which one starts](#which-engine-starts) and to adjust the picture and music.

For a wide view without DOSBox, see [Dark Sun Recompiled](RECOMPILED.md).
If you haven't installed the mod yet, [start here](README.md).

## Contents

- [The two DOSBoxes](#the-two-dosboxes)
- [Which engine starts](#which-engine-starts)
- [Why DOSBox-X](#why-dosbox-x)
- [What stays and what differs](#what-stays-and-what-differs)
- [What has been tried](#what-has-been-tried)
- [The picture](#the-picture)
- [The music device](#the-music-device)

## The two DOSBoxes

The game runs in an emulator of an old PC. GOG's release comes with one, DOSBox 0.74. The mod runs
it in a newer one, [DOSBox-X](https://dosbox-x.com), whenever there is one, and in GOG's DOSBox
otherwise. Choose in the Options tab's first section, **What runs the game**,
from the next start. A third way needs no emulator: [Dark Sun Recompiled](RECOMPILED.md),
an alpha, started in place of DOSBox when it is found and no engine is chosen there ([which engine
starts](#which-engine-starts)). Switching engines changes where Shattered Lands' saves are read:
[where your saves are](README.md#where-your-saves-are).

- **On Windows DOSBox-X comes with the mod.** The release's `dosbox-x` folder holds DOSBox-X's own
  64-bit Windows program, unchanged, with its licence (it is free software under the GNU GPL,
  version 2) and `SOURCE.txt`, which says where its source is (a copy of it is beside the mod's
  download).
- **On Linux and macOS** install DOSBox-X yourself, and point the Loader to its program with
  **Choose the DOSBox-X program...** in the **What runs the game** section; the tab then says which version it
  found. It needs **DOSBox-X 2025.01.01 or later**: an older one is refused, with the reason, and
  isn't used by default. So is an **OS-free** build (DOSBox-X's downloads with "osfree" in their
  name, on a release page of their own): it has no DOS of its own, so it can't run the game. For
  another DOSBox-X on Windows, the right download is `dosbox-x-vsbuild-win64-VERSION-portable.zip`, its `bin\x64\Release
  SDL2\dosbox-x.exe`.
- A DOSBox-X you choose goes before the one that comes with the mod. To play in GOG's DOSBox, choose
  **DOSBox 0.74, which comes with the game** in the same section. **Restore defaults** takes the choice away again (DOSBox-X whenever there
  is one) and remembers where your DOSBox-X is.
- **Wake of the Ravager**, started from the Loader, runs in the same engine: in DOSBox-X with its CD
  and its music tracks mounted as in GOG's DOSBox (GOG's `DOSBOX` folder isn't needed then), or in
  its own GOG DOSBox when that is the engine.

## Which engine starts

| What you do | What starts |
|---|---|
| Press **OBSIDIAN EDITION** in Dark Sun Recompiled's own window, or start `launch --recompiled PROGRAM` | That program, for this start, whatever the **What runs the game** section says. Its path is remembered. |
| Choose **DOSBox-X** or **DOSBox 0.74, which comes with the game** in the **What runs the game** section, then press **Play** | That emulator, even when Dark Sun Recompiled is found. |
| Press **Play** with no engine chosen (the default) | The first of these that the Loader finds: 1. Dark Sun Recompiled, at its remembered path or in or beside this folder (for Wake of the Ravager, only a program that has the sequel or can build it); 2. a DOSBox-X that works; 3. GOG's DOSBox. |
| Start `launch --dosbox` | DOSBox from then on: Dark Sun Recompiled isn't looked for until `--recompiled` names it again. |
| Press **Restore defaults** | The choice in the **What runs the game** section is cleared, so the default row applies again. A choice made with `--recompiled` or `--dosbox` is kept. |

The **What runs the game** section shows the engine the next start uses. When the Loader finds Dark Sun Recompiled, it is
the first in the list: choose it to go back to it after an emulator.

The line at the head of the Options tab's **Dark Sun Recompiled** section says whether the next start
is on it. The dice log says which engine runs as the game starts.

## Why DOSBox-X

- **More memory for the mod.** The mod's helper in the game, DSCLOG, lives in the PC's *upper
  memory*, a few blocks between the screen's memory and the BIOS. As the Loader sets them up, GOG's
  DOSBox has 152 KB of it and DOSBox-X 192 KB (its BIOS made smaller), so the helper has about
  40 KB more room to grow into.
- **Linux without root.** The Loader has to read and write the game's memory while it runs. With
  DOSBox 0.74 it does that through DOSBox's process, which on Linux needs root or a system setting
  (`kernel.yama.ptrace_scope=0`), and GOG's DOSBox is a Windows program there besides. DOSBox-X can
  keep the emulated PC's memory in a file, and the Loader follows the game through that file. So on Linux it
  needs no root and no setting: only DOSBox-X and the folders of [both games](README.md#requirements).
- **Music without a synthesizer set up outside.** DOSBox-X has a synthesizer of its own
  (FluidSynth). Give it a soundfont, a `.sf2` file of instrument sounds that you have, with **Choose
  a soundfont file...** in the **DOSBox** section (**No soundfont** forgets it), and it
  plays the game's music through it. The Loader comes with no soundfont. A **Music device** chosen
  there goes before the soundfont. With neither, DOSBox-X uses its own default, which on Linux
  usually means no music.

## What stays and what differs

The same on both: the saves (a game saved on one engine loads on the other), every feature of the
mod, the Loader's window, the dice log, the game window's four sizes and full screen, the four
pictures, and the three game speeds, each set to walk as it does on GOG's DOSBox.

| | GOG's DOSBox 0.74 | DOSBox-X |
|---|---|---|
| Comes with | the game | the mod, on Windows; elsewhere your own copy, 2025.01.01 or later |
| Upper memory (DSCLOG's room) | 152 KB (CA00h-EFFFh; 128 KB before the Loader's `UMBPLUS.COM` widens it) | 192 KB (CC00h-FBFFh) |
| Full screen while playing | Alt+Enter | F12 and F together (F11 and F on Windows) |
| **Plain** at Triple and Quadruple, and **Sharp** | Plain is DOSBox's own drawing; Sharp needs OpenGL | both drawn with OpenGL, and they look alike: every pixel a block |
| **Scanlines** and **TV** at Quadruple | the twice-size picture doubled and smoothed | the twice-size picture doubled, not smoothed |
| Music | Windows' MIDI devices | the same, or its own synthesizer with your soundfont file |
| Screenshots, DOSBox's own keys | DOSBox 0.74's (Ctrl+F5) | DOSBox-X's (its menu is hidden; F12, F11 on Windows, is its key for its own commands) |

## What has been tried

- **Windows:** both games played under DOSBox-X (Shattered Lands under the one that comes with the mod).
- **Linux:** played with DOSBox-X 2026.10.01: a fight, quick saves and autosaves, a rest, the walk
  from the slave pens into the arena and twenty minutes without a stop.
- **macOS:** not run at all; the Loader's side is written from DOSBox-X's source.
- A DOSBox-X in a sandbox (a Flatpak, a Snap, the Steam Deck's) may not reach the Loader's memory
  file; untried.

If DOSBox-X doesn't work for you, choose **DOSBox 0.74, which comes with the game** in the Options tab's
**What runs the game** section, and [tell us what happened](README.md#reporting-a-problem).

## The picture

The Options tab's **DOSBox** section has the **Picture** and the **Music** device, both from the next start,
in either engine; where DOSBox-X draws or plays them differently, the table above says how.

**Picture** is how DOSBox draws the game's 320x200 picture larger, in a [game
window](README.md#every-time-you-play) of twice the game's size or more, and in full screen. A **Single**
window is always plain. The window's size and the pointer's speed are the same with every picture.

| Picture | What you see |
|---|---|
| **Plain** (the default) | Every pixel of the game as a block of one colour. |
| **Scanlines** | A black line under each row of the picture, as an old monitor showed it. The picture is darker for it: at Double half of it is black, at Triple and in full screen a third. |
| **TV** | Each row fades downwards instead of ending in a black line: softer than scanlines, and darker than plain. |
| **Sharp** | Hard-edged pixels at any size: DOSBox stretches the picture to its window (and to the whole screen in full screen) without smoothing it. Drawn with OpenGL; if your graphics driver doesn't take to that, DOSBox falls back to its plain drawing by itself. |

![The party in its class outfits in the slave pens in a Triple window, the same spot three times: Plain on the left, every pixel a block; Scanlines in the middle, a black line under each row; TV on the right, each row fading downwards, the whole darker](docs/picture-modes.png)

*Plain, Scanlines and TV in a Triple window (a part of it, at its own size). Sharp looks like Plain
at this size.*

DOSBox has Scanlines and TV at twice and three times the game's size only. So a Quadruple window
shows the twice-size one doubled and smoothed, and full screen stretches the three-times one to your
screen (on a screen whose height isn't a multiple of the game's rows the lines can't all be the same
thickness). Sharp is plainest to see at Quadruple and in full screen, where DOSBox smooths the plain
picture as it stretches it.

## The music device

**Music device** is where DOSBox sends the game's music. The game writes its music as General MIDI
notes. GOG's DOSBox has no synthesizer of its own: it hands the notes to Windows, which plays them on
its default MIDI device (the "Microsoft GS Wavetable Synth", unless you have set another).

- If you have installed another MIDI device (a software synthesizer that plays a soundfont, a driver
  that imitates a Roland MT-32, a real sound module on a MIDI port), the list names it and you can
  pick it. The Loader comes with none and doesn't change Windows' settings: it only tells DOSBox
  which of Windows' devices to use.
- If the device you chose isn't there the next time (unplugged, or its program not running), the
  list shows it as missing, and the game would play without music until you choose again: DOSBox doesn't fall
  back by itself.
- The game still sends its General MIDI score whatever the device. On an MT-32 that is the wrong
  set of instruments; the game's own MT-32 score is chosen in its sound setup, which the Loader
  leaves alone. Sound effects and speech don't go to this device.
- Where the Loader can't read Windows' list (it runs on Linux, say, with the game's DOSBox under
  Wine), there is a field for the device's number in place of the list, 0 the first. A Linux DOSBox
  takes an ALSA port there, such as `128:0`. Empty is the default.
- The device is for Shattered Lands only: [Wake of the Ravager](RAVAGER.md)'s music is its CD's
  audio tracks, which DOSBox plays itself. The Loader starts the sequel with the picture and speed
  chosen here, but leaves its music as it is.

On Dark Sun Recompiled, MT-32 ROMs and GUS patches take the place of the device: [its
switches](RECOMPILED.md#its-switches-on-the-options-tab).
