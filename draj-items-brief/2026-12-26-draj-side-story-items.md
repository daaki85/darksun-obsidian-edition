# Three item pictures for Draj's side stories (2026-12-26)

Daaki wants you to draw the inventory pictures of the three rewards in Draj's new side stories, for release 2.22.0. **These three pictures only.** Claude does the code, stats, texts and quests. The items are won in Shattered Lands, and a party carries them into Wake of the Ravager, so each picture is needed in both games.

This job stands on its own. It is separate from the five talk portraits: another branch and another pull request.

Everything named below is on the repository's `pr-assets` branch:

`git fetch origin pr-assets && git show FETCH_HEAD:draj-items-brief/2026-12-26-draj-side-story-items.md`

`draj-items-brief/img-2026-12-26-side-stories/measure.png` shows the games' own rings, cloaks and necklaces at 9 times and at twice their true size, with our earlier ones and Claude's three drafts beside them. **Those of the game are the measure** for size, slant, light and weight. The drafts are stand-ins, and you need not follow them.

## The work

- Repository `daaki85/darksun-obsidian-edition`. Branch `codex/draj-side-story-items` from `obsidian-edition`, one **draft pull request** into `obsidian-edition`.
- Six files: `obsidian-edition/art/grey-isles/items/sl/NAME.chunk` and `obsidian-edition/art/grey-isles/items/wr/NAME.chunk` for each of the three names. Change nothing else. Claude's drafts have the same names on the branch `claude/draj-side-stories`, and yours will replace them.
- Each file is a one-frame picture made by `icons.encode(rows)` (`obsidian-edition/dsloader/icons.py`). `rows` holds palette numbers, and `None` is transparent.
- Put one sheet in the pull request: each picture enlarged and at true size, in both games' colors, beside the games' pictures from `measure.png` and Claude's draft. Follow "Pull request images" in `AGENTS.md`.
- **Do not merge without Daaki's OK.** Daaki will see yours and Claude's side by side.

## The pictures

| File name | Item | Measure | Size |
| --- | --- | --- | --- |
| `founders-ring` | The ring of the woman who founded Draj's Veiled Alliance, the secret league of wizards. Ring of Protection +2 | Rings 1508 to 1511 | 8 x 8 at most |
| `silk-robe` | A robe of wyrm silk from the traders of House Voyan. Its wearer resists fire | Cloaks 1053 and 30022 | 17 x 14 at most |
| `ulars-collar` | The collar of Ular Lael, who catches beasts for the arena. Its wearer moves like a cat | Necklaces 1107, 2019 and 31012 | 13 x 12 at most |

**1. Founder's ring.** Worn gold, old and plain, several generations handed down. One small stone, pale and cold, with a blue glint. Nobody may guess from it that it belongs to wizards, so no runes, stars or eyes. Not to be mistaken for the ring with a flame (`fire-ring`) or for the game's four rings.

**2. Silk robe.** A robe and not a cloak: it should show two short, wide sleeves or an open front. Fine yellow silk with a few deep red stripes and a red edge, light and thin, falling in soft folds. The trader Citlali wears the same cloth (`draj-portraits-brief/img-2026-12-26-side-stories/five-people.png`, second row). One or two small fire glints at the hem. Not to be mistaken for the blue Cloak of Protection.

**3. Ular's collar.** A broad band of dark leather, worn soft, with three small bone claws hanging from it at the front and one spot of green. It lies open, as a collar taken off does, so that the hole in the middle shows. Not to be mistaken for the game's necklaces, which are thin cords.

## Rules for all three

- They must read at game size. Look at the true-size copy first, and the enlarged one second.
- **No dark outline** round the object. Put the shadow inside. The light comes from the upper left.
- Each glints a little: two to four pixels in **one** cycled color run, scattered, at most 15% of the picture.
- Never put a game file, or a picture taken out of one, in the repository as an asset. Review sheets are fine.

## Colors

Use only these numbers. The rest change from area to area.

| | Shattered Lands | Wake of the Ravager |
| --- | --- | --- |
| Palette for checking | `GPLDATA.GFF`, `PAL ` 1 | `RESOURCE.GFF`, `PAL ` 1000 |
| Safe everywhere | 16-18, 20, 22-28, 30-79, 128-222 | 96, 100, 112-119, 127, 135, 142-143, 151, 153-159, 176-255 |
| Cycled green | 1-5 | 11-15 |
| Cycled violet | 6-10 | 6-10 |
| Cycled blue | 11-15 | 24-31 (also 1-5) |
| Cycled fire | 240-248 | 16-23 |

Choose Wake's colors by eye, not by nearest match. Yellow silk and bone need the most care there.

## Before you open the pull request

- [ ] Three pictures in both `sl` and `wr`, and each reads back through `icons.decode`.
- [ ] Each reads at game size on the inventory's own background in both games.
- [ ] No outline, no still color outside the safe lists, and the glint within its limits.
