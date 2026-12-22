# 2026-12-22: Act 2's maps and the tunnel with shade and fuller ground

Areas 16, 24, 36 and 22 as changed on `claude/act-2-map-relief`, looked at in Shattered Lands.
Pictures: the pull request's.

- Build: the branch on `claude/outer-isles-relief` (#1272). Save `pens-after-arena`, DOSBox at
  320x240. The three staged layouts copied into `areas/sl/` for the play, removed after.
- `startat.py` put the party on 24 (60,56), (90,62) and (96,65), 36 (107,33), (25,62), (88,44) and
  (104,46), 16 (36,33) and (52,68), 22 (55,22). Each arrived.
- House and hall walls cast shade south and east. Ground patches, goods and brush drew as in the
  editor's picture.
- #1272's anchor fix holds here: the hold's bars and the glyph door stand in line with their fences.
- **Sand can look grainy just after an arrival** (36 near (107,33)): the stripes break up into
  specks, then come back within seconds. The map as it was before this branch does it too. Wait a
  few seconds before a picture. The cause wasn't looked for.
- Arrival squares only. No walk through, no talk, no fight. Not run on DOSBox-X or the recompiled
  program.

## The game's own shade

- Shade colours are now the game's own where it shades a map in the same palette, and a wall's far
  end casts none. Merchants' Isle has the town's mauve shade, the tunnel the game's tunnels' brown.
  The palettes of the outpost, the ruins and the maze have no shaded ground in the game: they keep
  the even darkening.
- Looked at in DOSBox with every staged map in place: 36 (107,33) and (63,33), 24 (60,56),
  22 (88,54), 12 (56,52), 21 (22,14). Shade runs unbroken from each wall's foot. Arrivals only.

## Shade from the wall's foot

- The tunnel's shade starts at the rim of dirt round the rock and reaches 24 pixels east, as in the
  game's tunnels. It follows the diagonal rock in one straight strip. Merchants' Isle's strip runs on
  past the door steps. The outpost's shade has the tint of the game's village.
- Looked at in DOSBox: 22 (38,24), (30,44) and (90,54), 36 (63,33) and (91,43), 24 (60,56). Arrivals
  only. The sand grain after an arrival showed again at 36 (63,33).
- `loadsave.sh` said "Cannot find the game window" twice: Xvfb had died with DOSBox still running and
  `/tmp/.X55-lock` left behind. With the stale lock removed and Xvfb started again it loaded.

## Second pass

- Pillars and slabs in the tunnel had green shade drawn in, the outpost's pillars pink, and rocks,
  cacti and dry brush on 36 and 16 pink, magenta or cream. Each now has the map's own shade.
- The tunnel's rock shades its rim too, so no lit band is left between rock and shade.
- Looked at in DOSBox: 22 (38,24) and (90,54), 36 (107,33), 24 (60,56), 16 (52,68). Arrivals only.

## Uneven borders, and shade for the huts, stalls and tents

- Daaki's asks of 02:41Z and 02:43Z. On 36 and 16 plain sand, packed earth and paving now meet in
  uneven lines, and loose plants and stones stand in clumps by the cliffs. No blocked square moved.
- The black ovals under the stalls and reed huts are gone. Each piece now throws a strip of the
  map's own shade south-east. The tents and lodges had none and have it too.
- Looked at in DOSBox with every staged map in place: 36 (44,45), (62,43), (74,43) and (42,63), 16 (46,65)
  and (60,68). The strips follow each piece's foot, and the borders drew as in the editor. Arrivals only.
- The start failed until a stale `/tmp/.X55-lock` was removed: its Xvfb had died in the last pause.
- The clumps had put 51 plants, stones and bones partly over walls and cliffs on 36 and 16. All now
  stand clear of them, most within 25 pixels of where they were. Seen at 36 (24,40) and (106,22) and at 16 (104,22).
