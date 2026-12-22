# 2026-12-12: the revised Thief hoods and the women Fighters' shoulder caps, both games

**Under test:** branch `claude/hoods-and-caps-import`: Codex's hood art (PR #747, `2c2dac9f`) with the shoulder caps of
PR #737 (`e9b6568b`) put into it: the 6 human Warrior entries into `woman_outfit_layers.zip` and the 36 elf woman Fighter
entries of the after-747 patch into `elf_outfit_layers.zip`, replaced by name.

## Before the game

- Every role's walking and fighting picture built for 300-307, 310-312, three ways (obsidian-edition `511ccc5c`, #747,
  this branch). From the base to #747 only roles with Thief in them change (204 of 740 pictures). From #747 to this
  branch only the human woman's Warrior and the elf woman's six Fighter roles change; in Fighter/Thief and
  Cleric/Fighter/Thief the first changed row is 7 or more below the top of the figure, so the hood stays as #747 drew it.
- Tests with both games' files (and `DSUN_OBJECTS` for the class outfits' own): 198 passed, then 64 with 7,240 subtests.

## Shattered Lands (`loadsave.sh fountain-user`, autosave and quick save off)

1. `KEEP=1 outfitlive.py` made Lex (307) and Jenna (301) Thieves, Ester (305) Fighter/Thief, Seneca (311) Thief. The
   Loader re-dressed each within its pass; the copy's SEGOBJEX pictures of all four are byte for byte the build's
   (outfitlive says "role None" for a half-elf: its own role lookup predates the half-elves; built with the role, 307
   matches too).
2. `dismiss.sh` into Pehtucl's ambush; turns played with Tab and Return, the fight recorded: three hoods walking and
   fighting, the elf woman's brown hood with her ears out.
3. The classes changed to Lex Cleric/Fighter/Thief, Jenna, Ester and Seneca Fighters: the copy again matched the build
   for all four; more turns recorded.
4. No save. DOSBox and the dice log (mine) killed by pid.

## Wake of the Ravager (`RAV_LOADER=1 ravhold.sh`, `RAV_NO_SAVES=1 ravdice.py`)

1. `ravinvfig.py`: Ar'Anda (305) Fighter/Thief, Terrannus (300) Thief, Thy'rokh made figure 1 (human woman) Warrior.
2. The dresser wrote all three; against the build in the sequel's colours (`ravdress.Sources.pictures`, no gear) the
   copy's walking picture is nearest to the role set (Fighter/Thief 275 pixels off, the next 1,997; Thief 761 against
   4,057; Warrior 327 against 2,800): the rest is the weapons they hold.
3. Computer control for all four through the Draxans' ambush, recorded: the hoods and the caps in every pose seen.
   The USE screen's paintings show the same roles. One grab in 490 came out black, one half dark: the grab caught
   DOSBox mid-redraw while the view scrolled, not the game.

![Both games](files/2026-12-12-hoods-caps-in-game-both-games.png)

![The caps before (top three rows: obsidian-edition) and after](files/2026-12-12-caps-before-after.png)

![Aging, a cloak, a helm, a cloak with a helm and a sword, on every hooded figure and both women Fighters](files/2026-12-12-hoods-caps-gear-aging.png)

## Closer shots (a second run of the sequel's ambush)

The same roles set again; each member walked to a square of their own before computer control, so each shows apart:
the human woman Warrior walking, the three in their fight stance, then the fight.

![Close-ups, both games](files/2026-12-12-hoods-caps-in-game-closeups.png)

## Seen

- The human woman's Warrior has no white band across the chest: bone caps at the outer shoulders, as the human man's.
  The elf woman's cream chest patch is gone the same way.
- A cloak's dye colours the hood; a helm is drawn over the hood (the band on 306, 307, 311, 312).
- Aged to venerable, the human woman Thief's visible lock greys, and some grey shows along the hood's edge in side and
  fight frames (51 and 72 pixels changed). obsidian-edition's hood does the same (51 and 74): not new.

## Two fixes after the full test suite (CI)

The full suite (not only the outfit tests run before the play) found two art tests the new layers broke:
- `test_mulcloak`: #747's narrower mul hood left the worn cape's collar tip with a gap beside it in the front walk
  (frames 0, 3-6, every mul Thief role: 2 pixels each). The tip is filled in each `-cape` layer with the Fighter's
  tone, as it was.
- `test_magicbracers`: in the human woman Warrior's rear stride (walk 7) the new cap covered the outer pixel of the
  raised forearm, so magic bracers lost a pixel there. That one pixel is back to the forearm (outfit, region and dye
  as before); the cap is otherwise as drawn.

Whole suite then: 2,904 passed, 13,519 subtests, with both games' files and DSUN_OBJECTS.

## Learned

- Run the WHOLE test suite on an outfit art change, with `DSUN_OBJECTS` set: tests outside the outfit files
  (`test_mulcloak`, `test_magicbracers`) check the layers too.
- A Tab and Return sent with `xdotool key --window` can stop reaching the game after the dice log's window took the
  focus (`untilturn.sh` then stalls): a real click on the game first (`xdotool mousemove --window W 265 15 click 1`, the
  member's box) brings the keys back.
- `ravinvfig.py FIG C1 C2 C3 RACE` changes a sequel member's figure live, and the dresser draws them in the new figure
  within its pass: a way to see a figure the opening party doesn't have.

**Water:** no new area.
