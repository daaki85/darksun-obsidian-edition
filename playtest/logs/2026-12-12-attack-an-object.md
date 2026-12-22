# Attacking an object in a fight: the dice log (2026-12-12)

Why: Shattered Lands Enhanced 0.9.5 fixed a crash when a player attacked an object (a yellow wheel, region 1Ch) in a fight;
the original reads the combat record numbered by the item's index, past the combat pool for many items. Does our mod's dice
log, or Recompiled, choke on that?

Build: obsidian-edition 1d61c28 (DOSBox 0.74-3, the Loader's patched game). buildcheck: only label_put DIFFERS (known, HISTORY 2026-12-06).
Save: fountain-user (slave pens 29h, Pehtucl's ambush). Target: thing 248, 'Junk', an item on the ground (item 179), map 756,1385.

## DOSBox, Shattered Lands
- The Junk pile (thing 248) behind the north wall: Seneca's attack click gave "NO PATH FROM HERE" (the game paths to an object as a target).
- Autosave and quick save off (settings.json), fountain-user reloaded, fight started (five clicks on Pehtucl's speech).
- The fountain (thing 41, map 1098,1394, an item thing, index 180) framed with camera.py 856 1368 (screen 242,26).
- Ester (movement points raised to 400 in memory for the test, never saved): attack pointer, click on the fountain:
  her turn passed straight to Jenna. No walk, no swing, no dice log line, no message.
- Control: Jenna's attack click on bare floor: nothing, her turn stayed.
- Jenna's attack click on the fountain (frames grabbed): the barred pointer over the fountain, then "Lex's turn". No swing, no line.
- The dice log kept running (pid alive, no error), DOSBox fine.
- Shots: d1-before.png, d2-after.png, d4-jenna-frames.png.

## DOSBox, Wake of the Ravager
- ravager-after-ambush (Tyr street, no fight), dice log attached by hand. Attack pointer over the scroll lying on the street: barred;
  a left click does nothing (r1.png, r2.png). In a fight its sword pointer only shoots (RESEARCH-RAVAGER.md), and melee is the
  walk pointer on a foe, so the sequel offers no melee attack on an object.

## Recompiled, Shattered Lands
- darksun-recompiled main (built here with tools/build_all.sh and the mod's folder), `PT_TARGET=recomp`, `DS_WIDE=0`
  so camera.py and the click tools work (the wide view changes the drawing, not the fight's code), `SDL_RENDER_DRIVER=software`.
- fountain-user, fight started the same way. Seneca's attack click on the fountain: her turn passed, no line in the dice log.
- Jenna's the same (frames: rc3-jenna-frames.png): "Jenna's turn", then "Ester's turn", nothing between.
- The program kept running; no `no function` and no error in dsun.log.

## Result
Attacking an object in a fight ends the member's turn with no blow, in DOSBox and on Recompiled alike, and the dice log writes
nothing for it and keeps running. Neither has Enhanced's crash. The sequel's interface doesn't offer a melee attack on an object.

## Kit notes
- framegrab.sh grabs only DOSBox's window: on Recompiled loop `import -window` on the program's window (xdotool search --pid).
- movestate.py prints only the fight line on Recompiled (no member line).
- A member's movement points for a test: (load + 37BDh):022Bh + creature x 2 (word), as movestate.py reads them.
