# Documentation review (2026-12-24): the last before 2.22.0 and 0.3.0

Every page in both repositories was read in full by twelve reviewers, one for each group of pages, and every picture was opened. Two days
before, the pages had been tested as a player uses them ([the report](docs-review-2026-12-22.md)). About 75 pull requests
had merged since, so the question here was what those had made wrong or left out.

## Wrong, now right (the ones a player would notice)

- **A preserver's first spells**: "two 1st-level spells" was the rule for a 1st-level character, and nobody starts there. Shattered Lands gives
  four of 1st level and two of 2nd (another class with it: four of 1st); Wake of the Ravager gives ten (nine).
- **What Draj's guards carry**, written before their gear changed, and the carriers in 20 rows of the item tables.
- By starlight **no chance to hit is shown** for a shot; the page said one was.
- **The way through the Isles and Draj** after the talks were reshaped: what to say to Toma, the Druid and the pens' guards, the maze's
  experience when a survivor is dead, and what still works when somebody a quest needs is dead.
- **The area editor**: a map whose number the mod now uses is offered a free one when opened; the page sent the player to a text editor.
- **Dark Sun Recompiled**: from 0.3.0 the mod comes with the program, and its pages now start from that.
- Counts that had moved: quests in the Journal (72), magic weapons, the sequel's lost items (19), figures for the area editor (46).

## Missing, now written

The patch notes lacked twelve changes, the enemies' strongest spells and five fixes among them. New elsewhere: small finds in
chests and jars, uses for leftover items, the skimmer, the Petrified state, what the area editor writes to disk, and how a fire weapon's
last kill is counted (developer pages).

## Structure

- PLAYTESTING: over 250 lines of recipes for our own maps stood inside Walking, Talking and Memory edits. They have a heading of
  their own, "Testing a map of ours".
- The play logs' index: 114 rows stood in the wrong table.
- The documentation-review skill's list of pages is up to date.

## Pictures

About 50 were out of date, most because the party's weapons were redrawn on 2026-12-23. All of those are retaken. Five are new: Draj's market, the skimmer,
the Lantern of Continual Light, the Journal with the Isles' quests, and the area editor's lights and music (two pages in one).

## Checked by script

About 11,700 links and anchors; some 5,800 names, 800 addresses and 145 header offsets of the developer pages; 2,700 item entries of both
games; every person, find and saved flag of the 19 added maps; the Options table; 290 tools; 772 play logs.

## Left open

- Dark Sun Recompiled's install pictures 1, 3, 11 and 12 are of Windows and wait for the 0.3.0 download. Pictures 6 and 9 are ready for it.
- Faults seen while taking the pictures (weapon names that piled up in the weapon window, Wake's creation screen losing THAC0 and AGE at a
  kit's click, an hourglass left on a map after an arrival) are fixed in #1539, and the straight ground edges in #1537. Six pictures were
  retaken on the new ground, and the pages checked against #1536, #1539, #1541, #1543 and #1544.
- Read in part only: the figure catalogue in `reports/ravager-figure-redraws/`, and the older play logs (a sample).
- Not checked: Windows and macOS (read, not run), book pages, the player's guide's THAC0 and thief tables, and the developer pages' older
  addresses beyond the values the code names.

## The last look before the release (evening)

Travel time and waiting (#1559) and the crossing's three faults (#1563), read against every page that speaks of resting, the clock, PSP,
torches, fire rings and the party's move to Wake. The crossing's pages needed nothing. Mended for travel and waiting: a short wait and a
trip do bring PSP back (the game gives 1 for each 5 minutes of its clock, 227E5h); held torches don't burn down meanwhile; poison kills on
a long way, said in the player's guide too; the switch is in **Rules and characters**; the area editor's fire rings ask as the game's do.
`options.png` retaken with the new switch, `fire-ring-menu.png` new. Kalkin's third gem (#1560) had come first. The maze's false Matriarch
and Old Pilot stay man-sized in the size table: large, as the other doppelgangers are, would change weapon dice and holds in their fight.
