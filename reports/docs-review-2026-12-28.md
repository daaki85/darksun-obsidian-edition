# Documentation review, 28 December 2026

The ask: some of the newer passages read as if clarity and grace hadn't been a priority. So this review is about the prose: what a player reads in the
manual, the front pages and the notes of 3.0.2 and Recompiled's 0.3.2 alpha. One reader, on `claude/next-release` (mod `26eace9b0`, Recompiled `f9aedf1`),
branch `claude/clearer-docs` in both repositories.

**The fault that kept coming back**: strings of short sentences or clipped phrases with nothing between them to say how one follows from the
other. The style guide's limit of about 25 words had been met by cutting sentences up, not by saying the thing plainly. The other faults were
table cells holding whole paragraphs, commands used as definitions ("Earn experience points to gain levels"), and asides in brackets.

## What was done

1. **Newest sections**: Falling, dying and raising the dead; Night Vision and magical darkness; Mislead and Improved Haste; the preserver in armour;
   birthdays; the lines on the Babau and the Blue Slaad; the dice log's lines on bleeding; both drafts of release notes.
2. **ENGINES.md** is written anew. It read as developer notes. Memory addresses are gone from it.
3. **WEAPON-SPECS.md**: every part but the tables that tests read. The table of who picks what has short cells.
4. **README.md**, Where your saves are: one cell of the table had more than 100 words. It is now a short table and the rules after it.
5. **PLAYER-GUIDE.md**: glossary, free attacks, fast-talking, acid, and what each psionic power does, in whole sentences.
6. **PLAYING-WITH-THE-MOD.md**: day and night, travel, damaged saves, the controller, the Isles and Draj. **KITS.md**: the kits that rule out classes, past
   13th level. **OUTFITS.md**: the humans and the pictures' credits. **CHARACTERS.md**: ages, Haste.
7. **Recompiled's PLAYING.md**: While you play was one list with an item of more than 500 words. It has five headed parts now. Also the first build, saves that fail,
   and bringing files over from an older mod.
8. **Developer pages**: the new section on keys in DEVELOPMENT-SCREENS.md.

## Checks

- **Style guide's items for docs**: 1 (short sentences), 3 (the point first), 9 (no "X says so"), 11 (spelling, British), 12 (no filler), 13 (only what can be
  backed) and 14 (read aloud), on each new passage.
- **Facts**: the rules on bleeding, Raise Dead, Night Vision, Mislead and the feyrs were read against the code and the play logs. The rest keeps the old text's
  facts. Nothing was played for this review.
- **Links, tables, the pages as made**: the tests that read the pages, with both games' files.
- **Length**: the ten rewritten player pages went from 56,176 to about 55,300 words. Falling, dying and raising the dead grew from 291 to 318. The guidelines
  in `tools/manual_guidelines.txt` follow the rewritten sections.

## Left

- Not opened again: the pictures. None of the passages changed what a picture shows.
- Read but left: ITEMS, PEOPLE, RAVAGER, RECOMPILED, FEATURES (two lines changed), FIRST-EVENING and LOADER read well enough.
- Not read in full: Recompiled's SHATTERED-LANDS-WIDE.md and the playtest guides, which only developers use.
- PATCH-NOTES.md is dense by its form, a line for each change with the old behaviour in brackets. Making it easy to read means another form.
- MAGIC's Other high spells in Wake is 128 words over its guideline since the new spells came. It is a list, and each entry is needed.

## Second pass: the text of 3.0.1, and one home for the new spells

Asked for the same day: "Check the 3.1 sections too", read as everything that 3.0.1 and Recompiled 0.3.1 wrote or rewrote. Then: "I think all the new spells
can also be reorganized into one section in the manual".

**Read well, little or nothing changed:** FIRST-EVENING, RAVAGER, RECOMPILED, KITS, CHARACTERS, PEOPLE, WEAPON-SPECS, OUTFITS, Recompiled's PLAYING.

**Rewritten:**

- **FEATURES.md**: every entry is a sentence that tells what the thing is, not a command. An entry holds for both games unless it names one, which the
  introduction says once. "Both games." no longer ends every line. `tests/test_manual.py` keeps the new rule.
- **MAGIC.md**: the two tables of cleric spells, in whole sentences. The new section [The mod's new spells](../obsidian-edition/MAGIC.md#the-mods-new-spells)
  has all 26 in one table, with who learns each, at what level and in which game. Below it stand what each does and how to learn it. The passages that were
  spread over the page are gone from their old places. The lists by class and level stay whole.
- **PLAYING-WITH-THE-MOD.md, PLAYER-GUIDE.md, README.md, LOADER.md, ITEMS, DICE-LOG.md, GAME-BUGS.md, PATCH-NOTES.md**: the clipped or crowded lines.
- **CHANGELOG.md** of both repositories: the longest entries of 3.0.1, a doubled heading, and one entry that stood twice in Recompiled's.

**A wrong fact mended:** KITS.md gave a Healer Blade Barrier in Wake. With the new spells on, it is the air priests' there, as in Shattered Lands.

**Left:** the published release texts, which aren't edited. The long older entries of the changelog.
