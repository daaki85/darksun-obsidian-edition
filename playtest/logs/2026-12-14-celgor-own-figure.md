# 2026-12-14: Celgor's own figure and face

**Under test:** Codex's pictures for Celgor (pull request #854, round two: 15 walking frames, 12 fighting
frames, a portrait), imported by the Loader as pictures 3150/3151 and portrait 121 (celgor.py, celgorart.py),
shown only where the defiler is Celgor. Build: obsidian-edition `claude/celgor-own-figure`, DOSBox 0.74-3,
window 320x240, each game started with `start.sh` (the Loader's copies written anew).

**First, the idea by hand** (`pens-after-arena`, memory only, never saved): Kurzak's thing (253, picture
1781) given +18h = 2123 and +0Fh = FFFFh: nothing on screen until the inventory was opened and closed, then
slot 140 held 2123 and Kurzak was drawn as the arena Defiler. So a thing's picture can be changed at run
time, and it takes a redraw.

**The pens** (`selling-junk-user`, number 138 set to 5 in memory, never saved): with 138 at 0 Kalzith's thing
(30) kept 2123; set to 5, within a pass it read 3150 in slot 203 (the slot table said 3150) and the view was
drawn again by itself: Celgor in his grey mantle among the party. His Look box "Celgor LEVEL 10 HP 45/45 AC 3
THAC0 14"; his talk opened with the new portrait. Pictures: project files celgor-wins/own-figure/
(pens-before-after, pens-look, pens-talk).

**New games' opening shows** (`showrun` scripts: two clicks, the title skipped, boxes clicked, grabs every
0.3-1 s, `things.py` on pictures 2123/3150/3151):
- Show 1 and 2: Celgor died (Defiler is killed; acid saves failed twice, 20 each). His thing read 3150 from
  the first grab of the fight; after the fight the slot table held 3150 in one slot and 3151 in another, so
  the fighting picture was loaded too. The grabs show him striking and casting in his own frames
  (show-fight-frames.png). The dice log credits the rampager's acid to "Fireball" (the known slip of
  crediting acid to the last spell; not this change).
- Shows 3 and 4: Celgor won (Rampager is killed, the Announcer's line, his line at the gate with his own face), but
  his walk to the party was drawn in the stock figure: his thing remade by the script (25h) read 2123 to the
  end. By then the party's leader is on side 1 again, so `in_show` was false. Fixed: in the arena, 138 at 1
  (WON) or 3 (WALKING) counts too.
- Show 5 (after the fix): Celgor won; his thing read 3150 from the first grab after the Announcer's box, and
  he walked up from the foot of the view in his own figure (show-walk-to-party.png, show-his-line.png).
  Three wins in five shows (about four in five expected).
- Then the arena's waves (`topartyfight` steps, `arenawaves.sh`, DONE after 8): no thing of 2123 or 3150 seen
  in any of the waves' samples (every 5 s).

**Colours:** the figure's 14 colours outside the stock Defiler's read right in the arena's light and the pens'
(grey mantle, dark leggings, skin); the mantle's darkest shadows are near black, as Codex drew them.

Water: nothing new (no new area).
