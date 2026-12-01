# Follow-up audit of upgrades, save recovery and the player manual

1 December 2026. Reviewed the 2.20.1 Windows release ZIP and the audit branch at `b443ed5d`. The [first report](repository-audit-2026-12-01.md) records the repository-wide inventory and earlier fixes. This pass follows a player’s files through an upgrade and tests what the Loader can recover afterward.

The updated migration checklist preserved all seven ordinary player files in the rehearsal. Three issues merit fixes before the next release. An interrupted sequel conversion can destroy an earlier recovery copy, a reopened Loader can hide a sequel quest whose progress was saved correctly, and 128 links in the rendered patch notes lead to paths missing from the Pages deployment layout.

## Findings and suggested fixes

### 1. High — An interrupted sequel conversion can destroy an existing recovery copy

The converter copies the current file directly over its previous `.42H` or `.48H` backup. Only the subsequent write to the active game file uses atomic replacement. In a temporary installation I started with a readable save and a complete `SAVE01.SAV.42H`, then simulated disk exhaustion after 16 bytes of the backup copy. Conversion raised an error. The active save retained its checksum, but the recovery copy was now 16 bytes long. A player who kept that copy from an earlier conversion could lose a different point in their game. See `obsidian-edition/dsloader/ravager.py:2499` and `:2515`, and the promised recovery procedure in `obsidian-edition/RAVAGER.md:30`.

**Fix.** Write the original bytes already in memory to the backup using the project’s atomic writer. Replace the active save only after the backup succeeds. Test widening and narrowing with distinct old-backup and active-file contents. Interrupt the backup and check both originals byte for byte. On retry, verify that the backup contains the pre-conversion file and the active file has the requested sheet size.

### 2. Medium — Reopening the Loader can hide a saved sequel quest

I read the repository’s `ravager-arslan` save using the sequel layout. It showed **Arslan’s errand** open. I saved that quest snapshot at journal head zero, restored the default Shattered Lands layout to represent a fresh Loader, and passed the same file through the Viewer’s offline reading path with an empty journal. The Viewer’s reading method accepted the snapshot and returned its “as the Loader last read them” note. The listing method then returned zero open and zero finished quests. The game save and snapshot still held the progress.

The snapshot stores a journal head, flags and numbers. It has no game identifier. The journal-head check establishes a matching history, while the quest definitions come from whichever game layout the process currently has. Sources include `obsidian-edition/dsloader/quests.py:378` and `:429`, `viewer.py:1866`, `ravlog.py:576`, and `ravquests.py:33`.

**Fix.** Store the originating game in each new snapshot and choose that game’s quest table when drawing offline rows. Pass this choice explicitly so opening the Journal leaves any live game layout alone. For an older snapshot whose game cannot be determined, use journal evidence and explain the limitation. Test a cold reopen for each game, a switch between games, and the existing journal-head mismatch case.

### 3. Medium — 128 patch-note links target paths absent from the Pages artifact

I parsed actual anchor elements from `patch-notes.html` and resolved same-site URLs against the directory tree created by the Pages workflow. Of 136 same-site links, **128 occurrences, covering 113 distinct URLs**, target missing paths. For example, the combat-log link targets `features.html#the-combat-log-in-the-game` at the site root. The build publishes that file under `obsidian-edition/manual/`. The root index redirects visitors who open the index itself. It provides no file at `features.html`. Prefixing the missing paths with `obsidian-edition/manual/` resolved every affected file and every referenced fragment. The proxy denied direct access to the Pages host, so this finding concerns the deployment artifact. Sources include `PATCH-NOTES.md:17`, `:28`, `.github/workflows/pages.yml:46` and `index.html:6`.

**Fix.** Correct the authored URLs and the generator’s navigation links, then rebuild the HTML. Add a package-level link check that resolves same-site URLs against the published layout and verifies the fragment IDs. Check the standalone release HTML as well, since players can open it outside the site.

### 4. Medium — The upgrade checklist leaves damaged-settings recovery files behind

The Loader can preserve an unreadable configuration as `settings.json.bad`, `settings.json.bad-2` and later numbered copies. In the migration rehearsal, an existing `settings.json.bad-2` remained solely in the old installation after I followed the branch checklist. The active settings and both games’ saves transferred successfully. Deleting the old installation at that point would discard the settings a player might still want to repair. See `obsidian-edition/README.md:677` and `:718`, and `obsidian-edition/dsloader/launch.py:318`.

**Fix.** Add one conditional instruction to Updating. If the old folder contains `settings.json.bad` or numbered copies, keep them until the player has recovered or deliberately discarded the old options. Include a numbered backup in the Windows migration acceptance test.

## Upgrade rehearsal with the published ZIP

I downloaded the 28,898,768-byte tagged Windows asset. Its SHA-256 was `ed832df545ab293ae4bdeb12835eca1f8c383c7a426319064a6d21da0dd2e691`. All 1,044 ZIP entries passed CRC verification. The archive contained the Windows launcher and bundled DOSBox-X executable, licence and source notice. The README **inside the published ZIP** still omits the sequel named-save folder. Players downloading that release will see the old instructions. [Release asset](https://github.com/daaki85/darksun-obsidian-edition/releases/download/v2.20.1/Dark-Sun-Shattered-Lands-Obsidian-Edition-2.20.1.zip)

I used the extracted release as the old installation and a clean archive of the branch as the upgrade destination. I copied the four items named in the branch checklist. All seven fixture files retained their SHA-256 hashes: the settings file, a named save and a replaced-slot backup for each game, the journal and its quest snapshot. Running the **destination’s** Python package in a separate interpreter read window scale 2, recovered both entries of the journal chain and read the snapshot at head 2. Restoring the migrated replaced-slot backups to page two, slot three returned **PENS** and **AFTER AMBUSH**. Both names were readable from the destination slots.

This exercised the released archive and the Loader’s data paths on Linux. Native Windows extraction, the batch launcher, the bundled executable and loading the two migrated slots in Windows remain unchecked. The earlier live DOSBox tests loaded both games’ saves on Linux.

## Documentation review

| Review area | Follow-up result |
|---|---|
| Redundancy | Keep the migration file list in Updating. Use a release-page notice to reach players reading the older ZIP. |
| Irrelevancy | The numbered settings copies matter specifically to players recovering damaged options. A conditional sentence keeps the normal upgrade short. |
| Bloat | The migration procedure needs one extra exception. The rehearsal found no need for a separate recovery chapter. |
| Inconsistency | The tagged README omits the sequel folder that the branch now lists. The offline quest display also conflicts with the guide’s assurance that it shows the last reading. |
| Clarity and organisation | Put the recovery-file instruction before deletion of the old folder, where it can still prevent loss. |
| Patch notes | The generated HTML contains 128 links to missing artifact paths. Correct both the authored targets and generated navigation. |
| Loader | Both migrated replaced-slot saves restored through the destination package. The offline quest listing lost Arslan’s errand under the default layout. |
| Other documentation | The Pages workflow establishes the published directory structure. It provides a concrete test target for both web and release documentation. |
| Missing | The migration list omits damaged-settings recovery copies. The snapshot format omits the game needed to interpret its flags. |
| Screenshots | The sequel save-window picture shows two quick saves at 00:41 and 00:42, the later entry highlighted, four manual page buttons and a grey QUICK button. These visible details match the caption in `obsidian-edition/RAVAGER.md:124`. |
| Tables | The sequel quest table has 43 distinct entries, six with conditions for appearing open. The quest tests checked reward sites and conditions against the installed sequel scripts. Kalzith’s six scroll prices also match the two-each progression of 3,000, 6,000 and 9,000 in `obsidian-edition/PEOPLE.md:42` and `dsloader/kalzith.py:63`. |
| Features | The guide’s count of six openable sequel quests is correct. Its description of all six as errands “someone asks for” is too narrow. The Kalak statue entry opens when a medallion turns up in a bookcase. Change the description to “six can appear while still in progress.” See `obsidian-edition/RAVAGER.md:256` and `dsloader/ravquests.py:41`. |

**What is missing, and where does it belong?** Add the recovery-file exception to Updating, a correction for current downloaders to the release page, and the game identity to saved quest readings. The save-page caption and the verified quest and price counts can stay where players already find them.

## Remaining verification

- **Linux process integration.** With both games’ data and a working X display, the targeted suite ran 101 tests. 98 passed and three skipped. Each skip reported a read-only `/proc/<child>/mem`. They cover access after process exit, an empty read after exit, and the Viewer disconnecting from a reconnected process. Run these unchanged on a Linux host that permits access to the test’s own child. Two additional Kalzith scroll tests passed.
- **Native platforms.** On Windows, perform the same migration with the release ZIP, launch the new Loader through its batch file, load each migrated save in game, and compare journal history before retiring the old installation. macOS gameplay also remains unverified.
- **Hosted manual.** The release download returned HTTP 200. The proxy rejected the connection to the Pages host. After repairing the artifact paths, check at least one deployed deep link and its fragment from the release notes.

The follow-up changes only this report. The suggested fixes above remain open.
