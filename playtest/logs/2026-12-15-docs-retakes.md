# 2026-12-15: docs pictures retaken (Celgor's figure and face, the weapon window's art, the Options tab)

**Under test:** five docs pictures dated by #861 (Celgor's own figure 3150/3151 and face 121, by Codex), #797 (the
weapon specialty window's own art, only the specs a character can take) and the Options tab's new labels.
Build: branch claude/docs-review-2026-12-15 at bbb14b40 (DSCLOG.EXE as nasm builds it), DOSBox 0.74-3, Xvfb :55,
window 320x240, autosave and quick save off.

## celgor-wins.png

1. `start.sh`, then a show runner (title clicks, S, a `shot.sh` of every box with the dice log's last line, boxes
   clicked until "Step forward"). Untouched, Celgor won in 9 rounds this time (Rampager is killed in round 8): box 2
   the Announcer's "The rampager falls!...", box 3 Celgor's "Somehow I'm still breathing..." at the gate with his
   own face (portrait 121) and his grey-mantled figure walking up to the party. No memory edit.
2. The two 320x200 shots at 200%, side by side: 1280x400 RGB, as the old one.

## celgor-pens.png

3. `loadsave.sh selling-junk-user`, then **memory only** (never saved; autosave off): `gameflags.py n138=5 760=0 761=0
   762=0`. Within a pass creature 33 read Celgor and his thing was drawn in his own figure (grey mantle) in Kalzith's pen.
   `panel.sh hide`; the eye on him (his feet less 16 from memory, as openshop.sh finds Kalzith): his Look box "Celgor
   LEVEL 10, Quarterstaff, HP 45/45 AC 3, THAC0 14". Talk (163,86): his greeting ("So you survived the arena as
   well...") with his own face and the first menu (five lines, "How did you beat a rampager?" the 4th). Shot.
4. Key 4: "Luck, mostly. I'm both a trained gladiator and an Arcanist..."; the menu without that line. Shot.
5. The two at 200%, side by side: 1280x400 RGB, as the old one.

## weapon-of-choice.png

6. `kitbegin.sh` (the game's roster, a fighter kept in slot 1, VIEW CHARACTER). NEW in slot 2 (right click 112,52,
   NEW 158,57). **NEW now starts with nothing chosen**: the 2026-11-29 clicks (fighter off, thief) left a fighter, so:
   thief (250,69), P-KINESIS (250,106: a thief needs a discipline for DONE now), KITS (232,138), SWASHBUCK (240,114:
   kit 1; NO KIT is unmarked, no click), DONE (278,182).
7. PICK A PSIONIC POWER came first: four clicks at (122,62) (each takes the first power, the row closing up), a shot
   after each; after the fourth the weapon window: its crossed-swords art, three tiles alone (long sword, dagger,
   short sword), PICK A WEAPON OF CHOICE, the name, the counter 1.
8. `click.py 72 35 none` (no press): WEAPON OF CHOICE / LONG SWORD, the tile lit. `shot.sh`; the window is x 53-266,
   y 9-190: crop 216x184+52+8 at 200% (432x368, as the old), 106 colours, PNG8.

## creation-weapons.png

9. `kitbegin.sh` again (a fresh roster), NEW in slot 2, GLADIATOR (250,37), P-KINESIS (250,106), KITS, NO KIT, VIEW
   PSIONICS (240,138: the discipline list back, as the old picture has it), DONE. Four power clicks at (122,62), a shot
   after each, then the weapon window: all 22 tiles over the crossed swords, the counter 2. The pointer, left on a
   tile (SPECIALIZE IN PICK), moved to (298,190) without a click: PICK A WEAPON SPECIALTY, / the name. `shot.sh`,
   200%: 640x400, 112 colours, PNG8.

## options.png

10. The kit's game stopped by pid first (a window started on `:57` while it ran said "Connected to the game (process
    ...)": the Loader finds DOSBox by process, whatever the display; that window killed by pid at once). Then the
    recipe: `git archive HEAD:obsidian-edition` into /opt/obsidian-edition, the stub `dosbox-x/dosbox-x` (2025.12.01),
    settings.json's `options_open` naming all ten sections, HOME a scratch folder, Xvfb `:57` 1400x4200, `python3.12
    -m dsloader view`, the window 1320x4100 at 0,0, Options at (1116,132).
11. Crop x 608-1314 from y 116 to 10 rows under Restore defaults, as the old: **706x3336** (was 706x3282: the three
    new labels wrap to more lines), 256 colours. Seen in it: "Kalzith, a defiler slave ... or Celgor if he wins the
    arena's opening show", "The chance to hit under the pointer: ... the attacks of opportunity the walk draws float
    over the member whose turn it is", New content's "... in Wake of the Ravager the new spells from its next start".

## Pages

- KITS.md's caption: "only the long sword's, dagger's and short sword's pictures, over the window's crossed swords"
  (was "only ... in use": the others were greyed then, now not shown). WEAPON-SPECS.md's: "over the window's crossed
  swords" added. PEOPLE.md's and LOADER.md's captions still hold. Manual rebuilt; test_manual and test_doclinks pass.

**Water:** none new (the arena and the pens' known places). **Ravager:** not played (no picture of it here).
No save was written; memory was edited only in the `selling-junk-user` load (number 138, flags 760-762), with
autosave and quick save off.
