# A window and nine icons for the ranger's species enemy (2026-12-28)

Daaki wants you to draw a **small window and nine icons** for both games, in the look of the weapon window you drew (pull request 797). Claude has built the window and puts your pictures into the games. **Pictures only:** change no code, rules or text.

This note and its pictures are on the `pr-assets` branch of `daaki85/darksun-obsidian-edition`, in the folder `species-enemy-brief/`:

`git fetch origin pr-assets && git show FETCH_HEAD:species-enemy-brief/2026-12-28-species-enemy-window-art.md`

- `weapon-window.png`: your weapon window in the game. **This is the look to match.** The art itself is in `obsidian-edition/dsloader/weapon-panel.zip`.
- `popup-shattered-lands.png` and `popup-wake.png`: the new window running in each game, with stand-in art: a piece cut from your weapon window, and the games' own creatures. All of that is what you replace.
- `layout.png`: where everything stands, in pixels.
- `creatures.png`: one creature of each kind from each game.
- `colours-shattered-lands.png` and `colours-wake.png`: the colors you may use in each game, each with its number and its hex value.

## What it is

A ranger picks one kind of creature to hunt and has a better chance to hit it for life. The window opens over the map or over character creation. The player points at an icon to read its name, and clicks it to choose.

A ranger normally sees all nine icons, in places 1 to 9. One kind of ranger, the Seeker, sees only four (numbers 1, 4, 6 and 7 below), and they move up into places 1 to 4. So **any icon can stand in any place, and any place can be empty**.

## Part 1: the window

- **176 by 148 pixels**, a complete window with its own frame on all four sides. It is smaller than the weapon window (214 by 182).
- The same materials as the weapon window: black obsidian, a chipped blue-grey stone edge, a few strong shapes behind the icons, a little of the red sun if there is room.
- Behind the icons, a **hunting** picture instead of the crossed swords. For example a ranger's bow and arrow, or claw marks torn through the stone. Your choice.
- **Twelve places**, four across and three down, each 32 by 32 pixels. The first starts 12 pixels from the left and 7 from the top. The next one across is 40 pixels on, the next one down 34 pixels on.
- Nine places are used today and three are kept for later kinds. An **empty place must look finished**, not like something missing: for example a shallow, dark recess in the stone. All twelve have the same empty look.
- Keep it dark and quiet behind the two lines of text and the two buttons (see `layout.png`). The text is white in one game and dull yellow in the other. The program draws the text and the buttons, so draw neither.

Two layers, the same size:

| Layer | What it is |
|---|---|
| `panel` | The whole window, with all twelve places empty. |
| `face` | The same window, with a blue-grey tile lying in all twelve places, as under your weapon icons. The background shows through it faintly. The program shows this tile only where an icon stands. |

## Part 2: the nine icons

- **32 by 32 pixels** on a clear background. Keep the picture inside the middle 28 by 28. The program draws a one-pixel border around each place, and a bright one under the pointer.
- One bold picture for each kind: a head, a skull, a claw or a mark reads better at this size than a whole figure. The nine should look like one set, and match your weapon icons in light and outline.
- No letters or numbers.
- Each icon must be told from the other eight at true size, and must read on the blue-grey tile.

| No. | Kind | Creatures in it | One idea |
|---|---|---|---|
| 1 | The undead | zombies, skeletons, meorties | a skull |
| 2 | Beings of other planes | elementals, genies, fiends | a horned face in flame |
| 3 | Vermin | spiders, mastyrials (huge scorpions), beetles | a scorpion's tail and claws |
| 4 | Mind-eaters | psurlons (worms with minds), mind flayers, feyrs | a mind flayer's tentacled face |
| 5 | Lizards and serpents | ssurrans (lizard people), silt runners, yuan-ti | a snake's or lizard's head |
| 6 | Slavers and brigands | slave hunters, thieves, thugs | a shackle and a whip |
| 7 | Templars and defilers | the sorcerer-kings' priests, and wizards who turn the land to ash | a robed hood with a glowing hand |
| 8 | Giants | giants, half-giants | a huge fist |
| 9 | Wyverns and drakes | wyverns, elemental drakes | a winged dragon-like head |

The ideas are only a start. Use a better one if you have it.

## Colors

The two games have different colors, so every picture comes **twice**, once for each game. Draw it once, then match it to each game's colors. Use only the colors in that game's color picture, since the others change from one area to the next. Hard pixels: no soft edges and no half-see-through pixels.

## How to deliver

Put everything on the `pr-assets` branch, in a new folder `species-enemy-art/`, following "Pull request images" in `AGENTS.md`. **Open no pull request and merge nothing.**

- `sl-panel.png`, `sl-face.png`, `wake-panel.png`, `wake-face.png`: 176 by 148 each. `sl` is Shattered Lands.
- `sl-1.png` to `sl-9.png` and `wake-1.png` to `wake-9.png`: 32 by 32 each, on a clear background, numbered as in the table.
- `sheet.png`: for each game, the finished window at 4 times size and at true size, with all nine icons, and again with only the Seeker's four in places 1 to 4.

## Before you report

- [ ] Every color is in that game's color picture.
- [ ] Every size is exact.
- [ ] The panel and the face are the same picture everywhere outside the twelve places.
- [ ] Nothing you deliver is copied from the game's own pictures.
- [ ] Each file opens from GitHub and matches the one you made.

Report the commit, the link to `sheet.png`, one line for each icon on what it shows, and anything you left out.
