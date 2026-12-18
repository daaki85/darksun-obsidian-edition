# Obsidian Edition mod work

Use `daaki85/darksun-obsidian-edition` for Obsidian Edition mod work, including Wake of the Ravager proposals, comparison images, and playtest reports. The mod's development branch is `obsidian-edition`. Base task branches on `origin/obsidian-edition` and target `obsidian-edition` when opening pull requests. The `main` branch receives releases.

Branches are deleted by the **Branch cleanup** workflow (`.github/workflows/branch-cleanup.yml`): a branch whose pull request is merged (at once), closed unmerged (after two days), or whose tip is already in `obsidian-edition` or `main` (after three days). A branch with an open pull request, or named in the workflow's `KEEP_BRANCHES`, is never touched; one with no pull request and commits of its own is left for the owner. So open a pull request for any branch that should be kept or reviewed, put review pictures on that pull request's branch rather than a branch of their own, and start a new branch instead of pushing to one whose pull request has merged.

Follow the repository's [development and playtest instructions](CLAUDE.md).

## Grey Isles encounters

Use the owner's private Dark Sun library as reference only. For every NPC, creature
and test foe record the AD&D edition, book, page, conversion and missing abilities
in the layout's report and PR. Follow [the creature ledger](reports/grey-isles-stats/README.md)
for models, numbers appearing, treasure and the pakubrazi exception. Prefer an
Athasian entry. Explain any core fallback. Never tune stats to the party. If a
source is unavailable, report that on the PR and stop before supplying numbers.
Publish no book files or extended extracts.
