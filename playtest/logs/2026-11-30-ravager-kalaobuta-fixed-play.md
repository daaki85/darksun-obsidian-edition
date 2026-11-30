# 2026-11-30: Kalaobuta's fight from a load, on the fixed mod

The `portal_view` fix (PR #469, logs/2026-11-30-ravager-kalaobuta-reload.md) played in DOSBox with the Loader's
patched game and the dice log (obsidian-edition at 8fadd3f0): the failing case first, then the walkthrough on from
there. No memory edit, nothing saved by hand (the game's autosave after each fight went to the QUICK page; the
slot files were checked against their backups afterwards).

## The portal from a slot-4 load

- `ravager-oberhan-done` as SAVE04 (its CHARSAVE's GREQ the east wing's), a fresh `RAV_LOADER=1` start, the title
  menu's LOAD SAVED GAME, slot 4 (game 127,78), LOAD. The cabinet twice (the eye, a look click at 135,20, the green
  hand at 229,69), then 1 for Yes: the view goes to x 1240 and "Spies!" plays (`portal-spies.png`), then "Kill them
  yourself, Kalaobuta!", and the fight starts. Four times out of four, so the fix holds.

![The meeting room after the portal, from a slot-4 load](img/2026-11-30-kalaobuta-fixed/portal-spies.png)

## Four fights with her

The party in this save is weak: Ar'Anda 2 of 49 HP, Terrannus 1 of 64 (no camp in the sequel: rests are at fire
rings and inns). Thy'rokh, Ar'Anda and Terrannus are on Computer Control and act on their own; Gerakis waits for
orders.

1. **Lost.** She stood between the table and the west wall (`fight-gap.png`). Thy'rokh and Gerakis got NO PATH
   FROM HERE for every click, even on empty floor. A loop that ended their turns let her kill the other two and
   then them: YOUR PARTY HAS BEEN DEFEATED. Her spell each round was the club's Shocking Grasp.
2. **Won in one round.** She came up to the party's north side; Gerakis's one click on her (Obsidian Dragonsbane
   +4) killed her: 8000 XP shared, the party took 0.
3. **Charmed.** Terrannus's Charm Mammal took (she failed her save at 8): "Controlled ends on Kalaobuta" at once,
   "Fight over: 1 round, 0 kills", as in the first play (logs/2026-11-30-ravager-templar-quarter.md).
4. **Won in two rounds.** Ar'Anda's Fireball (27, her natural 1), Thy'rokh's chatkcha, Gerakis's click.
   Terrannus went to 0 HP (-1) from her club and lies by the table; no XP for him.

Neither she nor Ar'Anda cast Web in these four, so the Web comparison with the program stays open.

![She stands in the gap by the table](img/2026-11-30-kalaobuta-fixed/fight-gap.png)

## Her note

The note on the floor: the eye on it, then the look box's second icon. "The note details Kalaobuta's plans to ally
with the Draxans in exchange for the return of the templars' magic. It is just the sort of proof that Arslan is
looking for." (`note-read.png`), then "Each party member receives 50000 experience points!" (`note-xp.png`), Ar'Anda's
4th-level spell pick (CHOOSE A SPELL), and the levels: Gerakis 8th Gladiator (d10 2 and 6, the better 6, doubled
for a half-giant), Ar'Anda 8th Thief. No psionic pick came this time, so its first page (Metabolic in DOSBox,
Kinetics on the program) is still unchecked from a load. A look click low on the screen scrolls the view off (the
pointer at the edge); H brings it back.

![Kalaobuta's note](img/2026-11-30-kalaobuta-fixed/note-read.png)

![50,000 XP for the note](img/2026-11-30-kalaobuta-fixed/note-xp.png)

## The Aurumvorax's door from a load

`ravager-aurumvorax` loaded (`ravload.sh`), the key looked at (201,92: on the pointer, mode 3) and clicked on the
door: at 277,100 nothing, at 287,108 the door opened. Walking in then failed: `ravroute.py 1712 112` gave NO ROUTE,
`ravgo.py` stopped the party at 1698,132 in the doorway, and a walk click inside the room answered NO PATH FROM
HERE. The Aurumvorax came out and walked about the room; no fight began (`aurumvorax-no-path.png`). In the working
runs of that save the party walked to the door before using the key. Not looked into further.

![The party stopped in the doorway, the Aurumvorax in the room](img/2026-11-30-kalaobuta-fixed/aurumvorax-no-path.png)

## Still open

- ~~The Web after a fight~~: settled by another run in DOSBox (the thread that made the fix, later that day): she
  cast Web, the fight ended by a charm, and the web's pictures stayed over the room and the street outside, as on
  the program. So the program matches DOSBox here; the web staying is the game's own.
- Her note on the program.
- The psionic pick's first page from a load.
- Her body's loot this time: Terrannus lies where she fell, and looks there select him.

## Water

None seen in the meeting room.
