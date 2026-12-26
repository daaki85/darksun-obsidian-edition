# Five more talk portraits for Draj (2026-12-26)

Draj gets three side stories in release 2.22.0, and five new people talk in them. **Paint five talk portraits for Shattered Lands. Portraits only.** Claude does the code, maps, texts, stats and map figures.

Everything named below is on the repository's `pr-assets` branch. Fetch it first:

`git fetch origin pr-assets && git show FETCH_HEAD:draj-portraits-brief/2026-12-23-portraits-all-the-rest.md`

That earlier brief is still the rule for **size, colors, files, framing, style and the seven faults of earlier portraits**. In short: 32 x 32 pixels, all filled, no frame; only color numbers 16-18, 20, 22-28, 30-79 and 128-222; 35 to 60 colors; a lit side and a shadow side; clear eyes. `face.py` and `safe-colors.json` are in `draj-portraits-brief/img-2026-12-23-draj-portraits/`.

## The work

- Repository `daaki85/darksun-obsidian-edition`, a new branch `codex/draj-side-story-portraits` from `obsidian-edition`, one draft pull request into `obsidian-edition`.
- For each person two files: `obsidian-edition/art/grey-isles/sl/NAME/talk.png` and `talk.chunk` (made by `face.py`). The folders already hold the map figures on the branch `claude/draj-side-stories`. Add only the two files and change nothing else.
- Put a sheet in the pull request: each portrait at true size and at 4 times, next to its map figure and two of the game's own portraits, and then all five beside the Draj portraits that are already in the game, without names.
- **Do not merge without Daaki's OK.**

## The people

Their map figures are in `draj-portraits-brief/img-2026-12-26-side-stories/five-people.png` (front, back, side, two blows). **The portrait and the figure must be the same person**: hair, clothes and colors. All five are human Draji: coppery skin, a wide face, thin lips, dark eyes (*Veiled Alliance*, printed p. 40).

| File name | Who | Looks | How they speak | Face, angle and mood |
| --- | --- | --- | --- | --- |
| `ular-lael` | Ular Lael, who catches beasts for the arena and sleeps in the straw of an empty cage | Woman about 35, long dark brown hair, loose and unbrushed, a piece of straw in it. Spotted hides at the shoulders, a dark leather collar with three small bone claws. A thin claw scar on one cheekbone. | Quiet and direct. She likes animals better than people. | Lean, high cheekbones, a short straight nose, slanting eyes with light brown irises; three-quarter left, chin low, watching you as a cat does. No cat's ears, pupils or whiskers. |
| `citlali` | Citlali of House Voyan, a silk trader whom House Tsalaxa is driving out of business | Woman about 35, long dark brown hair, combed. A fine yellow silk robe with deep red stripes and edge. Two small gold earrings, one short feather. | Practical, sharp about money, tired | Oval, full cheeks, straight brows; three-quarter right, one brow raised, mouth closed. Not the Cloak Seller. |
| `ohtli` | Ohtli, a grain clerk whom a templar forced to learn magic | Man of 20, short dark hair cut straight over the brow, a plain undyed cream tunic, a smear of ink on the jaw | Frightened, polite, ashamed | Round and soft, large eyes, small chin, no beard; faces us, eyes lifted, lips apart |
| `tochtli` | Tochtli, hired for a hunt. He is the bait, and doesn't know it. | Man of 19, black hair under a tan headband, a brown hide vest, a spot of dried blood on the neck | Young, trusting, talks too much | Long and narrow, big ears, wide grin with a gap in the teeth; three-quarter left. Not Ohtli's brother. |
| `cipac` | Cipac, hired for the same hunt. He carries the net. | Man of 55, short gray hair under a tan headband, dark gray furs on the shoulders, a bone bead at the neck, deep lines | Few words, hard | Square and heavy, a flat broken nose, thin mouth, one eyelid drooping; near front, turned slightly right, unmoved |

Compare them with extra care against `deserter`, `hired-knife`, `kitchen-slave`, `weaver` and `cloak-seller`.
