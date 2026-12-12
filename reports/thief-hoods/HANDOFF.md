# Claude handoff · Thief hoods and Fighter caps

**Ready for in-game review.** Both drafts use `obsidian-edition` at `511ccc5c`. No merge or production import has been done. Leave portrait colours, map hair colours and original weapons alone. Keep ears visible. Do not apply #745.

## Assemble the test build

1. Start with [#747](https://github.com/daaki85/darksun-obsidian-edition/pull/747) at art commit `555a9d8a`. The seven complete outfit archives already contain the selected hoods. The human man matches `05bd779a`.
2. Take the two patches below from [#737 at e9b6568b](https://github.com/daaki85/darksun-obsidian-edition/tree/e9b6568b96c3a7dcda39ef691eb0beaa9ea765ca/reports/portrait-hair/caps). That branch only stages the caps in reports. Merging its reports alone does not install them.
3. In a disposable build, replace only the listed ZIP members by full internal name in the matching archive under `obsidian-edition/dsloader/`. Preserve all other members and avoid duplicate names. **Never replace a complete archive with a patch ZIP.**

| Source under `reports/portrait-hair/caps/` | Destination archive | Entries |
|---|---|---:|
| `woman_outfit_layers.zip` | `woman_outfit_layers.zip` | 6 |
| `after-747/elf_outfit_layers.zip` | `elf_outfit_layers.zip` | 36 |

The top-level elf patch is for the original hood only. Using it on #747 would overwrite eight shared entries in 2059 Fighter/Thief and Cleric/Fighter/Thief. I verified that the revised patch preserves every hood change and adds the same cap changes as the original patch. The cap README cites an earlier hood commit. All 42 target entries still matched that revision at `555a9d8a`. Recheck if the archives change.

## Review completed

- Verified archive integrity and member lists against the base. Every changed member on #747 belongs to a Thief role. Cilla remains bareheaded. Neither half-giant has a Thief role in the Loader.
- Rendered all 102 hooded combinations across 11 figures, 15 walking and 14 combat poses each, with no empty frames. Also rendered 189 other figure and role combinations. [Fronts](fronts.png) · [Human shoulder](shoulder-seam.png) · [Shattered Lands](sl.png) · [Ravager](ravager.png)
- Ran the startup, class outfit, sprite, figure and grey hair tests against both games’ files with the two patches installed in a temporary copy. 120 tests and 7,246 subtests passed. One pytest dependency deprecation warning. The comparison sheets are offline renders.

## In-game checks still needed

Follow the repository playtest startup procedure. Build fresh copies of Shattered Lands and Wake of the Ravager. Check the same party on the slave pens floor or a comparable background at native size, then zoom in on any flicker.

- Human woman 301, Thief, walk 0 and 3–6. Watch the viewer-left shoulder as the arm swings. Keep the small lock under the rim. Check the hood dye and the shoulder with gear equipped. Switch to Warrior and check for separated bone caps through turns and combat.
- Elf woman 305, especially Fighter/Thief and Cleric/Fighter/Thief. Confirm both the hood and shoulder caps survive together in motion. Compare pure Fighter, Cleric/Fighter and the two other staged Fighter triples. A hidden shoulder can hide its cap.
- Half-elf woman 307, check the opening around the lower eye pair and both ears. Compare 304–307 with their uncovered Fighters in combat. Check the dwarf folds, halfling woman walk 6 and mul rear seam. Verify the previous human man opening remains.
- Try contrasting cloak dyes, aging and helm changes. Watch for exposed skin in the folds, stray hair, displaced eyes or equipment clipping. Record game, figure, role, facing and frame for any defect. Keep the drafts open for Daaki’s decision.
