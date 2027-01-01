# The manual's rules, one by one

For a review of the manual that checks every rule on its pages, so that none is left out.

`list_rules.py` writes a list for each page: every table row, point and paragraph, with its number (KITS-12), its line
in the `.md` file, its headings and its text. A table row names its columns.

    python3 list_rules.py PATH/TO/darksun-obsidian-edition OUT_FOLDER [PAGE ...]

The lists in `lists/` are made from the commit named in `lists/COMMIT.txt`. They are tab-separated text in UTF-8.

## Filling in a list

Copy the list to `answers/` under the same name and fill in the empty columns:

| Column | What goes in it |
|---|---|
| who | The classes, kits, races and combinations that have it, by the code |
| from level | The first level, and the class whose level counts |
| up to | The level where it stops growing, or "never" |
| game | SL, Wake or both, and the numbers where they differ |
| view | Where the player sees or does it: 4:3, wide, or both. Only for a statement that sends the player somewhere |
| gain or cost | Gain, cost or neither, compared with the same class without the kit |
| proof (file:line) | The line of code, the record in the game's data, or "seen in the game" |
| verdict | `right`, `wrong`, `misleading`, `incomplete`, `not checked` or `-` (no rule in it) |
| finding | The finding's number in the issue, if it has one |

- Leave a column empty where its question doesn't fit the statement.
- A table of plain numbers that was checked as a whole gets its answers on its first row, and "see KITS-40" in the
  verdict of the others.
- One line can hold two rules. Answer for both, and give the verdict of the worse one.
- Commit after each page, so that the work isn't lost.

## Known since the prompt was written

These are being changed too, so leave them out of the findings. The prompt's own list still holds.

- **Flesh Armor for psionicists**: the rule "AC 10 minus psionicist level" goes, and the book's roll takes its place, on every page that tells of it.
