# Documentation review (2026-12-22): the docs tested

Daaki asked for a very thorough review. The day before, every page had been read in full, so this one tested the
pages instead: the install steps were followed as a new player, facts were checked against the code, the games' data
and the books, every feature was looked for in the manual, 100 players' questions were put to it, and three readers
who knew nothing of the project read it cold. The Grey Isles pages, the area editor's pages and the pictures wait
for Acts 2 to 4.

## How much was checked

| Part | Checked | Found |
|---|---|---|
| Facts, both projects | about 1,000 table cells and 1,750 names, paths and values in the developer pages by script; the rest of each page read against its source | about 80 wrong statements, corrected but for those under "Left open" |
| Install steps | mod 2.21.7 and Recompiled 0.2.7 on Linux, both games, plain and with the mod | they run, but not by the written steps alone |
| Features | 179 listed from the code | 170 explained; the gaps are filled now |
| Players' questions | 100, through the manual's own search | 66 answered quickly, 20 slowly, 8 in part, 6 not at all |

## Wrong, now right (the ones a player would notice)

- Saving throws: Cloudkill, Chaos and Scare; and someone Paralyzed, not only Out Cold, takes the most a spell can do.
- Weapon limits: thieves can't use javelins; druids can't use two-handed swords; preservers and psionicists can use
  darts; the double spear and trikal are gladiators' alone.
- With two weapons the right hand swings first, not the left.
- Mass Domination takes up to five creatures (read in the code; not seen in play). It had been listed as a fault of
  the game's.
- Stoneskin and Mirror Image give a charge every 2 and every 3 caster levels, not every level.
- Where Fermin is, how many lost items there are, Xarax's brewing time and Heat Exhaustion, in Wake of the Ravager.
- A new character's level in the sequel: 6th or 7th, never 8th.
- Dark Sun Recompiled: unzip it inside the mod's folder. Beside it, its own window doesn't find the mod.
- Recompiled's Linux text told of an AppImage and built-in tools that 0.2.7 doesn't have; it now says from 0.3.0.
- Games unpacked with `innoextract` need their starting files copied, or they quit at once.

## Missing, now written

- The game's difficulty setting, in no page before: what each of its four steps does.
- Falling, dying and raising the dead; leaving a fight; who gets XP; the level characters start at.
- **Common questions** in the player's guide, and every reason a thief can't hide.
- Linux steps in order, and a plain warning wherever the mod recommends Recompiled that it is an alpha.
- About 25 dice log lines, and what a contributor needs to install to build and test.

## The search

Of 199 short searches 41 found nothing; now 2. Of 100 questions typed as whole sentences 41 found nothing; now none. On
24 fresh searches, written so as not to fit the change, 7 found nothing before and none now. It knows
36 players' words (quicksave, hotkeys, revive, identify). About 20 searches got slightly worse.

## Left open

Unclear or too long, and a change to how the pages are organised. Daaki chose 1 and 2 the same day, and they are done
(`ENGINES.md`, `RECOMPILED.md`, the weapon tables, and 6's test of the class weapon lists); the rest stands:

1. README: DOSBox detail (about 140 lines) stands before anything about playing. Move it, and the wide view's detail,
   to pages of their own.
2. The multiclass and magic weapons by class tables are walls of text in the middle of guides. Move the weapon tables to
   the item pages, and keep each class's full weapon list in one place: it stands in four, and they had drifted apart.
3. Shared facts kept twice: item places (RAVAGER and ITEMS-RAVAGER), the build steps (four times in Recompiled's guide).
4. HOW-THE-GAME-WORKS mixes the original game's rules with the mod's; the powers' table could be a page of its own.
5. PLAYTESTING is about 23,000 words; its area editor recipes could be a page.
6. Tests to stop the drift: class weapon lists against the item data, dice log lines against the code, item facts against
   the games.

Likely code bugs, given to the code audit: Recompiled's picker and the mod's folder name; the Options tab showing DOSBox-X
as chosen when Recompiled will start; the sequel's saves from GOG's shortcut, which the Loader doesn't see; the Great Axe +3
and earth clerics (GAME-BUGS and the player's guide are right only once it is fixed); a bare error on Linux with no
DOSBox-X; five in the sequel's spells, difficulty and creation; four creature sizes that differ from *Terrors Beyond Tyr*.

At the 0.3.0 release: take out Recompiled's text on 0.2.7's Linux download, and add its clicks on the outer map in a fight
to the mod's README.

## Not verified

- **Windows**: its steps were read, not run. One thing needs a look at a real install: whether GOG puts `DARKSAVE.GFF` and
  `CHARSAVE.GFF` in the game folder. If they are only in `cloud_saves`, a fresh install wouldn't start on Recompiled.
- macOS, Steam and original disc files; GOG's DOSBox.
- Mass Domination on several creatures, starting levels, XP shares and Raise Dead come from the code, not a play. Leaving a
  fight was played.
- Most prose of the developer pages beyond names, values and links; the sequel's feature table was checked against the
  patches and tests, not each routine; outfit descriptions; the places marked *(story)*.
