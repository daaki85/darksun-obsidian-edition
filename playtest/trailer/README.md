# The YouTube trailer's tools

How the 2026-11-29 trailer was made ([its log](../logs/2026-11-29-youtube-trailer.md)). Nothing here holds
game data: the footage and the music are recorded from the user's own copies at make time and stay in the
work folder (`/tmp/trailer`, the paths the scripts use). The finished video and its upload text are in the
project's files (`trailer/`), never in this public repository.

| File | What it does |
| --- | --- |
| `rec.sh OUT.mkv SECONDS` | Records the DOSBox window (0,0, 320x240, the kit's `window_scale` 1) losslessly with ffmpeg's x11grab at 30 fps, the X pointer left out, in the background. |
| `xmi2mid.py IN.xmi OUT.mid` | Shattered Lands' music: a `GSEQ` chunk of RESOURCE.GFF or CINE.GFF (an XMI, General MIDI) to a standard MIDI file at XMI's fixed 120 ticks a second (its tempo events dropped). Render with `fluidsynth -ni -g 0.7 -r 48000 -F OUT.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 OUT.mid` (apt: `fluidsynth fluid-soundfont-gm`). |
| `musicstats.py FILE...` | Each track's length, mean and loudest level, its first 10 s and an activity figure: for picking tracks without hearing them. |
| `card.py` | Captions and title cards as transparent 1920x1080 PNGs in the mod's own fonts (Marcellus SC, Alegreya Sans: `dsloader/fonts`, made into .ttf with fontTools), a dark band under (or, `band='top'`, over) the words. |
| `cards.py` | The title card and the end card. |
| `compose.py spec.json [N...]` | Each segment of `spec.json` to a 1920x1080 60 fps clip (the game 4x by whole pixels at 1280x960 over a blurred, darkened copy of itself; a split of the original and the mod at 948x711 each with their labels; the Loader's window scaled to the height), its captions faded in and out, then all joined into `video.mp4`. Numbers given: only those segments made again. |
| `pagerec.js URL OUTDIR SECONDS` | A manual page scrolling, as 30 PNGs a second at 1920x1080 (playwright, 1280x720 at 1.5x), for `ffmpeg -framerate 30 -i f%04d.png`: the bug-list shot (v2 on). |
| `bed.sh D OUT` | The music bed (v10): the pieces levelled and crossfaded (RES 13 after RES 12 under the longer montage, Track02 back from 178 s), D seconds long, then `alimiter`. |
| `spec.json` | The cut: each segment's clip, start, length, captions, fades. |
| `compose_wide.py [N...]` | The 2026-12-09 cut: footage already 1920x1080 (Recompiled's wide view, the window that size), each segment of `spec_wide.py` with its caption (bottom, top, or `topleft` beside the fight's status box), splits of two DOSBox 640x480 clips with labels, the Loader's window padded; then `video.mp4`. [Its log](../logs/2026-12-09-trailer-wide-view.md). |
| `spec_wide.py`, `cards_wide.py` | That cut's segments and its title and end cards. |
| `short.py` | The one-feature shorts' composer (2026-12-26): clips read frame by frame at 60 fps, captions that come up on a beat, the music cut to its hit. |
| `short_wide_view.py OUT.mp4` | The first short, the wide view: the unchanged game's screen drawn back into the wide picture on the music's hit. [Its log](../logs/2026-12-26-feature-shorts.md). |
| `short_wide_view_upright.py OUT.mp4` | The first short's upright cut (1080x1920), for the Shorts feed: the 1993 screen above, the wide view under it. |
| `short_day_night.py OUT.mp4 [upright] [--still T ...]` | The second short, day and night, in either shape; `--still` writes pictures at those seconds (a clip shows its first frame there). |
| `short_shapeshift.py OUT.mp4 [upright] [--still T ...]` | The third short, the druid's Shapeshift: four beasts, each a change and an attack, in either shape. |
| `short_idle_figures.py OUT.mp4 [upright] [--still T ...]` | The fourth short, people and creatures that move while they stand: the 1993 game's still hall, then the same hall and seven more shots, in either shape. |
| `short_class_looks.py OUT.mp4 [upright] [--still T ...]` | The fifth short, a portrait and an outfit for every class: the 1993 creation screen beside the new one, the outfits walking, every race, and Wake, two beats each. |
| `short_odds_and_log.py OUT.mp4 [upright] [--still T ...]` | The sixth short: the odds on a foe before the blow, and the roll in the combat log after it. |
| `short_city_of_draj.py OUT.mp4 [upright] [--still T ...]` | The seventh short, the City of Draj: its market, villa, pyramid and arena, by day and by night. |
| `short_grey_isles.py OUT.mp4 [upright] [--still T ...]` | The eighth short, the Grey Isles: the skimmer, seven places and a fight. |
| `short_world_map_travel.py OUT.mp4 [upright] [--still T ...]` | The ninth short, travel on the world map in both games; draws the pointer from `short_pointer.py`'s file. |
| `short_figures_redrawn.py OUT.mp4 [upright] [--still T ...]` | The tenth short, Wake's figures: the same squares of Tyr with the sequel's own figures and with the redrawn ones, side by side. |
| `short_pointer.py NAME SECONDS X,Y ...` | Films the world map opened, looked over and travelled on with a smooth pointer, whose way it keeps in NAME.json. |
| `lapse.py sl\|rav NAME FROM TO [STEP]` | The clock moved a quarter hour at a time with a picture of the window at each, for nightfall and sunrise. Memory only: don't save after. |
| `short_env.sh` | Sourced for filming: the 1920x1080 picture, clicks, `rec NAME SECONDS`, `loadsl SAVE`. |

The map editor tutorial's tools have a page of their own: [map_editor/README.md](map_editor/README.md).

The music bed and the final file (ffmpeg, in the log): the intro's music (CINE.GFF's GSEQ 26) from 16.6 s so its
first big hit lands on the title card, Ravager's `MUSIC/Track02.ogg` under its shots, RES 12 under the montage,
then `-af alimiter`, about -13 LUFS; muxed with AAC 320k and `+faststart`.

**Every caption names only what its shot shows** (the user's note on the first cut, 2026-11-29): a feature
caption goes on a moment where that feature is on screen (the chance-to-hit label floating, the crosses on
the floor, the Look box open, a kit being picked), and a claim with nothing to show (the bug count) goes over
the manual's own page for it. Check each caption against a frame of its shot before sending a cut.
