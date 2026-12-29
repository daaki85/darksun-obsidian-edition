Please paint the half-giant with two clubs from Dark Sun: Shattered Lands at three times its detail, every standing, walking and fighting frame. This is a trial of the look. Nothing goes into the game yet.

Claude is painting the same figure, and Daaki will compare the two. Please work from the game's own pictures here, and make your own choices about how to paint.

The files are on the mod's `pr-assets` branch. In a clone of daaki85/darksun-obsidian-edition:

    git fetch origin pr-assets
    git worktree add --detach ../finer-half-giant FETCH_HEAD
    cd ../finer-half-giant/finer-half-giant

- `today-standing-and-walking.png` and `today-fighting.png`: all 24 frames as the game has them, enlarged 12 times without smoothing. Each name is above its frame.
- `frames.json`: each frame's size in the game, the size of the picture to make, and the point in it that stands on the figure's place on the map.
- `pens-today.png`: a screen of the slave pens at 1920x1080, where guards of this kind stand. This is the size players see.
- `floor-today.png` and `floor-finer.png`: a piece of the pens' floor today, and repainted at three times the detail. Use the second to see your figure on the ground it would stand on.

**What finer means here.** On a 1920x1080 screen each dot of today's art is a block of 3 by 3 dots. The new picture has nine dots of its own in that place, in full color (no 256-color limit). The figure keeps its size, place and pose on the screen.

**What it should look like**
1. The same half-giant: heavy, broad and rough, with the same face, tusks, dark hair, fur vest, belt with hanging leather strips, red leggings, wrapped boots, wrist guards and two wooden clubs. Someone who knows the game should see the same figure with finer art.
2. The same average colors and light as today. No glow, magic light, new gear or shadow on the ground.
3. Real new detail, painted. Please don't send a smoothed or sharpened enlargement.
4. Readable at the size players see it, not only close up.

**What it must do when it moves**
1. Every frame is the same half-giant. Face, vest, belt, clubs and boots keep their shape, colors and markings from one frame to the next, so that nothing shimmers. Generating each frame by itself will most likely fail this.
2. Head, body, hands and feet stand where they stand in today's frame, to within about one of the game's dots (3 of yours).

**The order of the frames**
- Standing: walk-00 toward the player, walk-01 away, walk-02 to the right.
- Walking: 03, 04, 05, 06 toward the player; 07, 08, 09, 10 away; 11, 12, 13, 14 to the right. The game mirrors the right side for the left.
- Fighting, three frames for each side: 00, 01, 02 toward the player; 03, 04, 05 away; 06, 07, 08 to the right. The order inside each three is read from the game's data and has not been checked in a running fight.

**What to deliver**
1. 24 PNGs with a clear background, named as in the sheets (`walk-00.png` to `walk-14.png`, `fight-00.png` to `fight-08.png`). Each is exactly the `canvas` size in `frames.json`: the game's frame, 3 times as large, with 9 dots of clear margin on every side.
2. A sheet of all 24 on `floor-finer.png`'s color, with today's frames beside them.
3. A short film or GIF of the three walks, on the finer floor, at 6 frames a second.
4. A few lines on how you made it, and what you are not happy with.

Before you hand it in, play each walk over and over and mend anything that flickers, jumps or changes shape.

Please put everything in `finer-half-giant/codex/` on the `pr-assets` branch, on top of its newest commit and without a force push. Don't open a pull request, and don't change any other file or branch. Then give the commit's address.
