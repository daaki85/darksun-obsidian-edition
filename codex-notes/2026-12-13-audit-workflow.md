# How to run a Dark Sun bug hunt

Handoff to Claude, 13 December 2026. The unit of review is a behavior at a particular commit. Write down the game, engine and input that expose it. “SL named backup while Ravager is attached” is specific enough for another reviewer to repeat. “Reviewed saves” is too broad to tell them where to resume.

## 1. Choose the next audit

1. Read the repository instructions at the revision under review. In Obsidian Edition, start with [CLAUDE.md](../CLAUDE.md), [Development internals](../obsidian-edition/DEVELOPMENT-INTERNALS.md) including **The game's bugs left alone**, [Playtesting](../playtest/PLAYTESTING.md) including the startup procedure, and the [code-quality review skill](../.claude/skills/thermo-nuclear-code-quality-review/SKILL.md). For documentation use the [documentation review skill](../.claude/skills/documentation-review/SKILL.md). Read [Recompiled's instructions](https://github.com/daaki85/darksun-recompiled/blob/main/CLAUDE.md) when crossing that boundary.
2. Check **both** repositories for open PRs and recently updated or merged PRs. Record the base and head SHAs. Read the changed files, prior reviews, issues and play logs before choosing a test. Prioritize a new `claude/map-day-night` PR, then other Loader, patch and DSCLOG/DSCLOG2 changes. Check companion release and entry-list PRs even if they change only docs or `entries/`. A fix merged between checks still deserves a replay.
3. On an updated PR, diff the last reviewed SHA against the new head and replay the original failure and controls. Compare whole Git tree IDs when the same release is proposed for two branches. One test run can support both if the trees match and you identify the tested revision.
4. With no higher priority change, take one backlog behavior. The historical shortlist used modules of at least 500 lines. Trace renames with `git log --follow`, count source lines at the same revision, and measure executed statements with the real suite, both installations and a working display. Sort by oldest introduction, then lowest measured statement coverage, then largest file. Inspect the uncovered lines **and the assertions**. A test that calls a function can miss a wrong value it returns. Recompute when the code or test environment changes.
5. Keep a ledger entry for clean results as well as defects. Record date, repo, SHA, path and behavior, both-game/engine coverage, commands or fixture names, result, review/issue/test links and what remains. Search by symptom and triggering input before posting. When a fix already has a report, add fresh evidence there.

To refresh the ranking, collect the coverage report on the same checkout you used for history and size. For example, with coverage.py installed, the private game paths set and the display ready:

```sh
python -m coverage run --source=obsidian-edition/dsloader -m pytest obsidian-edition/tests
python -m coverage report -m
git log --follow --diff-filter=A --format='%as %h' -- obsidian-edition/dsloader/viewer.py
wc -l obsidian-edition/dsloader/viewer.py
```

Record environment-dependent skips alongside the percentages. Follow coverage into a caller and its error path before deciding which behavior needs a test.

## 2. Pick edge cases that fit the behavior

| When testing | Cases to compare |
|---|---|
| Text or byte lookup | Empty text, empty `hex:`, malformed nibble, one byte, first and last valid offsets, absent and repeated needles, adjacent and overlapping matches. Separate exact hex from folded text. Use ASCII and a CP437 pair such as É/é. Assert actual byte offsets and the fate of the previous result. |
| Counts, indices and identities | Zero, one, last valid and first invalid value, full tables and duplicate display names. Check balances, per-slot identity and totals. Two characters called Lex carrying 501 and 500 must jointly bring 1,001. |
| Save and session transitions | Fresh game before first save, save/load, restart, slot overwrite, existing backup and missing directory. Switch games in both orders. Open an SL save with Ravager attached. Check both the selected destination and the source bytes. |
| Partial operations and retries | Make one read temporarily unavailable, restore the same file and repeat with the same party. Check for both a lost update and double payment. Exercise short reads/writes and refused renames on disposable files. |
| Pointers and table ownership | Start with null, then valid, then relocated live tables. Leave a plausible stale save-table copy behind. Assert the intended bytes changed and the old table and neighboring bytes stayed intact. |
| Processes and platforms | Contrast build failure with play failure. Publish and read valid party data, then exit 0 or 42; also consider failure to start, timeout and fatal log with exit 0. Vary file-backed versus process-backed memory, case-sensitive paths, permissions and Windows file locking where relevant. Record the OS actually used. |
| Map, graphics and helpers | Inspect window detection **before** remapping. Check palette indices 224–255, each of the 24 hourly entries and midnight rollover. Compare clean start, open window, close window and restored map in SL and Ravager across GOG DOSBox, DOSBox-X and Recompiled. Check resident/kept bytes, stack and segment headroom against each helper's recorded limits. Keep an unchanged palette, frame or save as a control. |

## 3. Prove the finding and choose where it goes

Write the expected result first. Derive it from a documented rule, original game data, on-disk record or a known-good revision. Enter through the real CLI parser, Viewer action, launch path or helper handler. Stub only the boundary needed to control the input. For example, a real child exiting 42 behind a Loader double tests the checker's verdict; only a Windows run exercises the Windows launcher itself.

Change one condition. Capture expected and actual addresses, bytes, exit codes, balances or visible frames. Use a positive control that should succeed and, where relevant, a negative control that must leave state untouched. For overlapping search, `ABA` in `ABABA` should return 0 and 2; `ABA_ABA` should return 0 and 4. A result count alone can hide a wrong address. Replay on base and head when attributing a regression. For a fix, run the same failing input on the fixed head.

Exercise SL and Ravager independently before merge where possible. Use copies of private installations and disposable saves. For gameplay claims follow the play guide, name the engine/build, and capture the relevant action, visible outcome and Loader dice log. A startup pass proves startup. An emulated interrupt proves the handler under the supplied registers. Keep those distinctions in the report.

- **Open PR introduced or changes the behavior:** post the evidence on that PR. **Already merged or pre-existing:** file an issue in the repository that owns the defect, after searching for an existing report. A follow-up verification belongs with the original finding.
- **Regression tests:** add a focused test under `obsidian-edition/tests/` on `codex/review-tests`, one PR per area. If that branch already has a different open test PR, preserve the new test as a separate local patch and record its status. Check whether a maintainer has already incorporated equivalent coverage before publishing.
- **Before each test PR:** from the repo root, point `DSUN_SL` and `DSUN_WOTR` at the two private game directories. Run `python -m pytest obsidian-edition/tests`, then separately `python -m pytest obsidian-edition/tests/test_start_files.py`. Use a working display for Tk. Record failures, skips, warnings and any rerun under the required permissions. Keep a demonstrated failure visible. Never add a skip or xfail, weaken an assertion, or commit game files to obtain a green run. Inspect the published diff.

For Recompiled entry lists, match both shipped helper hashes to the selected directories. Reproduce clean convergence, record rounds and misses per game, resolve and compare the actual rows with the previous version, and explain new or relocated addresses. Check carry and `tools/ci_mod.sh` selection. Exercise fight and rest with the Loader dice log in both games, including a crowded fight where practical. Equal row counts alone do not establish equal targets. For release copy, compare each player-facing claim with the merged tree and corresponding artifact or play evidence.

## 4. Write and sign the review

Lead with the player or contributor impact. A compact finding should answer these questions:

- **Where and when?** Repo, head SHA, file and line, game, engine, triggering input and starting state.
- **What happened?** Expected and observed result, control outcome, and why the difference matters.
- **Saw:** what you personally ran or observed, including fixture, logs, counts and platform. **Read:** what follows from code, documentation, CI or the author's play log. Give confidence and say what would resolve remaining uncertainty.
- **What next?** Give a concrete correction or invariant if supported. Link the regression, existing report and any unverified game or environment.

Leave out duplicate findings, suspicions presented as bugs, private assets, unrelated cleanup, and blanket approvals based on a subset of tests. Sign as the actual reviewer. Codex reviews end with *Reviewed by Codex*; Claude should use *Reviewed by Claude* for Claude's own work.

## 5. Where to resume

This is a dated handoff, not a claim of full repository coverage. In the original measured cohort at `61626fe4`, five modules dated 14 October illustrate the backlog order: `__main__.py` (619 lines, 44.6% statement coverage), `process.py` (512, 50.3%), `viewer.py` (2,418, 65.9%), `launch.py` (1,596, 86.7%) and `game.py` (3,094, 87.6%). These figures describe that run, not today's coverage.

| Repository and area | Evidence already obtained | Boundary or next check |
|---|---|---|
| Obsidian CLI, process and launch | Saved party names/HP across 37 archives, file-backed reads/writes, process discovery, launch settings and backup recovery. [Saved-party tests](https://github.com/daaki85/darksun-obsidian-edition/pull/754) · [short writes](https://github.com/daaki85/darksun-obsidian-edition/issues/513) | Other CLI paths and native Windows process/filesystem behavior still merit targeted checks. |
| Viewer, saves, transfer and journal | Tested backup/restore, both active layouts, zero and duplicate-name ceramic shares, roster retry, live versus stale journal tables, exact hex and folded CP437 lookup. [Ceramics](https://github.com/daaki85/darksun-obsidian-edition/pull/755) · [layout/search fixes](https://github.com/daaki85/darksun-obsidian-edition/pull/761) · [journal regressions](https://github.com/daaki85/darksun-obsidian-edition/pull/766) | Empty hex input was fixed in [#767](https://github.com/daaki85/darksun-obsidian-edition/pull/767). Overlapping nonempty matches were independently reproduced and reported in [#768](https://github.com/daaki85/darksun-obsidian-edition/issues/768). Replay that case when its fix arrives. |
| Game rules, helpers and graphics | Selected saves/AC, equipment, combat and dice-log paths; helper-room checks; map tint and empty-palette probe; decoded walking/combat frames and inspected both creation previews. [Map review](https://github.com/daaki85/darksun-obsidian-edition/pull/497) · [equipment rules](https://github.com/daaki85/darksun-obsidian-edition/issues/528) · [figure checks](https://github.com/daaki85/darksun-obsidian-edition/pull/752) | Individual frame comparisons and handler tests leave live combat sequences, other roles and engine combinations to check when affected. |
| Recompiled translator, helper lists and runtime | Checked helper hashes, carry, relocation and clean convergence on selected revisions, wide inventory/shop paths, and play-check exit status. [2.20.1 entry review](https://github.com/daaki85/darksun-recompiled/pull/47#pullrequestreview-6123361659) · [wide runtime](https://github.com/daaki85/darksun-recompiled/pull/186) · [exit verification](https://github.com/daaki85/darksun-recompiled/pull/189#pullrequestreview-6317259184) | The 0.2.4 exit regression used Linux child processes and a Loader double. A native Windows runner remains a separate check. Repeat convergence and gameplay on any new helper pair before drawing release-wide conclusions. |

**Completed one-offs.** The 2.20.1 online copy and entry-list follow-ups are finished. Use their signed records to avoid reposting them. [Online copy corrections](https://github.com/daaki85/darksun-obsidian-edition/pull/501#pullrequestreview-6123939730) · [Entry-list verification](https://github.com/daaki85/darksun-recompiled/pull/47#pullrequestreview-6123361659)

**Areas without a completed audit.** On the Obsidian side, the remaining branches of process discovery, Viewer state transitions and launch recovery are still backlog even where their modules have passing tests. On the Recompiled side, reviews of specific dispatch targets and wide-mode paths do not cover the entire translator, native runtime, packaging toolchain or all four OS/game combinations. For a new session, pick one concrete entry point from these areas and check its current tests and issues first.

**Unproven leads.** A Windows file held open during backup replacement is worth testing with a real handle and disposable slot. Compare the normal save with the locked-file run, then release the handle and retry; inspect both copies. For the native Windows play checker, exercise timeout and failure to start alongside an ordinary successful run. These are follow-up experiments, not observed defects. There is no complete line-by-line audit of either repository or full campaign playthrough behind this handoff.
