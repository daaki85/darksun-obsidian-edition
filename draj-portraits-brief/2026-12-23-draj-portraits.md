# New talk portraits for the people of Draj (2026-12-23)

**For the work that is left, use `2026-12-23-portraits-all-the-rest.md` instead of this note.** It has everything in one batch.

Daaki wants you to paint the talk portraits for the City of Draj chapter of Shattered Lands. Today its people borrow the portraits of other people in
the game, and Daaki's rule is: "We shouldn't reuse portraits from other NPCs." There are **43 portraits in five batches** (33 for Draj, and ten for the Grey Isles: two in batch 3, eight in batch 5), the most important first.
**Portraits only.** Claude does the code, maps, texts, stats and map figures.

The pictures named below are in `img-2026-12-23-draj-portraits/`, next to this note. Both are on the repository's `pr-assets` branch, in `draj-portraits-brief/`.

## The work

- Repository `daaki85/darksun-obsidian-edition`. Branch from `origin/obsidian-edition`, which holds the Draj chapter now, and open the pull requests into it.
- **One draft pull request for each batch**, for example from `codex/draj-portraits-1`. Finish batch 1 and wait for Daaki's word on it before you start
  batch 2, so that a change of style costs five portraits and not 43.
- Put **one sheet** in each pull request: every portrait at true size and at 4 times, next to its person's map figure and two or three of the game's own
  portraits. Follow "Pull request images" in `AGENTS.md`.
- **Do not merge without Daaki's OK.**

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
  it in the `obsidian-edition` folder: `python3 /path/to/face.py /tmp/sheet.png /path/to/safe-colors.json kalkin maxtlixoco`.
  Portraits need `icons.encode`. In a test, faces packed with `art.plnr_frames` left the frame empty in the game.
- Draj is only in Shattered Lands, so no Wake of the Ravager versions are needed.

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
  `1-people.png` to `4-people.png` show each figure as it is today, and the borrowed portrait on its left. **Don't copy the borrowed portrait.** It belongs
  to somebody else.
- Draji have coppery skin, a wide face, thin lips, dark eyes and little or no beard, and a citizen wears some headdress (Veiled Alliance, printed p. 40).
  Where a figure has golden or brown hair, follow the figure. **Only warriors may wear more than one feather.** Slaves and captives wear no jewelry.
- No two of the 43 may look like one face with other hair. Change the angle, age, build and expression.
- Several people wear the same body on the map, so the portrait is where they become different people.
- The books are for looking up. Don't copy a book picture, and never put a book page, a game file, or a picture taken out of a game file into the
  repository as an asset. Screenshots and review sheets are fine.

## Batch 1: the five

Daaki has settled the looks of Kalkin (`kalkin-figure.png`), Maxtlixoco (`maxtlixoco-figure.png`) and Tionaca (`five-new-figures.png`). `1-people.png` still
shows the old figures of the last two. The eyes of the figures may still change, and that doesn't touch the portraits. Chimali's
figure is settled too (`chimali-figure.png`).

**1. `kalkin`, Count Kalkin.** A noble guest in a merchant house's villa. The war is lost, Tectuktitlay is looking for somebody to blame, and the Count can't leave.
He has written a letter that would ruin another man, and doesn't dare to send it. Black hair to the shoulders, gold headcloth with one turquoise stone and **one green feather**, clean-shaven. Turquoise cloak, yellow
shirt, silver necklace with one blue-green stone. **An ordinary, rather small chin.** Daaki sent back an earlier figure because the chin was too big.
He speaks without contractions, stiffly, and shouts when he is afraid. He can be a frightened man or a vicious one, so give him pride with fear under it.
Figure: `kalkin-figure.png`. He is in no book.

**2. `maxtlixoco`, Maxtlixoco.** The high templar and the last fight. A lean man near 60, coppery skin, hard lines. He wears the **Jaguar Helm**: the skull and
hide of a white jaguar, bone white with dark spots and green eyes, its fangs above his brow and his face open below. A shirt of white bone scales over a **blue robe**, so
show scales at the neck and blue at the shoulders. The robe's gold belt and hem are too low for the portrait. No cloak. The helm's icon is
`art/grey-isles/items/sl/jaguar-helm.chunk`. He is zealous and cruel, and he exclaims. He enjoys this. Veiled Alliance, printed p. 39, gives his rank and no
looks. For the helm see the Complete Gladiator's Handbook, printed p. 125.

**3. `tionaca`, Queen Tionaca.** Tectuktitlay's wife, who plots against him. She was born in Raam to parents from Balic, so she is **paler than the Draji**, and
her people call her the Flame Woman for her **red hair**, which is long and loose. About 38. A tall gold headdress like a crown with one turquoise stone, a gold
collar, a jade green gown. She is cold, exact and always calculating. She is beautiful, and she isn't smiling. Veiled Alliance, printed p. 39 and 45.

**4. `chimali`, Chimali Zaachila.** She is a wizard and leads the Veiled Alliance in hiding under the pyramid. An old Draji woman who looks wise and trustworthy. Lined, coppery skin and brown eyes. Black hair, grey at the temples, pulled up tight into a topknot
in a wide copper band. A **cream wool poncho with red and turquoise woven stripes**, and a bit of the **red smock** at the neck if it shows. The poncho's
yellow fringe is too low for the portrait. No feather and no other jewelry.
She is calm and warm, and sounds sure even when she isn't. Veiled Alliance, printed p. 43. Figure: `chimali-figure.png`, not the golden-haired one in `1-people.png`.

**5. `tectuktitlay`, Tectuktitlay, the sorcerer-king.** He has no figure. Only his voice is heard, with this portrait. **Daaki wants him hidden: a shadow on a
curtain, lit from behind, with a feathered headdress and two moons.** The whole description is in `2026-12-23-draj-portraits-tectuktitlay.md`.

## Batch 2: the other named people

Daaki has approved the new figures of Tlotipec and Cocoton, in `five-new-figures.png`. `2-people.png` still shows the old ones.

| File name | Who | Looks | How they speak |
| --- | --- | --- | --- |
| `ydris` | Ydris, who runs the villa of House Tsalaxa | About 50, pale turban, short dark beard, blue-violet robe. He is the brother of the Isles' `patriarch`: the same brow and nose, but neater and cooler. | Urbane, businesslike |
| `balint` | Balint, a templar who hides grain | Heavy, 55 to 60, red-orange and gold templar headdress, dark blue-grey cloak | Greedy and blustering, to hide his fear |
| `izel` | Izel, the templar at the market post, a woman | About 35, thin and tired, the same templar dress as Balint | Short, sharp, resentful |
| `xicotencatl` | Xicotencatl, who feeds the jaguars and helps the Alliance | Young, reddish-brown hair, blue-grey mail, weathered. A healed claw mark would suit him. Veiled Alliance, printed p. 46 | Careful, dry |
| `nauhyotl` | Nauhyotl, a wizard who took a templar's gold | Young, thin, golden hair to the shoulders, brown leather, a **stare like an owl's**. Veiled Alliance, printed p. 45 | Nervous, guilty |
| `tlotipec` | Tlotipec, once a slaver, who now teaches slaves in secret | Old and lined, cream turban with one small stone, grey-white hair to the neck, no beard, worn **plum** robe | Gentle |
| `cocoton` | Cocoton, a mul who carries the sick | Big and bald, copper skin, padded cream cloth at the collar, thin blue war signs at the shoulders, with skin between the lines. He looks slow, and he isn't. Veiled Alliance, printed p. 44 | Few words, quiet |

## Batch 3: traders and townsfolk

| File name | Who | Looks | How they speak |
| --- | --- | --- | --- |
| `obsidian-smith` | The Obsidian Smith | 50, broad, brown headcloth and leather, small old cuts on the face, bright eyes | Loud, keen: thirty years at the work |
| `weaver` | The Weaver, who hides a girl in the back room | Woman about 45, long dark brown hair, brown leather | Wary, hushed |
| `bartender` | The Bartender of the Headless Giant | Round, red in the cheeks, brown headcloth and leather | Jovial, broke |
| `dyer` | The Dyer | 30, thin, brown headcloth, a smear of green dye on one cheek | Friendly, worried about his sister |
| `potter` | The Potter | 60, narrow face, brown headcloth, grey clay dust | Anxious |
| `fruit-seller` | The Fruit Seller | Woman about 25, long golden hair, brown leather, plump, sunburnt | Bright, cheeky |
| `cloak-seller` | The Cloak Seller | Woman about 45, long golden hair, a strip of fine blue cloth at the neck, shrewd | Brisk, selling |
| `hungry-woman` | The Hungry Woman | About 35, loose golden hair, hollow cheeks and eyes | Desperate |
| `deserter` | The Deserter | 25, reddish-brown hair, blue-grey mail, unshaven, a bruise | Ashamed, defiant: "I ran. Everybody ran!" |
| `draj-serf` | The Serf who walked to Teaquetzl for help | 40, long brown hair, bare shoulders, dust and sweat | Worn out, earnest |
| `sick-wizard` | The Sick Wizard | 50, long brown hair, bare shoulders, grey under the eyes, half asleep | Lost: "What day is it?" |
| `kitchen-slave` | The Kitchen Slave | Boy of about 15, brown headcloth, thin | Eager, scared of the cook |
| `draj-cook` | The villa's Cook | Man of 50, thick neck, brown headcloth, sweat, scowl | Bossy |

### Batch 3 also has two people of the Grey Isles

Daaki asked for these on 23 December. Each shares a portrait with another of our characters today. `isles-two-more.png` shows their map figures and the
portraits they borrow. Same size, colors, files and folder as the rest.

| File name | Who | Looks | How they speak |
| --- | --- | --- | --- |
| `gardener` | The Old Gardener on the giants' isle, a halfling dead for ages who still tends his flowers (a raaig) | **He is the Old Watcher's twin, and the talk says so: "Stop staring. He's my twin, you big fools!" So keep the same face**: blue-grey ghostly skin, wild pale blue hair, the brow, nose and glowing eyes. What differs: his head turns the other way, green leaves and a small white flower are caught in his hair, a smear of earth is on one cheek, soft green garden light falls on him in place of the lamp's glow, and he has a livelier, cross old man's look. Beside `watcher` the player must see two brothers, and not one picture used twice. | Cranky, fond of the flowers |
| `maze-trader` | The Salt Trader, a prisoner among shapechangers in a dark hall | A man of about 55, nothing like Hadra. Pale head cloth worn loose, white stubble, a long bony face, cracked lips, salt dust in the wrinkles, a blue-grey robe. He has held still for days: eyes wide and turned to the side. Dark background. | A whisper: "Shh! Don't move." |

## Batch 4: one face for each kind

These have no names, and every man of the kind shows the same portrait. Give them a face you can meet twice, without a mark that only one man would have.

| File name | Who | Looks | How they speak |
| --- | --- | --- | --- |
| `jaguar-warrior` | The Jaguar Warriors. Their new figure, approved, is in `five-new-figures.png`. | A golden jaguar pelt with dark spots, its head worn as a hood with the fangs above the brow, and a hard Draji face open below. Brown leather, no feather. It must not be mistaken for Maxtlixoco's white helm. | Barked orders |
| `moon-priest` | The Moon Priests, templars of the pyramid | Man of 40, shaven, red-orange and gold headdress, blue-grey cloak, a small yellow moon if it reads | Haughty, bored |
| `villa-guard` | The House Guards at the villa | Black hair, blue-grey mail, a heavy watchful face | Curt |
| `draj-slave` | Slaves in the market, villa and pyramid | Man of 30, long brown hair, bare shoulders | Quick whispers, sudden hope |
| `market-captive` | Captives from the market pen | Man of 45, long brown hair, broad and frightened | Pleading |
| `pens-captive` | Captives from the old slave pens | Man of 25, long brown hair, thin, a split lip | Bitter jokes |
| `garden-captive` | Captives at the pyramid | Man of 35, long brown hair, scrubbed clean and pale with fear: they were washed for the sacrifice | Whispers |
| `hired-knife` | Three hired killers | Man of 35, long dark brown hair, brown leather, a crooked nose | Cheerful menace |

The three captives end up living in the same village, so **they must be three clearly different men**.

## Batch 5: the Grey Isles people who talk without a face

Daaki asked for all eight on 23 December. Today they talk beside a plain stone emblem. One face serves each kind, as the game's own guards share one. Give a
kind a face you can meet several times. `isles-batch-5.png` shows their map figures and the portraits they stand beside. **None may look like one of those
neighbours**, but a ssurran must be clearly the same people as the Shaman and Dirssa.

`guard`, `giant`, `warrior`, `female` and `young` already have folders in `art/grey-isles/sl` with their map figures. Add `talk.png` and `talk.chunk` there and
change nothing else in them. The other three need new folders.

| File name | Who | Looks | How they speak |
| --- | --- | --- | --- |
| `guard` | The House Guards of the Isles' merchant house | Man of 35, copper-brown cap with a pale metal band, blue coat with grey metal at the shoulders, sunburnt, square and clean-shaven, a small scar on the chin. Not the Captain: no moustache, no full helmet. | Bored, then suspicious: "Halt! Nobody goes down there. House orders." |
| `skimmer-pilot` | The Skimmer Pilot, who sails silt skimmers for the house | Man of 45, the same cap pushed back, a dust cloth pulled down round the neck, eyes narrowed against the glare, deep sun lines, grey silt on the skin | Gruff and quick about money |
| `salt-hauler` | The Salt Hauler, a prisoner among shapechangers in a dark hall | Man of 30, reddish-brown hair to the ears, grey padded shirt, a tan strap over the shoulder, broad neck, hollow eyes, dark background. Not Toma: heavier face, darker hair, short beard. | Shaken: "One of them had my brother's face." |
| `giant` | The giants of the camp | Bald, copper-orange skin, heavy brow, huge neck and shoulders filling the picture, seen a little from below. No tooth crown and no tusks: those are the Chief's. | Slow and good-natured: "I nearly stepped on you." |
| `giant-herder` | The Giant Herder, who has lost four of his erdlus | The same people and older: bald, a short grey beard, a sagging, worried face, an erdlu feather behind one ear | Fretful, fond of his birds |
| `warrior` | The ssurran warriors, desert lizard people | Green-brown scales, an orange crest from brow to neck, yellow eyes, a pad of pale bone at the shoulder, a closed, hard mouth | Proud and cold: "Stay out of the shallows, unscaled." |
| `female` | The ssurran women | Green scales, narrower head, a bright blue band across the brow and a blue strap, a small bone ornament, yellow eyes. The book sees "little difference between males and females", so no human lips, lashes or hair. | Wary, tired: "My mate hunts erdlu on the far shore. I do not sleep." |
| `young` | The young ssurrans | A child: round brown head, green at the jaw, large yellow eyes, short snout, smooth small scales, no ornament | Curious and fierce: "You have no scales. Does the sun hurt you?" |

Ssurrans in the book (Terrors Beyond Tyr, printed p. 103): skin from light green to brown to red, faces close to human ones, forked tongues, bone jewelry.

## What to leave alone

- Code, tests, map layouts (`areas/sl/draj-*.json`), texts, stats, item icons and map figures. Claude adds the names to the game after Daaki's OK.
- The portraits that stay: Pehtucl, Kurzak, Ylakez, Cuetzal and the city's steel-helmed guards.
- The Isles map figures (`base`, `combat` and the like) in the folders of batch 5.
- Every other `talk.chunk`, and all of Wake of the Ravager.
