# 2026-12-29: richer map colors on Dark Sun Recompiled, both games

**Asked**: lava, water, fires, cliffs, sand and stone in more colors on the wide map, seen in the running game (`DS_WIDE_RICH`,
Recompiled's `runtime/wide_rich.c`).

**Played** (headless, 1920x1080, zoom 3, each place with and without it): Shattered Lands' slave pens (29h, day and midnight),
volcano (1Bh, square 34 28), pools (23h, 39 18) and a dwelling (0Eh, 44 20); Wake's Tyr (32h), pond (01h, 94 60) and Volcano Core (3Fh,
96 83). Lava, water and walking filmed at a window.

**Seen**: all as in the approved samples. A sheet took 1.0 to 1.5 s on the thread with a game or two running, up to 3.4 s with four, and then came
after the map: it now fades in. A picture takes about 1.5 ms more (3.1 to 4.7 ms). Not played: a fight, a save loaded in the same area, the zooms 2 and 5.

**Found and mended**: by the clock 08:21 is still morning, whose light counts as the night's (the hour's color 1, .96, .94), so fires lit nothing.
Their light now goes with how dark the hour is.

**Learned**:

- The sequel's save put in by hand needs `ravager.widen_files(FOLDER)` first. Without it the party can't walk (NO PATH), hit points read 1/-32744,
  and nothing says why.
- A mod copy's `dos/` folder must be the one the program was built from: copy it again after a rebuild, then `startat.py --prepare` for each game.
- `clockset.py`: 60 to the minute, 0 is 08:00, so midnight is 57600.
- The dark pictures of two runs at midnight can differ in which flames are lit yet, with or without a change: compare several seconds.
