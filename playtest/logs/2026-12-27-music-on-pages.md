# The music under the Loader's pages, and after RESTART (2026-12-27)

The user's report on 3.0.0 with Recompiled 0.3.0: the music stops on the calendar, Journal, Keys and map pages, and after RESTART
the area's song loops on through character creation. Played on Dark Sun Recompiled and DOSBox, both games, from `pens-after-arena` and
`ravager-roost`. Each page was up 7.6 s (6.4 s in DOSBox), the sound recorded with `PT_AUDIO`.

| Game | Program | Before the fix | With it |
|---|---|---|---|
| Shattered Lands | Recompiled | silent within a second under all four (-50 to -54 dB, from -25 to -30), on again as each closed | -22 to -28 dB, as before and after the page |
| Shattered Lands | DOSBox | all of DOSBox stood still | -22 to -29 dB |
| Wake of the Ravager | Recompiled | played on | the same |
| Wake of the Ravager | DOSBox | all of DOSBox stood still | -18 to -21 dB |

- **The game stands still**: on Recompiled its clock and the BIOS's keep their count. In DOSBox the BIOS's goes on, and the game's own is put
  back as the page closes (1,310 seconds under the map, 1,294 after).
- **Open for long**: 150 s on Recompiled (the song came round again), 20 s in DOSBox in a fight, on a party member's turn: held, and the fight went on after.
- **RESTART** (game menu, Saves, RESTART) in the arena: DS:3D75h (the song playing) stayed 1 and DS:1671h said 17. With `music_playing` it
  goes to 17 on both programs, and stays through CREATE CHARACTERS. Wake starts CD track 2 there without a fix.
- **Not a fault of ours**: Wake plays an area's CD track once, then nothing until the next area, fight or menu. Without a page too, on both
  programs (track 20 on Recompiled ended after 114 s; 25 s of silence followed). `DJ.DAT`'s rows of kind 1 are taken only as the party arrives.
  Seen on 3.0.0's code; the next patch's `quiet_tunes` ([log](2026-12-27-wards-wake-faults.md)) plays others after it. Under a page the next one waits until the page closes.

## Learned

- GOG's `SOUND.CFG` for Shattered Lands picks the MT-32: a DOSBox recording of it is silent. Choose the Sound Blaster's FM music in the test
  copy for one that can be measured.
- `pagedice.py` opens `journal` and `keys` too. A page is closed with Escape sent to the page's own window, never to the game's (there
  it opens the game menu): in DOSBox `xdotool search --onlyvisible --name Journal`, focus it, then the key.
- Copy a game folder without its `obsidian-edition.lock`, or the dice log won't start on the copy.
