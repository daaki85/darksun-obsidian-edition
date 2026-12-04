# Obsidian Edition repository audit

**1 December 2026 · 2.20.1 · commit `8a7764677a45304392053e6af14ea2d43256fce7`**

The first changes I would make are to the save paths, the upgrade instructions, and the Linux process-memory writer. A player can successfully restore a sequel save into a directory the emulator does not mount. A player following the upgrade checklist can leave behind the only copy of an older sequel save. On the other Linux memory backend, a partial write can look like success. Each has a small, independently testable fix.

The repository-wide checks covered **5,221 tracked paths**. The full Linux suite ran **3,539 tests** with both games’ data, NASM 2.16.01, Unicorn 2.1.4 and a working Tk display. **3,536 passed, three skipped, zero failed.** The project tests exercise the DOS helpers in an emulator, prepare both games from real data, build the manual and check the Loader UI. I used separate temporary fixtures for the failure cases below. The three skipped tests needed writable access to another process’s memory through Linux procfs, which the environment restricted. [Per-file coverage record](repository-audit-2026-12-01-coverage.csv)

## Findings in priority order

| Priority | Finding | First change |
|---|---|---|
| High | A sequel restore can succeed in a folder the emulator does not mount | Make save discovery, restore, quick saves and startup use the same game-specific directory rule |
| High | The update checklist omits the sequel’s named backups | Add the exact folder name and a verification step before deleting an old installation |
| High | The Linux process backend silently accepts a partial write | Complete the write or raise an error, and strengthen the regression tests on both backends |
| High | Starting a playtest can terminate a different session | Record the processes this session starts and restrict cleanup to them |
| Medium | The release notes promise that game files are never changed | Explain roster and save conversion alongside the download instructions |
| Medium | A failed quest snapshot destroys the last usable offline reading | Replace the snapshot atomically |
| Medium | Lowercase DOS save filenames disappear from the Loader’s slot selection on Linux | Resolve existing slot names case-insensitively |
| Medium | A malformed cache entry can make startup skip a missing output | Require an existing file and a valid stamp before accepting the record |
| Medium | Regenerating item icons creates files the documentation tests reject | Make the generator’s output set match the published icon set |
| Medium | The sequel guide understates manual slots, the release omits Linux setup, and the patch notes omit the arena trigger | Correct the canonical Markdown and rebuild the manual |
| Maintenance | One sprite function controls 513 lines of composition, and four playtest tools repeat the same symbol reader | Separate the rendering stages and give the tools one symbol-map implementation |

## Code audit

### 1. Save restore and game startup disagree about the sequel’s active folder

With a temporary sequel installation containing an empty `cloud_saves` folder, I restored the repository’s after-ambush fixture through `namedsaves.restore(..., wotr=True)`. Restore returned its save name and wrote `cloud_saves/SAVE01.SAV`. There was no slot file in the root. The generated sequel configuration mounted the root as C: and contained no cloud overlay. DOSBox-X also returns the supplied sequel configuration before reaching its Shattered Lands overlay code. The Loader can consequently display the restored save while the game sees an older or empty slot. The same folder preference affects named copies and quick-slot selection. This condition requires the subdirectory to exist.

**Fix and acceptance test.** Give the Loader one game-specific save-location rule. For the sequel’s current mount, resolve and write the root slots. If an overlay is intended, mount it and apply the same precedence to conversion, restores, backups and quick saves. Test both games with different saves in the same slot in root and overlay, then restore into an empty slot and verify the game-visible file. Sources: `obsidian-edition/dsloader/namedsaves.py:43`, `:172`, `:201`, `quicksave.py:103`, `ravager.py:2487`, `:2750`, `dosboxx.py:519`, `launch.py:1505`.

### 2. A partial Linux process write returns success

The Linux process writer checks whether the process died after a short write. When it is still alive, the method returns success. On an ordinary temporary file behind the same writer, a four-byte request with a one-byte system write returned normally and left `0A0000`; the expected contents were `0ABCD0`. This is the direct-process backend used for DOSBox. The rebuilt DOSBox-X file backend correctly completed the same request.

**Fix and acceptance test.** Reuse the existing positional-write loop at the direct-process boundary, preserving the useful process-ended error. Test a sequence of positive short writes, zero progress, and an error after partial progress. On the DOSBox-X test, remove the early return that accepts any `ProcessError` from a backend that makes progress on every call. I confirmed that test passes even when every write raises. Sources: `obsidian-edition/dsloader/process.py:245`, `:374`, `:459`, `dsloader/guestmem.py:70`, `obsidian-edition/tests/test_filememory.py:45`.

### 3. Playtest startup can interrupt unrelated work and conceal a failed start

The default startup cleanup finds Loaders by command line and kills every process named DOSBox available to the user. The recompiled load path independently kills matching Loaders. A separate issue appears when a virtual display already exists elsewhere: startup checks for any Xvfb process, even when the requested display is absent. Finally, piping startup through `tail` in `loadsave.sh` hides the startup exit status. These behaviours make concurrent tests unreliable and can interrupt another user session. I checked the scripts statically and did not invoke their cleanup against shared processes.

**Fix and acceptance test.** Store the launched emulator and logger PIDs under the run directory, verify their ownership on restart, and probe the selected display. Stop immediately when copying the save set, preparing the game or starting the emulator fails. Test with two private run directories, a missing fixture member and an unrelated display. The other session must survive, and a failed start must never reach the click sequence. Sources: `playtest/start.sh:6`, `:9`, `:10`, `playtest/loadsave.sh:10`, `:19`, `playtest/env.sh:15`, `CLAUDE.md:96`.

### 4. A failed snapshot removes the player’s offline quest reading

The quest writer opens the existing JSON file in truncate mode. I wrote a valid snapshot, simulated an I/O failure in the next serialization, and read the file through the public loader. The write returned false and the old snapshot was gone. Journal entries are separate. The lost data is the last quest reading the UI uses while the game is closed.

**Fix and acceptance test.** Serialize in memory and use the existing atomic-file writer. Preserve the boolean failure result and ensure the previous head and state remain readable after an injected failure. Sources: `obsidian-edition/dsloader/quests.py:429`, `:442`, `viewer.py:1895`, `gff.py:246`.

### 5. Slot discovery assumes uppercase filenames on case-sensitive filesystems

Both manual-save discovery and quick-save selection construct uppercase filenames and check them literally. In a Linux temporary fixture, a directory containing `savq01.sav` returned no newest quick save. A lower-case manual save is likewise skipped by the backup scan. This matters for copied DOS installations and for restores, where creating a second spelling of a filename makes the chosen slot ambiguous.

**Fix and acceptance test.** Use the project’s case-insensitive lookup for existing slots, prefer the exact spelling when both exist, and replace the resolved path for the active directory. Keep the root/overlay precedence explicit. Cover upper, lower, mixed and duplicate case, and confirm that a restore creates at most one slot in the destination. Sources: `obsidian-edition/dsloader/namedsaves.py:50`, `:114`, `:201`, `quicksave.py:103`, `:119`, `files.py:8`.

### 6. A cache hit is possible without an output file

Given a cache record with the right key but no stamp and an absent destination, `kept` returned `(True, None)`. Both the missing file and the missing field evaluate to the same value. A normal successful write records a real stamp. This is a recovery failure for structurally incomplete metadata, which the module explicitly promises to rebuild.

**Fix and acceptance test.** Require a non-null current stamp before equality can produce a cache hit. Check missing output, absent stamp, explicit null, and a valid stamp with a legitimate null build result. Sources: `obsidian-edition/dsloader/prepcache.py:17`, `:85`, `:132`, `:163`, `ravager.py:2676`.

### 7. Two concrete opportunities to simplify maintenance

- **Sprite drawing.** `armed` spans lines 1420–1932 of a 2,298-line module. It both establishes frame landmarks and decides pixel ownership for armour, robes, shields, sheaths and weapons. Some coordinates switch to a reversed canvas for fallen poses. Establish one frame geometry up front, then move armour and held-equipment composition into ordered stages with explicit inputs. Start with the largely self-contained head/landmark adjustments. Compare rendered pixels for bow, fallen, two-handed, shield and cloaked poses before moving the next stage. Preserve the draw order. Source: `obsidian-edition/dsloader/spritegear.py:1420`, `:1435`, `:1463`, `:1897`.
- **Playtest symbols.** Four separate 18-line functions compile the same DOS helper and parse the same NASM section. Their executable Python bodies match. A fifth tool already uses the tests’ more complete map reader. Move the reader to a repository development utility and make the four probes, the fifth tool and the tests consume it. Keep the running guest as a parameter so importing this utility does not attach to a game. Sources: `playtest/ravfirst.py:22`, `playtest/ravkits.py:49`, `playtest/ravspecs.py:19`, `playtest/ravtab.py:28`, `playtest/helpervars.py:10`, `obsidian-edition/tests/test_dsclog_room.py:28`.

The largest production Python modules were `dicelog.py` (5,179 lines), `game.py` (3,094), `ravlog.py` (2,804), `ravager.py` (2,768) and `viewer.py` (2,418). These are existing sizes. Size alone is insufficient evidence for a rewrite. The renderer and duplicated playtest parser above have identifiable boundaries and practical checks.

## Documentation review

### 1. Redundancy

The release note sends readers to the same changelog twice. Keep the closing navigation and the link to the previous release. The People page lists the champions’ gear in its table and immediately repeats much of it in the loot paragraph. Keep the unique rules about unspent ammunition and who can equip the drops. Sources: `release-notes/v2.20.1.md:27`, `:39`, `obsidian-edition/PEOPLE.md:142`, `:157`.

### 2. Irrelevancy

The dwarf’s implementation details already live in the contributor guide; the player table contains his visible gear. Keep those placements. Dated reports and playtest logs record decisions and observations, including superseded ones. I treated those claims as historical unless a current guide still directs a reader to act on them. No removal of the historical record is warranted by these findings. Sources: `obsidian-edition/PEOPLE.md:149`, `obsidian-edition/DEVELOPMENT-CONTENT.md:1416`, `playtest/PLAYTESTING.md:9`.

### 3. Bloat

On the 2,432-word People page, the paragraph immediately after the champions table covers initiative, ranged attacks, armour, loot, equipment restrictions and encounter eligibility. Keep the combat and loot exceptions in two short paragraphs, remove the repeated item names and move the final encounter condition next to the trigger. This is a targeted cut of several clauses on a page that also covers five other scenes. Source: `obsidian-edition/PEOPLE.md:132`, `:152`.

### 4. Inconsistency

The sequel guide describes **ten manual slots**. Both its implementation and the feature guide specify **four pages of ten**, with a separate QUICK page. Change the sentence to “Its forty manual slots, on four pages of ten, are copied into Named saves (Wake of the Ravager).” Keep the QUICK exclusion explicit. Sources: `obsidian-edition/RAVAGER.md:137`, `obsidian-edition/FEATURES.md:1223`, `:1237`, `obsidian-edition/dsloader/namedsaves.py:30`, `:112`.

The release requirements list Windows, yet this same release announces a Linux fix and the README documents Linux setup. Add a link to the Linux instructions. Describe macOS as unverified for gameplay. Sources: `release-notes/v2.20.1.md:17`, `:35`, `obsidian-edition/README.md:131`.

### 5. Clarity and reorganisation

Make the README’s Updating section the canonical migration checklist. Link it from the release note, with a short reminder to preserve both games’ named-save folders before removing the old installation. Put the sequel’s conversion warning at the first launch instruction and link to the existing recovery procedure. This gives players a clear action at the point where their files change. Sources: `obsidian-edition/README.md:677`, `release-notes/v2.20.1.md:5`, `obsidian-edition/RAVAGER.md:25`.

### 6. Patch notes

**Correct the guarantee about game files.** The 2.20.1 release says the games’ own files are never changed. Starting the sequel calls a routine that backs up and rewrites qualifying roster and save files in the installation. The Loader also updates qualifying stored sound preferences. Say which files are patched as copies, which player data is updated in place, where the backups are, and how to return to the original sequel. Carry the same distinction into the cumulative notes and contributor overview. Sources: `release-notes/v2.20.1.md:10`, `PATCH-NOTES.md:5`, `obsidian-edition/DEVELOPMENT.md:14`, `obsidian-edition/dsloader/launch.py:1438`, `ravager.py:2515`, `sfxvolume.py:81`, `obsidian-edition/RAVAGER.md:27`.

**Correct the champions’ trigger.** “Once Scar dies” includes killing him in the slave pens, which does not unlock the encounter. Say that the party kills Scar in the arena and returns on a later visit with new items enabled. Update the cumulative and release summaries, then regenerate the HTML. The seven champions and the dwarf’s loadout match the equipment definitions. Sources: `PATCH-NOTES.md:137`, `release-notes/v2.20.1.md:23`, `obsidian-edition/FEATURES.md:1022`, `obsidian-edition/dsloader/champions.py:41`, `:119`.

### 7. Loader

**The upgrade checklist leaves a potentially irreplaceable backup behind.** It tells players to keep `Named saves` and `Journal`. The sequel writes a sibling directory literally named `Named saves (Wake of the Ravager)`; its `Replaced -` files can outlive the slot they backed up. Add that exact name to Updating, the file inventory, and the current release instructions. Before removing the old folder, ask players to confirm both sets of backups in the new Loader. Sources: `obsidian-edition/README.md:683`, `:710`, `:721`, `release-notes/v2.20.1.md:5`, `obsidian-edition/dsloader/namedsaves.py:29`, `:190`, `viewer.py:921`.

The Loader’s documented window flags appear in the command help. The GUI tests ran on a private X display. The package check found the Windows start script, Python entry point and HTML manual. Preparing the patched data passed for both games, including switching back to Shattered Lands after the sequel. Windows installer execution and interactive DOS gameplay were outside the runtime verification.

### 8. Other documentation

The contributor entry page promises to describe every Loader module. Comparing all 177 Python module filenames against its module-map section found two absent names: `aoo.py` and `docoutfits.py`. The latter already has a usable explanation under Generated pages. Add a row linking to it and an attacks-of-opportunity row pointing to the rule, square overlay and move-count logic. The playtest tool index regenerated exactly from 236 tool headers. Sources: `obsidian-edition/DEVELOPMENT.md:3`, `:206`, `:416`, `obsidian-edition/dsloader/aoo.py:84`, `squares.py:164`, `playtest/tools_index.py:49`.

### 9. Missing

The materially missing instructions are how to preserve sequel backup history during upgrades and where Linux players should start. Existing detailed setup and save-conversion pages supply the underlying procedures. The release and update entry points need to expose them. The two missing module-map entries affect contributors. I found no missing manual page in the generated player set. Sources: `obsidian-edition/README.md:131`, `:677`, `obsidian-edition/RAVAGER.md:25`, `obsidian-edition/tests/test_manual.py:51`.

### 10. Screenshots

**The Kalzith caption assigns prices to the wrong items.** The screenshot shows two scrolls at 9,000 ceramic each. The 6,000 labels belong to equipment. Describe the visible scrolls as 9,000 each and keep the shop’s wider range in the adjoining text. The contemporary capture log independently identifies the two scrolls. Sources: `obsidian-edition/PEOPLE.md:37`, `obsidian-edition/docs/kalzith.png`, `playtest/logs/2026-11-29-docs-pictures-bracers.md:12`.

**The item-icon generator and the documentation tests disagree.** Following the contributor procedure with the Loader’s patched objects reproduced the pixels of all 295 published item icons. It also wrote `bracers-of-defense-ac-9.png`, `burning-arrows.png` and `great-axe.png`. None of those names is referenced by the four pages used by the no-unused-icons test. A contributor who follows the documented regeneration procedure therefore introduces a test failure. Give the generator a canonical set of published icon names and add a temporary-directory regeneration test for both the output names and pixels. Preserve the additional artwork as game assets where applicable. Sources: `obsidian-edition/DEVELOPMENT.md:211`, `obsidian-edition/dsloader/docicons.py:28`, `:142`, `obsidian-edition/tests/test_docicons.py:36`.

I decoded all 3,240 tracked PNG/GIF files and inspected contact sheets of the documentation screenshots and galleries. I compared the 381 creature figures, 295 published item icons and 23 outfit images against freshly generated output. All matched, including every frame of the generated outfit animation. For the remaining illustrations, thumbnail review and file integrity cannot establish whether every pose or UI state still matches a live game.

### 11. Tables

A shape check found 549 contiguous Markdown pipe tables and no row-width mismatch. More importantly, I regenerated the complete two-game creature catalogue from the installed game data and the mod’s rules. The resulting Markdown and all 381 PNG files matched. This checks the published creature rows, sizes, tangle rules and selected figures against the current generator. I separately checked the seven champion loadouts, the save-slot capacities and the Kalzith price evidence. The incorrect sequel slot count is in prose. Individual statistics in the remaining historical and hand-maintained tables were not all rederived. Sources: `obsidian-edition/dsloader/doccreatures.py:388`, `obsidian-edition/tests/test_doccreatures.py:68`, `obsidian-edition/PEOPLE.md:142`, `obsidian-edition/dsloader/champions.py:119`.

### 12. Features

The detailed feature entry gives the champions’ switch, arena trigger, one-time condition and Shattered Lands scope. The save feature page describes the four manual pages and QUICK, and the portrait tests verify the two unchanged symbols are excluded from the 176 character portraits. The errors arise when those details are summarized elsewhere. The generated manual’s 14 pages and the standalone patch-note HTML matched their Markdown. Sources: `obsidian-edition/FEATURES.md:1022`, `:1223`, `release-notes/v2.20.1.md:25`, `obsidian-edition/tests/test_ravportraits.py:208`, `obsidian-edition/tests/test_manual.py:42`, `obsidian-edition/tests/test_patchnotes.py:37`.

**Is anything missing?** Yes. Give players the sequel backup folder, the conversion warning and the Linux setup link at the point they download or update. Give contributors both missing module-map entries.

**Are items where readers would look for them?** The detailed feature, item, creature and contributor pages generally are. The migration checklist belongs in Updating, the conversion detail in the sequel guide, and the encounter trigger with the instructions for starting the bout. Link to these from the release summaries.

## Verification and coverage

| Surface | What was checked |
|---|---|
| Whole tracked tree | All 5,221 paths were inventoried at the stated commit. The companion CSV records the method for each path, including files given inventory-only coverage. |
| Source and automation | Parsed all 745 tracked Python sources, compared function structure, measured file and function sizes, checked shell syntax, inspected release/package workflows, and traced the runtime paths cited above. The tree includes 177 Loader modules, 240 Python test files and 78 prototype Python files. |
| DOS and game data | The full suite ran with both games’ installed data, the project-pinned assembler and Unicorn. It exercises the DOS helper builds, size limits, symbols, rules, save handling and start preparation. No private game data is included with this report. |
| Documentation | Scanned 631 Markdown and 16 HTML files, including 43 release notes, 466 playtest Markdown files, and 70 historical report Markdown files. Inspected player, contributor and release claims against source where identified above. The repository’s Markdown path/anchor tests and generated-manual checks passed. |
| Pictures and archives | Opened 3,240 PNG/GIF files; inspected documentation contact sheets and independently regenerated the figures described above. Checked CRCs of all 284 tracked ZIPs. Historical screenshots and ZIP contents were not individually certified against live gameplay. |
| Packaging and public links | Produced the repository’s pre-bundle release ZIP. All 1,040 archive entries passed CRC checks; the start script and manual were present, tests and game GFFs absent. The public latest-release and tagged patch-notes URLs returned HTTP 200. The environment’s proxy denied a check of the hosted manual. The local manual passed. |
| Limits | This was a repository-wide audit with file-level accounting and selective semantic verification. It does not establish correctness of every line, historical claim, external link, animated frame, gameplay route, or Windows/macOS interaction. No Windows release asset was published or launched. |

## Suggested fix sequence

1. Fix save location and case handling together. Test visible slots, preserved backups, root/overlay precedence and the QUICK page on both games. Update migration and conversion instructions in the same change.
2. Fix and test both memory backends. Keep process-ended diagnostics and separate the successful-short-write and zero-progress cases.
3. Scope playtest cleanup to owned processes, then make snapshot replacement and cache recovery resilient to partial failures.
4. Reconcile the icon generator with its tests. Apply the remaining documentation corrections at their Markdown sources and regenerate published pages.
5. Extract the shared playtest symbol reader and split sprite rendering in small, pixel-verified steps. These refactors can proceed independently of the player-facing fixes.

## Follow-up on the fixes

The audit and coverage CSV above describe the original commit. The follow-up branch implements the save-directory, filename, short-write, quest snapshot, cache and process-ownership changes. It also corrects the player and release documentation, regenerates the affected manual pages, and checks that the icon generator lists exactly the published icons.

The renderer now separates frame landmarks, worn equipment and carried equipment. A before-and-after comparison captured all 4,387 frames returned during 70 sprite tests. Every pixel matched. Five sequel playtest tools now use the same NASM symbol reader as the helper size tests.

A live Shattered Lands run displayed the restored PENS slot and loaded the party. A separate sequel regression restored into an occupied lowercase page-two slot and an empty page-four slot, with conflicting files under cloud_saves. It checked the mounted root, the replaced-save backup and QUICK slot selection. On a private sequel installation with a cloud_saves folder present, DOSBox showed the restored AFTER AMBUSH slot and loaded the party into Tyr. Windows and macOS gameplay remain unverified. [DOSBox playtest log](../playtest/logs/2026-12-01-named-save-restore.md)

After rebasing onto development commit `7376b2f0`, the Linux suite ran 3,546 tests with both games installed. 3,543 passed, three procfs-dependent tests skipped, and none failed. Regenerating the documentation icons with both games available produced exactly 295 files, each byte-identical to its published counterpart. Starting and stopping private playtest processes in separate directories left the other session and an unmanaged PID alone.
