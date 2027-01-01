# Obsidian Edition mod work

Use `daaki85/darksun-obsidian-edition` for Obsidian Edition mod work, including Wake of the Ravager proposals, comparison images, and playtest reports. The mod's development branch is `obsidian-edition`. Base task branches on `origin/obsidian-edition` and target `obsidian-edition` when opening pull requests. The `main` branch receives releases.

Follow the repository's [development and playtest instructions](CLAUDE.md).

## Branches

Open a pull request for task work and keep review logs on its branch. Start a new task branch after a merge. The shared `pr-assets` branch ([below](#pull-request-images)) is an exception to the task branch rules.

The **Branch cleanup** workflow (`.github/workflows/branch-cleanup.yml`) runs daily and after every push to `obsidian-edition` or `main`. It deletes a branch:

- once its pull request is merged, if nothing was pushed to it since,
- two days after its pull request is closed unmerged, if nothing was pushed to it since,
- three days after its last commit, when `obsidian-edition` or `main` already holds it.

It never touches a branch with an open pull request, a branch named `release`, `release-...` or `release/...`, or one in its `KEEP_BRANCHES`. A branch with no pull request and commits that no base holds is left for the owner.

## Writing game text

Any new or changed line a player reads in either game (talk, replies, narration, item notes,
messages, signs), for the Grey Isles or anything else, follows
[the writing style guide](obsidian-edition/grey-isles/WRITING-STYLE.md) and its checklist. Read the
guide in full before writing, run every line through all of the checklist's items (what the speaker
knows, reading it aloud, whether it is still true each time the game says it), and say in the pull
request which checks ran. Review whole scenes the way the guide's last section describes.

## Grey Isles plan

The Grey Isles plan (the build plan and each act's design) is kept in the owner's private repository
`daaki85/darksun-installation-files`, under `grey-isles/`, so the story stays unspoiled. Read it before any Grey Isles
work here, and when the work or one of the owner's decisions changes the plan, update it there by a pull request
into that repository's `main`. Never copy the plan into this public repository.

## Grey Isles encounters

Use the owner's private Dark Sun library as reference only. For every NPC, creature
and test foe record the AD&D edition, book, page, conversion and missing abilities
in the layout's report and PR. Follow [the creature ledger](reports/grey-isles-stats/README.md)
for models, numbers appearing, treasure and the pakubrazi exception. Prefer an
Athasian entry. Explain any core fallback. Never tune stats to the party. If a
source is unavailable, report that on the PR and stop before supplying numbers.
Publish no book files or extended extracts.

## Pull request images

Use the connected GitHub account `daaki85` for repository operations and uploads.
Try the integration first. Request browser sign-in only if the integration cannot
complete the operation and sign-in would resolve the blocker.

Use only review images suitable for public release. Keep private source files and book scans out of this repository.

1. For review screenshots and comparisons, reuse this repository's shared
   `pr-assets` branch. If missing, create it from `obsidian-edition` on the first upload.
   Keep review images off task and production branches. Never merge `pr-assets`
   or open a pull request for it.
2. Commit PNGs under `pr-<number>/` using descriptive filenames. With the
   GitHub integration, upload binary data as base64 blobs. Build on the latest
   asset branch tip, preserve existing files and retry concurrent updates
   from the new tip without force-pushing.
3. Fetch each file at the resulting commit and compare its bytes with the
   original. Embed verified images in the PR description with descriptive
   alt text. Preserve unrelated text and update existing comparisons in place.
   Replace the example SHA, number and filename below with the actual values.

   `![Before the fix](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/COMMIT_SHA/pr-123/before.png)`

4. Read back the PR and verify the links. Report any upload or
   rendering problems.
