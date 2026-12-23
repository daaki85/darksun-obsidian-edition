# All the portraits that are left, in one batch (2026-12-23)

Daaki wants everything that is left painted in one go: **32 new talk portraits and two fixes**, for Shattered Lands. This note is complete and replaces
`2026-12-23-draj-portraits.md` for this work. There is no waiting for Daaki's word between groups any more. **Portraits only.** Claude does the code, maps, texts, stats and
map figures.

The pictures named below are in `img-2026-12-23-draj-portraits/`, next to this note, on the repository's `pr-assets` branch in `draj-portraits-brief/`.

## The work

- Repository `daaki85/darksun-obsidian-edition`. Go on in **pull request 1442** (branch `codex/draj-portraits-2`) and put everything there. Change its title and
  text to say so.
- Order: the two fixes, then groups 1, 2, 3 and 4.
- **Push after each group, or after every eight faces or so**, with the sheet brought up to date each time. Claude reviews as you go, and you don't have to wait for the
  review before going on. Look at the pull request's comments and at `draj-portraits-brief/` before each group.
- Put on the sheet every portrait at true size and at 4 times, next to its map figure and two of the game's own portraits. Follow "Pull request images" in `AGENTS.md`.
- **Do not merge without Daaki's OK.**

## Keep the faces apart

Thirty-two faces painted in a row drift towards one face. So:

- Each table has a last column, "Face, angle and mood". Follow it: it spreads face shapes, angles and moods over the people.
- After each group make a **second sheet, all faces together**: every new portrait so far, batches 1 and 2 too, side by side at true size and at 3 times, with no names under
  them. Compare each new face with all the others.
- If two could be brothers and the text doesn't say they are, change the later one: the bones of the face first (width, nose, jaw, brow), then the angle. New hair or a beard is
  not enough. Try it with hair and headdress covered.
- Compare these with extra care, since they share a map figure: the smith, bartender, dyer, potter, cook and kitchen slave; the fruit seller, cloak seller and hungry woman; the
  serf, sick wizard, slave and three captives; the giant and the herder; the Skimmer Pilot and the Old Pilot.
- Vary the backgrounds a little as well: plain dark, teal, warm brown, dusty grey.
- Put the all-together sheet in the pull request too.

## Two fixes to batch 2

1. **`nauhyotl`.** At true size he reads as a woman. He is a young man, "thin and wiry, with an owl-like stare" (Veiled Alliance, printed p. 45). Keep the wide stare and the
   golden color. Make the jaw and chin squarer, the brows heavier and lower and the lips thinner and paler, show the throat with an Adam's apple, and let the hair hang straight
   and flat to the shoulders, thinner at the sides, so that the face fills more of the picture.
2. **`cocoton`.** The blue lines on the shoulders read as a striped shirt. Paint one or two angular war signs on each shoulder, with plain skin around them, like the blue marks
   on his map figure (`five-new-figures.png`). The padded cream collar stays. Make the mouth level, without the slight smile: the book has him look "dumb and impassive".

## Size, colors and files

- **32 x 32 pixels, all of them filled.** No transparent pixels, no border and no frame: the game draws the stone frame (`in-the-game.png`; the man in it
  is today's borrowed portrait, and the white mark in his corner is only from a test).
- The palette is `PAL ` 1 of `GPLDATA.GFF`. A portrait is shown in the colors of the map the party stands on, so use **only the numbers that are the same
  on every map: 16-18, 20, 22-28, 30-79 and 128-222**. They are drawn in `safe-colors.png` and listed in `safe-colors.json`. There is no pure black among
  them; 208 is the darkest grey.
- The game's 112 portraits use 11 to 80 colors, and the middle one uses 37. **Aim for 35 to 60.**
- Deliver two files for each person, with the names given below:
  `obsidian-edition/art/grey-isles/sl/NAME/talk.png` (your 32 x 32 picture) and `obsidian-edition/art/grey-isles/sl/NAME/talk.chunk` (what the game reads).
- `face.py` makes the `talk.chunk` files from the PNGs, stops on a wrong size or color, and draws a sheet. Copy it somewhere outside the repository and run
  it in the `obsidian-edition` folder: `python3 /path/to/face.py /tmp/sheet.png /path/to/safe-colors.json weaver potter`.
  Portraits need `icons.encode`. In a test, faces packed with `art.plnr_frames` left the frame empty in the game.
- No Wake of the Ravager versions are needed.

## What earlier portraits taught us

Daaki turned down three rounds of talk portraits. These were the reasons:

1. **Too flat.** Faces of 8 to 12 colors looked like a cartoon. The game's faces have a lit side and a shadow side, with a dithered turn between them.
2. **Lost eyes.** Each open eye needs a white or lit iris pixel and a dark pupil. No doubled or smeared eyes, and no single stray bright pixel in them.
3. **Blotchy skin.** Patches of unrelated tones read as dirt. Keep one run of related skin tones, and change tone along the shape of the face.
4. **Too close.** Keep the game's framing: the face fills most of the square, with some hair or headdress and a bit of neck and collar.
5. **Background in the hair.** The background is plain or softly dithered, and the hair or headdress has a clear edge against it.
6. **Women who looked like men.** No square jaw, and no shadow on the upper lip that could be a moustache.
7. **Caricature.** Age, fear or cruelty comes from the eyes, brow and mouth, not from a huge nose or chin.

**Judge each one at true size first**, next to the game's own, and only then enlarged.

**Style to match**, in `stock-to-match.png` (the game's `PORT` numbers):

- 4, 47, 110 and 74 for lit and shadow sides on a man's face
- 56, 77, 48 and 81 for women; 77 also shows gold jewelry
- 25, 40 and 92 for turbans and beards
- 35 and 55 for bald heads, and 35 for marks on the skin
- 16 and 63 for headdresses and strong color

In `grey-isles-portraits.png`, our `patriarch`, `matriarch`, `daughter`, `druid`, `captain` and `relic-trader` are the level to reach. `kivssan` and
`salt-guard` have too few colors.

## Rules for all the people

- **The portrait and the map figure must be the same person**: hair, headdress, clothes and their colors. The player sees both at once. The sheets
  `3-people.png`, `4-people.png` and `isles-batch-5.png` show each figure as it is today, and the borrowed portrait on its left. **Don't copy the borrowed portrait.** It belongs
  to somebody else.
- Draji have coppery skin, a wide face, thin lips, dark eyes and little or no beard, and a citizen wears some headdress (Veiled Alliance, printed p. 40).
  Where a figure has golden or brown hair, follow the figure. **Only warriors may wear more than one feather.** Slaves and captives wear no jewelry.
- The rules on Draji looks are for Draj. The Isles people follow their own tables.
- Several people wear the same body on the map, so the portrait is where they become different people.
- The books are for looking up. Don't copy a book picture, and never put a book page, a game file, or a picture taken out of a game file into the
  repository as an asset. Screenshots and review sheets are fine.

## Group 1: traders and townsfolk of Draj (13)

| File name | Who | Looks | How they speak | Face, angle and mood |
| --- | --- | --- | --- | --- |
| `obsidian-smith` | The Obsidian Smith | 50, broad, brown headcloth and leather, small old cuts on the face, bright eyes | Loud, keen: thirty years at the work | Square, broad nose, short grey beard; faces us, grinning |
| `weaver` | The Weaver, who hides a girl in the back room | Woman about 45, long dark brown hair, brown leather | Wary, hushed | Long oval, thin lips; three-quarter left, eyes to the side |
| `bartender` | The Bartender of the Headless Giant | Round, red in the cheeks, brown headcloth and leather | Jovial, broke | Round, double chin, small nose; faces us, laughing |
| `dyer` | The Dyer | 30, thin, brown headcloth, a smear of green dye on one cheek | Friendly, worried about his sister | Narrow, big ears, pointed chin; three-quarter right, brows up |
| `potter` | The Potter | 60, narrow face, brown headcloth, grey clay dust | Anxious | Long and bony, high forehead, thin grey beard; head bowed, looking up |
| `fruit-seller` | The Fruit Seller | Woman about 25, long golden hair, brown leather, plump, sunburnt | Bright, cheeky | Round, wide mouth, snub nose; three-quarter left, open smile |
| `cloak-seller` | The Cloak Seller | Woman about 45, long golden hair, a strip of fine blue cloth at the neck, shrewd | Brisk, selling | Heart-shaped, high cheekbones, arched brow; three-quarter right, sidelong look |
| `hungry-woman` | The Hungry Woman | About 35, loose golden hair, hollow cheeks and eyes | Desperate | Gaunt, large eyes, sharp jaw; faces us, lips parted |
| `deserter` | The Deserter | 25, reddish-brown hair, blue-grey mail, unshaven, a bruise | Ashamed, defiant: "I ran. Everybody ran!" | Lean and angular, long nose; near profile to the left, eyes back at us |
| `draj-serf` | The Serf who walked to Teaquetzl for help | 40, long brown hair, bare shoulders, dust and sweat | Worn out, earnest | Broad, flat cheeks, stubble; three-quarter right, mouth open for breath |
| `sick-wizard` | The Sick Wizard | 50, long brown hair, bare shoulders, grey under the eyes, half asleep | Lost: "What day is it?" | Long, hollow, high bald brow under the hair; head tilted, lids half shut |
| `kitchen-slave` | The Kitchen Slave | Boy of about 15, brown headcloth, thin | Eager, scared of the cook | Small, boyish, big eyes, thin neck; three-quarter left, glancing over a shoulder |
| `draj-cook` | The villa's Cook | Man of 50, thick neck, brown headcloth, sweat, scowl | Bossy | Bull neck, low brow, squashed nose; three-quarter right, mouth turned down |

## Group 2: two people of the Grey Isles (2)

Each shares a portrait with another of our characters today. `isles-two-more.png` shows their map figures and the
portraits they borrow. Same size, colors, files and folder as the rest.

| File name | Who | Looks | How they speak | Face, angle and mood |
| --- | --- | --- | --- | --- |
| `gardener` | The Old Gardener on the giants' isle, a halfling dead for ages who still tends his flowers (a raaig) | **He is the Old Watcher's twin, and the talk says so: "Stop staring. He's my twin, you big fools!" So keep the same face**: blue-grey ghostly skin, wild pale blue hair, the brow, nose and glowing eyes. What differs: his head turns the other way, green leaves and a small white flower are caught in his hair, a smear of earth is on one cheek, soft green garden light falls on him in place of the lamp's glow, and he has a livelier, cross old man's look. Beside `watcher` the player must see two brothers, and not one picture used twice. | Cranky, fond of the flowers | As his twin, turned the other way |
| `maze-trader` | The Salt Trader, a prisoner among shapechangers in a dark hall | A man of about 55, nothing like Hadra. Pale head cloth worn loose, white stubble, a long bony face, cracked lips, salt dust in the wrinkles, a blue-grey robe. He has held still for days: eyes wide and turned to the side. Dark background. | A whisper: "Shh! Don't move." | Long and bony, sunken cheeks; three-quarter left, frozen, eyes to the right |

## Group 3: Draj, one face for each kind (8)

These have no names, and every man of the kind shows the same portrait. Give them a face you can meet twice, without a mark that only one man would have.

| File name | Who | Looks | How they speak | Face, angle and mood |
| --- | --- | --- | --- | --- |
| `jaguar-warrior` | The Jaguar Warriors. Their new figure, approved, is in `five-new-figures.png`. | A golden jaguar pelt with dark spots, its head worn as a hood with the fangs above the brow, and a hard Draji face open below. Brown leather, no feather. It must not be mistaken for Maxtlixoco's white helm. | Barked orders | Hard, wide jaw, broken nose; three-quarter left, mouth open in a shout |
| `moon-priest` | The Moon Priests, templars of the pyramid | Man of 40, shaven, red-orange and gold headdress, blue-grey cloak, a small yellow moon if it reads | Haughty, bored | Smooth oval, heavy lids, thin lips; chin up, looking down at us |
| `villa-guard` | The House Guards at the villa | Black hair, blue-grey mail, a heavy watchful face | Curt | Heavy, thick eyebrows, wide nose; faces us, mouth shut |
| `draj-slave` | Slaves in the market, villa and pyramid | Man of 30, long brown hair, bare shoulders | Quick whispers, sudden hope | Narrow, sharp cheekbones; three-quarter right, leaning in |
| `market-captive` | Captives from the market pen | Man of 45, long brown hair, broad and frightened | Pleading | Wide and soft, heavy cheeks, short beard; faces us, brows raised in the middle |
| `pens-captive` | Captives from the old slave pens | Man of 25, long brown hair, thin, a split lip | Bitter jokes | Thin, long jaw, crooked smile; three-quarter left |
| `garden-captive` | Captives at the pyramid | Man of 35, long brown hair, scrubbed clean and pale with fear: they were washed for the sacrifice | Whispers | Fine-boned, straight nose, hair combed back and wet; faces us, staring |
| `hired-knife` | Three hired killers | Man of 35, long dark brown hair, brown leather, a crooked nose | Cheerful menace | Triangular, small eyes, stubble; three-quarter right, smiling on one side |

The three captives end up living in the same village, so **they must be three clearly different men**.

## Group 4: the Grey Isles people who talk without a face, and the Old Pilot (9)

Today they talk beside a plain stone emblem. One face serves each kind, as the game's own guards share one. Give a
kind a face you can meet several times. `isles-batch-5.png` shows their map figures and the portraits they stand beside. **None may look like one of those
neighbours**, but a ssurran must be clearly the same people as the Shaman and Dirssa.

`guard`, `giant`, `warrior`, `female` and `young` already have folders in `art/grey-isles/sl` with their map figures. Add `talk.png` and `talk.chunk` there and
change nothing else in them. The other three need new folders.

| File name | Who | Looks | How they speak | Face, angle and mood |
| --- | --- | --- | --- | --- |
| `guard` | The House Guards of the Isles' merchant house | Man of 35, copper-brown cap with a pale metal band, blue coat with grey metal at the shoulders, sunburnt, square and clean-shaven, a small scar on the chin. Not the Captain: no moustache, no full helmet. | Bored, then suspicious: "Halt! Nobody goes down there. House orders." | Square, short nose; three-quarter right |
| `skimmer-pilot` | The Skimmer Pilot, who sails silt skimmers for the house | **A mul of 45** (half human, half dwarf): bald, no beard, copperish skin, a thick neck, broad cheekbones, slightly pointed ears. Dark blue-grey tattoo lines over the skull and one cheek. A dust cloth pulled down round the neck, eyes narrowed against the glare, deep sun lines, grey silt on the skin. No cap and no helmet. See `pilots.png`. | Gruff and quick about money | Weathered, broken nose; three-quarter left, squinting |
| `old-pilot` | The Old Pilot, who takes the party from isle to isle and waits for them | **A mul of 65**, the same people as the Skimmer Pilot, but not his brother: bald, no beard, sunken cheeks, loose skin on a thick neck, white eyebrows, faded tattoo lines round one eye and temple, a small bone ring in the ear, a plain brown wrap on the shoulders. See `pilots.png`. | Dry and patient: "This is as close as I go. I've seen what they throw." | Long and gaunt, heavy eyelids; three-quarter right, calm |
| `salt-hauler` | The Salt Hauler, a prisoner among shapechangers in a dark hall | Man of 30, reddish-brown hair to the ears, grey padded shirt, a tan strap over the shoulder, broad neck, hollow eyes, dark background. Not Toma: heavier face, darker hair, short beard. | Shaken: "One of them had my brother's face." | Broad, heavy cheekbones; faces us, haunted |
| `giant` | The giants of the camp | Bald, copper-orange skin, heavy brow, huge neck and shoulders filling the picture, seen a little from below. No tooth crown and no tusks: those are the Chief's. | Slow and good-natured: "I nearly stepped on you." | Massive and wide, small eyes; seen from below, turned right |
| `giant-herder` | The Giant Herder, who has lost four of his erdlus | The same people and older: bald, a short grey beard, a sagging, worried face, an erdlu feather behind one ear | Fretful, fond of his birds | As wide and longer, sagging cheeks; turned left, brows up |
| `warrior` | The ssurran warriors, desert lizard people | Green-brown scales, an orange crest from brow to neck, yellow eyes, a pad of pale bone at the shoulder, a closed, hard mouth | Proud and cold: "Stay out of the shallows, unscaled." | Long snout, strong jaw; near profile to the right |
| `female` | The ssurran women | Green scales, narrower head, a bright blue band across the brow and a blue strap, a small bone ornament, yellow eyes. The book sees "little difference between males and females", so no human lips, lashes or hair. | Wary, tired: "My mate hunts erdlu on the far shore. I do not sleep." | Narrow, slim snout; three-quarter left |
| `young` | The young ssurrans | A child: round brown head, green at the jaw, large yellow eyes, short snout, smooth small scales, no ornament | Curious and fierce: "You have no scales. Does the sun hurt you?" | Round, short snout; faces us |

Ssurrans in the book (Terrors Beyond Tyr, printed p. 103): skin from light green to brown to red, faces close to human ones, forked tongues, bone jewelry.

## What to leave alone

- Code, tests, map layouts (`areas/sl/draj-*.json`), texts, stats, item icons and map figures. Claude adds the names to the game after Daaki's OK.
- The approved portraits: Kalkin, Maxtlixoco, Tionaca, Chimali and Tectuktitlay. Ydris, Balint, Izel, Xicotencatl and Tlotipec stay as they are too.
- The portraits that stay: Pehtucl, Kurzak, Ylakez, Cuetzal and the city's steel-helmed guards.
- The Isles map figures (`base`, `combat` and the like) in the folders of group 4.
- Every other `talk.chunk`, and all of Wake of the Ravager.
