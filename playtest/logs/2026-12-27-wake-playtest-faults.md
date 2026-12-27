# 2026-12-27: Wake of the Ravager's faults from the playtests, both games

Under test: branch `claude/wake-playtest-faults` on `claude/second-patch`. DOSBox, 640x480 (the sequel) and 320x240 (Shattered Lands), dice log
attached, nothing saved after a test edit. The faults are the playtests' of the same day; each was seen first with the unfixed mod.

## Steps and results

1. **CHOOSE A SPELL**, `ravager-roost`, Reyhan's award: before, a second right-click on Blink's page wrote UNKNOWN, and a closed page left LEVEL
   and EXIT blue. After, the click shuts the page, the words keep their colour, Blink is learned. `selling-junk-celgor`, Celgor's award: the same.
2. **T**, the cabinet beside Oberhan's room, packs full: the purse went from 8,550 to 10,550, "No room for 6 things", the rest stayed. With
   room: 350 to the purse, "You get 350$". The heap is called Coins 350$.
3. **F5 in a fight**, `fountain-user` and the sequel's: "No saving in a fight" over the leader.
4. **Kalaobuta killed**: the club and the book once, in her body, unspoiled; her note alone on the floor; the game goes on.
5. **Shadow Square at night**: the words twice before, once after.
6. **Tyr at 23:00**: the bath house and the templars' hall down to row 29 warm, the street outside blue.
7. **M in the Cloud Tops**: both views inside the frame, where the frame stood empty.
8. **A thing carried out of the inventory**, `ravager-fayina-key`, Fayina's key with the eye up: before, the eye and then the sword came back;
   after, the key is the pointer at once (DS:1440h 3), and back in the pack the arrow returns. `selling-junk-celgor`, a bow: the same.
9. **Kalaobuta charmed** (Thy'rokh's Charm Mammal; her saves set to fail after two she made): the fight ends, she is gone, and her club, her book
   and the note lie on the ground, each once and unspoiled (the item records read: 30014 and 31033 with their own powers, 11 and 54).
10. **Silvain, the Alliance's healer** (the first half's save, SAVQ03): before, global 30 went from 0 past 252 in 1.2 seconds and she was back.
   A longer count (14,400: a minute in DOSBox) was over in some ten seconds on Recompiled, so the count is jumped over. After, on Recompiled in the
   wide view: still at the font after 25 seconds, "Just step over here to the font", the party healed there, "There, now".
11. **The bath house at 23:00 in the wide view**, Recompiled with this branch lifted: the old table's blue inside, the new one's warm light.
12. **The left button dead** after a fan was used or a thing left in a chest. Only with a thing held on the pointer as the window opens: the mode to
   come back to (Wake DS:4596h, SL DS:4C25h) is written twice, the second time as 0. Before: Wake on Recompiled, a gem held, Oberhan's cabinet,
   the gem left in it, closed: mode 0, clicks do nothing. SL in DOSBox, `trap-user`, the box of Pehtucl's chest: the same. After, both in DOSBox:
   the mode kept is 2, the eye comes back, and a click opens the cabinet again; in SL the thing is back on the pointer.
13. **Notaku's Metal Dagger +1**, Recompiled in the wide view (the record of object 731 put on Notaku's stall): before, 0$ and free. After, 20000$;
   bought, 28,550 to 8,550; sold back, 28,550. Readied by Gerakis in the missile place and thrown at Notaku: it stays in its place.
14. **Produce Fire on the last foe**, the first half's `feyr-in-fire`: a fight begun, the fire cast over the feyr. Before, "Fight over" with
   the feyr alive and idle in the flames. After, it takes its turns and the fight goes on. Shattered Lands, one foe 12 squares off in fog put on
   the map by hand: before, the fight ends with the turn; after, it goes on. The flames go out by the clock (some 300 seconds), which stands
   still while the eye or the sword is up.
15. **The small ore car**, `mines-before-small-ore-car`, "Stay here": before, the right half of the big car went with it. After, the small one
   goes, the big car is whole. A save made with the half gone stays so.
16. **Winchester's whistle**, the leader's pack full (12 of 12): the whistle goes to another member's pack.
17. **Zydeko's gift (#1859)**, every pack full: before, item 3104 (a powder) on the floor. After, 3108 (his sphere) lies there and the
   narrator says "Your packs are full, so it stays on the ground."
18. **The ichor's jar (#1860)**, the first packs full: it goes to the fourth member, who had room.
19. **The tapestry and the egg**, every pack full: before, gone for good. After, on the floor.
20. **The gas in the Upper Mines.** The harm of 50 alone: before, with hit points 250, 20, 30000 and 30000, the second member died and the
   last two lost 223 each. After, with 250, 20, 150 and 100, they lost 50 each. The walk itself, 40, 35, 109 and 74 as the second gas
   came: two die, two live at 59 and 24. The words after it kill whoever is left, as they say. Shattered Lands has the same loop; its own
   code was run in `test_script_harm.py`, not played.
21. **The feyr's teeth behind the wall** (Pyramid, 57,92; `beyond-tyr/saves/SAVQ05`): not a fault. With the eye up and Alt held, a click on
   the name "Feyr Teeth" picks them up. A click on the wall round it, or with the walk arrow, does not.
22. **Melody's scale** (`mines-ore-for-melody`): "Okay. Let's see how much ore you've got", 2 pounds, 20 vouchers, "You agree?" Yes: the
   vouchers lie beside the leader and she is back at her table. She stands still while the eye is up: walk arrow first.
23. **The tunnel's question**: the watched square's record put under the leader, with 0 and with 2 as whose step counts: with 0 his own step
   still asks. A miner on it was not met again; both programs' code compares that number the same way (0 the leader, 1 a member, 2 anybody).

## Learned

- A watched square (68h, 6Ah) is kept in a save with whose step counts, so a mended one works from the next arrival in the area.

- A script's handler that counts (06h) counts passes of the game's loop, about 240 a second in DOSBox: a wait of 300 is 1.2 seconds,
  and less on Recompiled, so no such count holds. GPL 182's was the only
  such wait past 20 in either game's scripts.

- DS:1A34h, the thing held, is a place in the list of things held (0 the first), not an item's number.
- `ravload_recomp.sh` keeps the copies in `dos/` that are there: after a change to what `ravager.prepare` writes, make them again.
- A picture grab (`import`) of a window that has closed waits for ever, and every later one on that display with it: kill it by its pid.
- A script's TAKE (5Ch) with a count of 1 spoils a thing that isn't a stack: its word at +02h is its power, not a count. 32767 takes it whole.
- An evening's ARRIVE runs only as the party arrives: after a load by night, run the area's own arrival script first.
- After a jump by script the sequel's area map view (DS:4459h) is 0, and M shows nothing: set it to 1 by hand.
- A 640x480 window shows 320x200: a click's x is the picture's / 2, its y / 2.4.
- A patch in an overlay may change a word the overlay manager fixes up to another selector the game uses. Two data segments keep their distance,
  so one selector reaches both.
- Text a script prints after its CLEAR, with no new box, is never drawn: open the narrator's box (2Ah) first.
- `startat.py --run HEX` takes about 31 bytes and needs the walk pointer.

Water: none new.
