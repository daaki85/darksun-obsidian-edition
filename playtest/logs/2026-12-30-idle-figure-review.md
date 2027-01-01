# Idle figures in Dark Sun · In-game review

**Start with the mastyrial.** Its stinger and both claws move together so reliably that the player can predict the next pose. Letting the stinger move alone makes a later claw flex look deliberate. For the people, keep the existing drawings and give each gesture a clear end.

I compared the current Obsidian Edition on Dark Sun Recompiled with temporary changes to the idle drawings and timing. Both sides of each comparison ran in the game. The two human scenes use the people already on the map. I placed the creatures for the other two scenes. No gameplay or animation changes ship with this review.

## What to watch

| Video | Figure | What draws the eye now | What to try |
| --- | --- | --- | --- |
| 00:00 | Pale mastyrial, desert | Both claws work on every tilt of the tail. | Lead with the stinger. Follow with a short flex or leave the claws still. |
| 00:13 | Lower guard, Draj market | He keeps shifting beside a nearly motionless fence. | Give him a brief glance and time back on watch before a bigger shift. |
| 00:30 | Half-giant, slave pens | Two looks can run straight into a full breath. | Let the chest settle and vary the depth of the next breath. |
| 00:43 | Orange giant snake, Tyr | Every taste comes as a pair of quick flicks. | Mix singles and pairs. Make the tongue easier to see against the coil. |

## What changed in the playtest

Each row compares one current take with one mockup over equal periods. A change means the figure switched drawings. A script step that kept the same drawing did not count. Neutral time is the share of the sample spent in the original standing pose.

| Subject | Sample | Drawing changes, current → mockup | Neutral time, current → mockup |
| --- | ---: | ---: | ---: |
| Pale mastyrial | 11.0 s | 30 → 17 | 38% → 61% |
| Black mastyrial | 11.0 s | 28 → 16 | 36% → 61% |
| Lower guard | 16.8 s | 19 → 16 | 33% → 57% |
| Half-giant | 17.8 s | 20 → 16 | 36% → 62% |
| One nearby captive | 16.8 s | 12 → 18 | 63% → 58% |

The game varies the starting step and choice of gesture. These are examples from short takes. The captive actually grew busier. I would tune guards and large figures separately and keep the existing variation between individuals.

### 1 · A tail can move without a threat

The front-facing mastyrial alternates the standing drawing with two combined tail-and-claw poses. The waits vary but the order stays familiar. In the mockup, the first two tilts leave the claws alone. A later tilt leads into a flex, then the claws relax before the tail returns.

Try **0.33 s of lead, 0.20 s of flex, then about 0.4 s of release**. Vary the quiet interval. The eye can follow the gold tip while the legs and body stay anchored. A second flex works as an occasional accent.

The test added two tail-only drawings to each of the three source views in `idle.scorpion`, reusing the resting claws. The resulting Shattered Lands pictures were 47,267 bytes for 2159 and 45,124 for 2101. Both fit its 60,000-byte limit. Both exceed Wake’s 37,600-byte limit. For Wake, try the timing changes with the existing pictures first.

### 2 · A guard can finish a glance

The two guards beside the enclosure already move at different times. Keep that. Watch the lower guard’s shoulders against the fence. He enters the large weight shift three times in the current sample and once in the mockup. The longer still interval makes the smaller head turn easier to read.

In `idlepeople.rounds`, one sequence holds a look, spends only 26 ticks facing forward, looks the other way and goes into a breath. The mockup lets a single glance return to neutral for 80 ticks (about 0.83 s) before the next breath. Keep the feet planted and check that the weapon and its gripping hand travel together. Give a full weight shift a quiet interval before it can recur.

### 3 · Give the half-giant weight without a metronome

The existing half-rise and full-rise poses work well. His feet hold their position while the chest and weapon lift. A slower rise and complete return to rest make him feel heavier beside the party.

**Revise the mockup before adopting it.** The longer recording contains four full breaths in a row. After a deep breath, allow a shallow rise, a single look or a quiet interval before another deep breath. This preserves the sense of weight without replacing one obvious pattern with another.

### 4 · A tongue flick needs enough contrast

The coil already stays still, a useful anchor for the tiny head movement. In `idlebeasts.TASTES`, the 15 wait steps exceed the 13-step threshold in `idlerounds.laid`. The starting point can change while the order repeats. The mockup uses two seven-step choices with the same drawings. The visible sequence in Tyr was **one flick, two, one**.

The first single flick survived for only two frames of the 24 fps capture. The tongue is four dark-red pixels against the orange coil. In a second pass, try holding it visibly for 0.18–0.22 s and lightening only the fork tips. Check the palette in daylight and shade. The captured mockup changes the rhythm only.

## How to film a standing figure in the wide view

1. With a 330×273 window at (0,0), focus it and wait until the menu shows. At absolute screen positions (164,158) for LOAD SAVED GAME, (111,102) for the first row and (242,102) for Load, move the pointer first and hold each click for 0.25 s.
2. Wait for the hourglass to clear and the party to settle. At 4× zoom resize to 1930×1113 and keep the walk pointer.
3. Capture the inside with `ffmpeg -f x11grab -video_size 1920x1080 -draw_mouse 0 -framerate 24 -i "${DISPLAY}+5,28" -t 20 -an -c:v libx264rgb -crf 0 idle.mkv`.
4. Count changes of drawing separately from script steps that hold a pose. Time a brief gesture in the recording itself, since a separate log and the first captured frame can start a second apart.

## What to verify before adopting the changes

1. Watch three fresh starts of each scene for at least 30 seconds at normal play scale. Count consecutive large gestures. Check that neighboring figures with the same art keep independent timing.
2. Review front, rear and both side views. Follow feet, claw roots, weapon grips and the base of the coil. Check each transition to walking, talking and combat for a jump or delayed response.
3. Verify picture sizes in both games and try the snake at lower zoom. A flick should remain legible without making the coil bob or looking like an attack.

## Playtest record

- Tested Obsidian Edition `13a9e9807` with Dark Sun Recompiled `d9644a9`, 4× zoom, 1920 × 1080, 24 fps, no audio. Used disposable save copies with quick saves and autosaves off. The visual review covers the shown facings and free exploration.
- In Shattered Lands, loaded `pens-after-arena` in area 41. The half-giant at (106,20) uses picture 7568, slot 253. Jumped to area 46 at (83,90). The guards at (88,83) and (88,87) use picture 7510, slots 41 and 230. The captive at (92,87) is slot 315.
- In area 7 at (42,52), used `2026-12-26-own-idle-put.py` to place objects 162 at (38,51) and 295 at (46,51). The pale one was slot 236. The black one changed slots between takes. Counted the interval before dialogue paused the scene.
- In Wake of the Ravager, loaded `ravager-roost`, jumped to area 50 at (100,78) and placed objects 5 at (97,79) and 550 at (105,79). Judged the unobstructed orange snake, picture 1757. The recording stopped early during the mockup. Ten continuous seconds survived for comparison. I checked the flicks directly in those frames and excluded Tyr from the table.
- Sampled the standing figures about every 24 ms. The windows in seconds from the start of each log were 0.5–11.5 in the desert, 1.0–17.8 in the market and 2.0–19.8 in the pens. The screen recorder and the logs start separately. The video uses excerpts, with each take running at real speed.
- Water check in the visible parts of these maps only. A clay pot stood by two barrels west of the party in the market. A round vessel stood against the upper wall of a room in the Roost. Neither was tested for water. No water source or waterskin stood out by the party in the pens or desert.
