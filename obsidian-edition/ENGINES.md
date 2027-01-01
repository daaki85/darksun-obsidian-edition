# Obsidian Edition: DOSBox, its picture and its music

The games were made for old PCs, and DOSBox acts as such a PC on your computer. This page tells how to change the picture and the music there, and
which version of DOSBox to use.

To play in widescreen without DOSBox, see [Dark Sun Recompiled](RECOMPILED.md). If you haven't installed the mod yet, [start here](README.md).

## Contents

- [Which engine starts](#which-engine-starts)
- [The picture](#the-picture)
- [The music device](#the-music-device)
- [The two DOSBoxes](#the-two-dosboxes)
  - [Why DOSBox-X](#why-dosbox-x)
  - [What stays and what differs](#what-stays-and-what-differs)
- [What has been tried](#what-has-been-tried)

## Which engine starts

The engine is the program that runs your game. There are three: Dark Sun Recompiled, DOSBox-X, and the DOSBox 0.74 that comes with GOG's games.

- **If you haven't chosen one**, **Play** starts the first of these that the Loader finds, in this order.
- **To choose one**, open the Options tab and its first section, **What runs the game**. The choice takes effect the next time you start the game.
- **OBSIDIAN EDITION** in Dark Sun Recompiled's window always starts Dark Sun Recompiled, whatever you chose in the Loader.
- **Restore defaults** makes the Loader forget your choice.

To see which engine is next, look at the **What runs the game** section. The dice log names it as the game starts.

Before you change engines, read [where your saves are](README.md#where-your-saves-are): Shattered Lands may read them from another folder.

**If the Loader doesn't find Dark Sun Recompiled**, [show it where the program is](RECOMPILED.md#if-the-program-is-somewhere-else). The Loader
looks in its folder, beside it, and where the program was last time. A copy that can't run Wake isn't used for Wake.

## The picture

The game draws a picture of 320 by 200 dots. **Picture**, in the Options tab's **DOSBox** section, decides how DOSBox makes it larger. Your
choice takes effect the next time you start the game. It works in full screen and in every [window size](README.md#every-time-you-play) but **Single**, which is always plain.

| Picture | What you see |
|---|---|
| **Plain** (the default) | Each dot of the game is a block of one colour. |
| **Scanlines** | There is a black line under each row, as on an old monitor. The picture is darker: half of it is black at Double, and a third at Triple and in full screen. |
| **TV** | Each row fades downwards. That is softer than scanlines, but still darker than plain. |
| **Sharp** | The dots have hard edges at any size. This needs OpenGL. If your graphics driver doesn't have it, you see Plain. |

![The party in its class outfits in the slave pens in a Triple window, the same spot three times: Plain on the left, every pixel a block; Scanlines in the middle, a black line under each row; TV on the right, each row fading downwards, the whole darker](docs/picture-modes.png)

*Plain, Scanlines and TV in a Triple window. Sharp looks like Plain at this size. You see the difference at Quadruple and in full screen,
where DOSBox may blur the plain picture.*

DOSBox makes Scanlines and TV only at two and three times the game's size, and stretches those for a Quadruple window or full screen. On some
screens the lines then aren't all equally thick.

## The music device

Shattered Lands sends its music out as notes, and a **Music device** turns them into sound. You choose which one in the **DOSBox** section,
and it takes effect the next time you start the game. GOG's DOSBox can't turn notes into sound by itself, so it uses Windows' default, the "Microsoft GS Wavetable Synth" unless you have changed it.

- **Another device**, such as a software synthesizer or a real one on a MIDI port, is in the list once you have installed it. The Loader comes
  with none, and doesn't change Windows' settings.
- **If your device is missing** at a later start, the list marks it. The game then has no music until you connect it or choose another.
- **A Roland MT-32** plays the wrong instruments, because the game sends General MIDI notes. The music written for the MT-32 is chosen in the game's
  sound setup, which the Loader leaves alone.
- **On Linux** you may see a field for the device's number in place of the list. The first is 0. For a Linux DOSBox, write an ALSA port, such
  as `128:0`. Leave it empty for the default.

Sound effects and speech don't use this device. [Wake of the Ravager](RAVAGER.md) doesn't either, because its music comes from its CD.
On Dark Sun Recompiled, [MT-32 ROMs and GUS patches](RECOMPILED.md#its-options) take its place.

## The two DOSBoxes

GOG sells the games with DOSBox 0.74. The mod can also use a newer one, [DOSBox-X](https://github.com/joncampbell123/dosbox-x/releases).
Wake of the Ravager runs in the same one when you start it from the Loader, with its CD and its music.

- **On Windows** DOSBox-X comes with the mod, in the `dosbox-x` folder. It is the original 64-bit program, unchanged. Its licence, the GNU GPL
  version 2, is there too, and `SOURCE.txt` tells where to get its source.
- **On Linux and macOS** you install DOSBox-X yourself. Then press **Choose the DOSBox-X program...** and show the Loader where it is. You need version
  2025.01.01 or later. One with "osfree" in its name can't run the games. If the Loader can't use the program, it tells you why.
- **To use another DOSBox-X on Windows**, download `dosbox-x-vsbuild-win64-VERSION-portable.zip` and choose the
  `bin\x64\Release SDL2\dosbox-x.exe` in it. From then on the Loader uses that one.

### Why DOSBox-X

- **On Linux the Loader can follow your party.** With DOSBox 0.74, Linux allows that only after a change to a system setting.
- **It can play the music by itself.** Give it a soundfont, a `.sf2` file with the sounds of instruments, with **Choose a soundfont file...**
  in the **DOSBox** section. The Loader comes with none. If you choose a **Music device** too, DOSBox-X uses
  that and not the soundfont. If you choose neither, there is usually no music on Linux. **No soundfont** forgets the file.

### What stays and what differs

Your saves work on both, and so does everything in the mod. These things differ:

| | GOG's DOSBox 0.74 | DOSBox-X |
|---|---|---|
| Where it comes from | the game | the mod on Windows, or the copy you installed |
| Full screen while you play | Alt+Enter | F12 and F together (F11 and F on Windows) |
| **Plain** in a large window | drawn by DOSBox itself | drawn with OpenGL, and looks like **Sharp** |
| **Scanlines** and **TV** at Quadruple | a little soft | sharp |
| Music | Windows' MIDI devices | the same, or your soundfont |

## What has been tried

- **Windows:** both games have been played in DOSBox-X.
- **Linux:** Shattered Lands has been played in DOSBox-X 2026.10.01, with a fight, saves, a rest and the walk from the slave pens into the arena.
- **macOS:** nobody has tried the mod there yet.
- **A DOSBox-X from Flatpak or Snap**, or the Steam Deck's, hasn't been tried either. It may not be able to share the game's memory with the
  Loader.

If DOSBox-X doesn't work for you, choose **DOSBox 0.74, which comes with the game** and [tell us what happened](README.md#reporting-a-problem).
