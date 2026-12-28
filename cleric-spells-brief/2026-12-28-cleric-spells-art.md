# Icons and spell graphics for four new cleric spells (2026-12-28)

Daaki wants you to draw the **icons and the graphics** for four new cleric spells in Wake of the Ravager. Claude is building the spells and puts your pictures into the game. **Pictures only:** change no code, rules or text.

This note and its pictures are on the `pr-assets` branch of `daaki85/darksun-obsidian-edition`, in the folder `cleric-spells-brief/`:

`git fetch origin pr-assets && git show FETCH_HEAD:cleric-spells-brief/2026-12-28-cleric-spells-art.md`

- `icons-now.png`: the game's own icons for spells like these, large and at true size.
- `icons-measure.png`: more of the game's icons, as they look on the spell screen.
- `spell-graphics-now.png`: the game's own spell graphics, large and at true size.
- `elementals.png`: the four greater elementals of the original game.
- `colours-icons.png` and `colours-graphics.png`: the colors you may use, each with its number and its hex value.

## The four spells

| Spell | Level, element | What happens in play |
|---|---|---|
| **Shooting Stars** | 9, fire | A rain of fire and sparks falls over a wide area. Then four blazing stars strike up to four enemies in it. |
| **Storm of Vengeance** | 9, water | A black storm cloud stands over one place for ten rounds. It drops acid rain, then lightning, then hail, then howls with wind. |
| **Mountainous Barrier** | 9, earth | A wall of mountain rock bursts out of the ground in a line and stays there, blocking the way. |
| **Elemental Swarm** | 10, any element | One huge elemental of the caster's own element (air, earth, fire or water) comes to fight for the party. |

## Part 1: the icons

One icon a spell. Draw **three different ideas for each**, and say which one you would pick. Daaki chooses.

- 16 by 16 pixels. **One bold, simple sign on a colored tile**, almost a rune, with plenty of empty tile around it.
- The tile is softly mottled in two or three close shades. Its top and left edges are light, its right and bottom edges are dark. The sign is carved in: a dark line with its lit edge to the right or below.
- No people, faces, eyes, letters or numbers. No tiny scenes.
- Use only the colors in `colours-icons.png`.

| Spell | Tile | The idea to show | Must not be mistaken for |
|---|---|---|---|
| Shooting Stars | red and orange | falling stars | Meteor Swarm, Fire Seeds |
| Storm of Vengeance | deep blue and violet, as Greater Water | a storm that punishes | the mod's Lightning Storm and Tempest, which are little clouds with bolts |
| Mountainous Barrier | brown, as Wall of Stone | a mountain that stands in the way | Wall of Stone (the box) |
| Elemental Swarm | pale silver, since all four elements share this one icon | the four elements called at once | the Greater Elementals (a cross in a circle on a line) |

## Part 2: the graphics

How the game shows a spell on the ground: it takes one small picture and sets many copies of it side by side over the area, about 16 pixels apart, so that they overlap. So each picture must look right **alone and as a crowd**. The view is from above at a slant: things stand upright, and a circle on the ground is twice as wide as it is deep.

Rules for all of them:

- True game size, hard pixels. No soft edges and no half-see-through pixels.
- Clear background. The bottom middle of the picture is the point that stands on the ground. Keep it in the same place in every frame.
- Use only the colors in `colours-graphics.png`. The other colors change from one area to the next.
- Frames loop without a jump, unless it says otherwise.
- The party and the enemies stand among the copies and must still be seen. Leave gaps where it says so.
- It must read on pale orange sand and on dark grey stone.

### What to draw

| File | Size, at most | Frames | What it is |
|---|---|---|---|
| `stars-rain` | 34 by 40 | 4 | **Shooting Stars, the rain.** Slanting streaks of fire and white sparks, some hitting the ground. At least half of it clear. |
| `stars-strike` | 48 by 72 | 6, played once | **Shooting Stars, the star.** One blazing star comes down from the upper left, bursts at the feet of its target and dies out. |
| `storm-acid` | 40 by 44 | 4 | **Storm of Vengeance, rounds 1 and 2.** Black-grey cloud above, sickly green rain below. |
| `storm-lightning` | 40 by 44 | 4 | **Round 3.** The same cloud, with a white bolt to the ground in one frame of the four. |
| `storm-hail` | 40 by 44 | 4 | **Round 4.** The same cloud, with hailstones. |
| `storm-wind` | 40 by 44 | 4 | **Rounds 5 to 10.** The same cloud, its lower edge torn sideways by wind, with a little rain. |
| `barrier-rock` | 36 by 52 | 4 still shapes, no movement | **Mountainous Barrier.** Four different jagged crags. Mixed in a row, they read as one ridge. Solid, no gaps at the foot. |
| `barrier-rise` | 36 by 52 | 4, played once | **The barrier rising.** The first of those crags breaks out of the ground, with dust and stones. It ends as that crag. |
| `swarm-air`, `swarm-earth`, `swarm-fire`, `swarm-water` | 56 by 56 | 6, played once | **Elemental Swarm, the arrival.** A burst at the spot where the elemental appears: whirling wind, breaking ground, a ring of flame, a rising wave. The same size and timing for all four. The middle opens up in the last two frames, where the elemental then stands. |

For the storm, the top of the cloud must be the same in all four files, in the same place, so that the storm changes without a jump. Keep the cloud in the top third and leave at least half of the lower part clear.

The ones that matter most are `stars-rain`, the four storms and `barrier-rock`. Claude has not yet proved that the game can show `stars-strike`, `barrier-rise` and the four `swarm` bursts, so draw those last.

### What can stay as it is

- The greater elementals keep the looks they have in the mod today. Elemental Swarm uses them. **Draw no new creatures.**
- Wall of Stone keeps its round boulders. The barrier should look taller and sharper than that.
- The spells use the game's own sounds.

## How to deliver

- Put everything on the `pr-assets` branch, in a new folder `cleric-spells-art/`, following "Pull request images" in `AGENTS.md`. **Open no pull request and merge nothing.**
- Icons: one PNG each, 16 by 16, named like `icon-shooting-stars-a.png`, with `-b` and `-c` for the other ideas.
- Graphics: one PNG each, with the frames side by side from left to right, all the same size, on a clear background.
- `icons-sheet.png`: all twelve icons at 16 times size and at true size, on dark grey stone.
- `graphics-sheet.png`: every graphic at 4 times size. For the rain, the storms and the rock, show also a patch of copies set 16 pixels apart, once on orange sand and once on dark grey stone, with a plain figure 40 pixels tall among them for scale.

## Before you report

- [ ] Every color is in the right color picture.
- [ ] Every size and frame count is within the table.
- [ ] Nothing you deliver is copied from the game's own pictures.
- [ ] Each file opens from GitHub and matches the one you made.

Report the commit, the links to the two sheets, one line for each icon idea with your pick for each spell, and anything you left out.
