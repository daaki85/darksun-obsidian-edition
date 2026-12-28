# A new icon for the spell Mislead (2026-12-28)

Daaki wants you to draw a new spell icon for **Mislead**, for Obsidian Edition 3.0.2. The spell is built, tested and stays as it is. **This one icon only.** Change no rules, text or other code.

This note and its pictures are on the `pr-assets` branch of `daaki85/darksun-obsidian-edition`:

`git fetch origin pr-assets && git show FETCH_HEAD:mislead-icon-brief/2026-12-28-mislead-icon.md`

- `mislead-icon-brief/measure.png`: the icon as it is now, and the game's own spell icons beside it, at 4 times size and at true size.
- `mislead-icon-brief/spell-in-play.png`: the spell just cast. The caster is faded, the double stands beside them.

## The spell

Mislead is a level 6 illusion in Wake of the Ravager, for the Shinobi and for thieves past level 20. The caster turns invisible, even while attacking, and leaves a double in plain sight. Enemies strike at the double, which can't be hurt and can't attack.

So the idea to show is: **the one you see isn't the real one.**

## What is wrong with the icon now

It draws two little people, one filled in and one an outline. The game's own icons are nothing like that. Each is one bold, simple sign carved into a colored tile, almost a rune. Ours is too busy, and at true size it turns to noise.

## What to draw

- One simple sign, with thick strokes and plenty of empty tile around it. Look at the game's icons in `measure.png`: a corner frame, an arch, a circle, a star.
- It should suggest a thing and its false copy: for example the same sign twice, one deep and one faint, or one sign split down the middle and shifted. These are only starting points.
- Keep the tile **teal** with the silver edge at the top and left. That is the color of Improved Invisibility, and Mislead belongs with it.
- It must not be mistaken for Improved Invisibility (the four corners) at true size.
- No people, faces, eyes, letters or numbers.

Draw **three different ideas**, and say which one you would pick. Daaki chooses.

## How the icon is made

- Repository `daaki85/darksun-obsidian-edition`. Make the branch `codex/mislead-icon` from `claude/mislead-spell`. That branch holds the spell.
- The icon is text in `obsidian-edition/dsloader/ravhigh.py`: the entry `MISLEAD` in the table `ART`. It is 16 by 16, one letter a pixel, and each letter is a color in the entry's key. `.` is the tile's own mottled background.
- The four colors before the key are the tile's light, middle and dark shades and its right and bottom edge. `e` is the silver edge at the top and left.
- A sign is carved in: a dark line, with its lit edge to the right or below.
- The last column and the last row are always drawn in the edge color, whatever you put there. The first column and row take only `e` or the light shade. So the sign has 14 by 14 pixels.
- `drawn()` turns each color into the nearest one the game's spell icons use. Stay with colors already in the `ART` table, so that they come out as you meant.
- Put your pick in the `MISLEAD` entry. Keep the other two as text in your report, ready to paste.

## Before you report

- [ ] `python3 -m pytest obsidian-edition/tests/test_ravhigh.py obsidian-edition/tests/test_mislead.py` passes. Say which tests were skipped for want of the game's files.
- [ ] One picture with all three ideas and the icon as it is now, each at 16 times size and at true size (32 by 32 on a 640 by 480 screen), on a dark grey stone background. Put it on `pr-assets` under `mislead-icon/`, following "Pull request images" in `AGENTS.md`.
- [ ] No game file, and no picture taken out of one, goes into the repository.
- [ ] Push `codex/mislead-icon` and **open no pull request and merge nothing**.

Report the branch's commit, the link to the picture, the three ideas in a line each, and your pick. Claude puts the one Daaki chooses into the game, and shows it to Daaki on the real screen.
