# Night lighting and frame rates in Dark Sun

31 December 2026 · Obsidian Edition `1f2ed0434` · Dark Sun Recompiled `9709d79`

**Try turning off Lifelike light first if lanterns slow the game down.** That setting gave the most consistent improvement across both routes while keeping moving shadows. With one lantern, the two night walks together went from 17.6 to 24.0 FPS in Shattered Lands and from 19.1 to 27.5 FPS in Wake of the Ravager. The tradeoff is visible. Uneven ground loses some shading and light can pass through walls. I left the player's settings unchanged.

These measurements cover **61 minutes 3 seconds of scripted walking** on a cloud CPU using software rendering. Loading, setup, warmups and two separate sunset checks are excluded. A player's GPU, drivers and display can give quite different frame rates.

## What slowed down

- **Night without a carried light.** From noon to 21:00, window FPS fell 11% in Teaquetzl and 17% in Tyr. Street and building lights remained in the scene. Both parties also walked more slowly.
- **Carried lights.** Compared with noon, one lantern at 21:00 reduced walking speed by 35% in Teaquetzl and 17% in Tyr. Four reduced it by 36% and 31%. Lighting four lanterns took a median 14.1 ms per redraw in Teaquetzl and 17.5 ms in Tyr. With Lifelike light off, those figures fell to 3.0 and 3.3 ms.
- **Moving shadows.** Turning these off helped the single-lantern walks in Teaquetzl and gave lower FPS in Tyr. It made little difference to the cost of lighting four lanterns. The individual switches each had one pass per scene, so a slower result with shadows off does not establish that shadows speed up the game.
- **Stutter.** With everything on, the slowest 1% of window updates took at least 230 ms in Teaquetzl and 259 ms in Tyr. The worst gaps were 696 ms in Teaquetzl in the morning and 892 ms in Tyr at 21:00 with one lantern. Across all settings the worst gap was 1,003 ms in Tyr at 09:00 with Lifelike light off. That walk had no area shadow recalculations. Daylight and settings with much less lighting work still showed long pauses.

## All effects on

**Window FPS** counts presentations, including repeated views of a game picture. **Game FPS** counts new pictures finished by the game, as on the F12 display. **Squares/s** measures actual movement including turns. **P99 gap** is the time between window presentations that 99% of the intervals stayed at or below. **Redraw** and **Lighting** are medians for a wide map redraw and the lighting work within it. Do not add these columns.

The two FPS numbers can move in different directions. In Tyr at 21:00, four lanterns gave a slightly higher window FPS than map lights alone. The game produced fewer fresh pictures and the party walked more slowly.

### Shattered Lands in Teaquetzl

| Scene | Window FPS | Game FPS | Squares/s | P99 gap (ms) | Redraw (ms) | Lighting (ms) |
|---|---:|---:|---:|---:|---:|---:|
| 09:00 | 22.3 | 14.1 | 2.31 | 249 | 25.3 | 0.25 |
| 12:00 | 26.3 | 16.2 | 2.65 | 167 | 23.0 | 1.12 |
| 21:00, map lights only | 23.3 | 13.5 | 2.23 | 189 | 28.1 | 4.48 |
| 21:00, one lantern | 18.3 | 10.4 | 1.71 | 237 | 38.0 | 7.61 |
| 21:00, four lanterns | 20.2 | 10.2 | 1.68 | 226 | 42.3 | 14.11 |
| 00:30, one lantern | 16.8 | 9.9 | 1.64 | 287 | 35.6 | 7.55 |

### Wake of the Ravager in Tyr

| Scene | Window FPS | Game FPS | Squares/s | P99 gap (ms) | Redraw (ms) | Lighting (ms) |
|---|---:|---:|---:|---:|---:|---:|
| 09:00 | 18.9 | 10.9 | 2.02 | 307 | 31.5 | 3.48 |
| 12:00 | 19.3 | 11.5 | 2.15 | 227 | 34.1 | 4.06 |
| 21:00, map lights only | 16.1 | 10.2 | 1.91 | 261 | 39.8 | 6.37 |
| 21:00, one lantern | 18.2 | 9.6 | 1.79 | 258 | 35.4 | 8.84 |
| 21:00, four lanterns | 17.2 | 8.0 | 1.50 | 237 | 49.9 | 17.46 |
| 00:30, one lantern | 20.0 | 10.2 | 1.89 | 245 | 33.7 | 8.38 |

## Which setting helps with a lantern?

Each row combines the 21:00 and 00:30 walks with one lantern. Each switch was tested separately. Turning off Full color light also disables moving shadows, lifelike lighting and richer map colors.

| Route and setting | Window FPS | Game FPS | Squares/s | P99 gap (ms) | Redraw (ms) | Lighting (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Teaquetzl, all on | 17.6 | 10.2 | 1.68 | 257 | 37.0 | 7.58 |
| Teaquetzl, Moving shadows off | 24.2 | 13.1 | 2.16 | 189 | 27.6 | 5.99 |
| Teaquetzl, Lifelike light off | 24.0 | 13.9 | 2.29 | 176 | 24.8 | 1.66 |
| Teaquetzl, Full color light off | 22.1 | 14.2 | 2.32 | 219 | 21.1 | 0.29 |
| Tyr, all on | 19.1 | 9.9 | 1.84 | 245 | 34.3 | 8.59 |
| Tyr, Moving shadows off | 14.7 | 8.9 | 1.69 | 354 | 39.5 | 9.25 |
| Tyr, Lifelike light off | 27.5 | 12.0 | 2.21 | 175 | 25.4 | 1.76 |
| Tyr, Full color light off | 23.3 | 11.6 | 2.15 | 210 | 21.1 | 0.31 |

## Did the shadow change cause a hitch?

I walked through 18:00 for another 65 seconds in each game with all effects on and a lantern. Both maps switched from the 17:45 shadow position to 18:00. Casting the new area shadows took 0.65 ms in Teaquetzl and 0.38 ms in Tyr. The window gaps spanning the end of those redraws were 64 and 109 ms. The longest gaps on those walks, 942 and 474 ms respectively, occurred at other times.

Across the 60 fixed-hour walks I recorded eight redraws with area shadow recalculation, all in Tyr. Seven took 6–28 ms. One took 99.5 ms at 21:00 with Lifelike light off. Recalculating the area can cost a frame, but most long gaps occurred without it. These timings do not isolate the cost of drawing already calculated shadows or of shading near moving figures.

**Next performance check.** Profile the work on overlapping lights in `light_world` and the time the window spends waiting for the map. Repeat the same street on a hardware renderer before changing default settings. This test can identify slow scenes, but cannot separate every game delay from host scheduling or display overhead.

## How the tests ran

- **Machine.** Linux cloud instance, AMD EPYC 9V74, four CPU cores' worth of quota, Xvfb, SDL software renderer with framebuffer acceleration off, dummy audio. Release build, 1920 × 1080 wide map at 3×, FPS display on. I added timing counters to a separate build. The sampling, watchdog and cloud host can all contribute to variability.
- **Routes.** Shattered Lands started from `selling-junk-celgor` and moved to Teaquetzl, area 0x0B, square (22,33). I walked north and south past the torchlit porch at x 360, turning at y 552 and 744. Wake started from `ravager-after-ambush` on the street in Tyr, area 0x32, at x 1240, turning at y 1240 and 1448. No new water source, jug or waterskin was identified on either route. These are exploration results. Combat, menus and loads were outside the comparison.
- **Controls.** Held arrow keys with position checks every 0.1 s. A square is 16 map units. I set the in-game clock and the carried-light bytes in memory, checked the rendered scenes and kept both autosave and quick save off. The lantern probe affects the picture only. It does not equip items or test combat rules. I restored the clock and light bytes after each series. No player save was changed.
- **Order.** Each game ran six 61-second walks per setting. The first and last runs used all effects, with scene order reversed on the last run. The middle three disabled just one option at launch, in order of Moving shadows, Lifelike light and Full color light. For the all-on rows I pooled the two passes, excluding gaps between them. On the repeated 21:00 one-lantern walk, window FPS ranged from 17.7 to 19.0 in Teaquetzl and from 17.7 to 18.8 in Tyr. Tyr's morning was less stable, ranging from 13.4 to 24.4 FPS. Small differences deserve caution.
- **Checks.** Both helpers matched fresh NASM assemblies. Shattered Lands had all 127 handlers and the known live label buffer and expanded item table warnings. In Wake I checked the two flagged ranges against symbols. They included changing night and light data and shape rows. An initial startup without working Loader access was discarded. The accepted passes stayed in the wide map, kept their assigned light bytes and recorded live movement. No game crash or watchdog stall occurred during them.
- **Timing.** The window and game counters were sampled after presentation. Frame gaps use successive presentations within a pass. Rates use counter differences over the elapsed time between the first and last sample. The 60 walks covered 7,673 map squares and recorded 78,269 frame intervals and 45,627 map redraws. The [per-pass measurements](files/2026-12-31-night-light-playtest.csv) give frame times, long-frame counts, speed and redraw costs. S identifies Shattered Lands and R identifies Wake. S1a is the first accepted Shattered Lands run. The scene names moon, lamp and party mean 21:00 with zero, one and four carried lanterns. Midnight means 00:30 with one lantern.
