# Fights for a test

Part of the [playtest guide](PLAYTESTING.md)'s [recipes](PLAYTESTING.md#recipes). Read the guide's [startup procedure](PLAYTESTING.md#startup-procedure) before any play.


1. **Story fights: once the fight is on, run `sh fightout.sh`.** It sets every foe to 1 HP (not the
   arena's prisoners) and finishes the fight through the party's turns, with Tab + Return on each,
   clicking messages away and pressing E (END TURN) for a member with no Move left, so the game's
   scripts see every kill. It refuses to run with no fight on (run outside one, hp.py and its keys
   did harm: a prisoner at 1 HP, the party stuck in place). **A Tab + Return loop of your own stalls
   on a member with no Move left** (Tab keeps choosing, nothing attacks): use fightout.sh, which
   presses E for it.
   **"DONE" between waves isn't the end.** When the alarm sends waves, `fight_on` is 0 only a moment
   between them, and fightout.sh stops with "DONE" there: if another wave comes, run it again. Wake of
   the Ravager: [its fights](RESEARCH-RAVAGER.md#its-fights).
   **`fountain-user`'s ambush needs Pehtucl's speech clicked away first** (2026-11-26): loaded, the
   speech box is up with `fight_on` 0 and fightout.sh says NO FIGHT ON; `msgbox.sh` only reports the
   box. Five clicks on it (`click.py 160 30 left`, 3 s apart) start the fight (`fight_on 1`).
2. **Never `killfoes.py` in a fight a script waits on.** Kills made in memory bypass the scripts'
   reactions to them (in the arena, none of the Announcer's lines about the kills). It is only for
   fights no story depends on, and the fight still needs its turn ended. To kill one foe in memory
   by name where the story doesn't matter: `aging.kill` (never save). `killfoes.py` kills friendly
   people and those the scripts wait on too (2026-12-22: [the maze](logs/2026-12-22-isles-helm-and-talks.md)). It leaves the
   dead standing at 0 hit points, so a layout's `gone` never holds after it ([the judge](logs/2026-12-25-judges-court.md)). With the party
   stacked on one square `passn.sh` may not find the figure, and its E then opens the Effects screen:
   Escape, walk the member off until its Move is 0, click its figure and press E in the END menu.
3. **The arena sends waves.** After one fight ends, messages, then another fight: run
   `fightout.sh` again until the wave messages stop (a YES/NO question ends them).
4. **Whose turn**: `state.py`'s `turn` (0-3 the party); never guess from sleeps. Act only on party
   turns; enemies act alone.
5. **Movement**: a member with no Move left can't reach anyone; a click then opens its END menu or
   does nothing ("Move : 0"). **Move running out doesn't pass the turn**: the walk stops and END
   <NAME>'S MOVE opens and waits. For a test that needs reach, raise its Move in memory first ([the
   turn's movement word](RESEARCH-MEMORY.md#fights-and-foes-in-memory)), and restore it after; never save
   the game while it's raised. The END menu shows what is left ("Move : 12").
   **F10** (the game's own key, with no menu up: Escape closes the END menu first) takes the move
   back: the member stands where its turn began with its points. Walking a member square by square
   (`movestate.py`, `squarewalk.py`, `squaresweep.py`, `squarecost.py`) and F10 in depth (the Loader's
   mend, F10 after a spell or a pin, a real pin, doorways for a walk test): [walking square by square
   and F10](RESEARCH-MEMORY.md#walking-square-by-square-and-f10).
   - **An attack ends the member's turn, unless it kills** (turnwatch.py: +181h back at 0, +1ABh
     1, the flags as they were, the turn still its own; a second swing of the same command can
     end it all the same: Jenna's did, Ester's didn't). For "walked out, killed, F10": a foe on
     the last step's next square at 1 HP (`foeset.py C hp=1`, autosave off), Tab + Return, F10.
   - **A click on the square behind a figure is a click on the figure** (its END menu, or an
     attack on a foe that ends the turn): a walk test leaves out the two squares north of anyone.
   - **A walk can begin a second or two after the click**: wait for the member's place to change
     before waiting for it to stand still.
   - **The view** follows a member that walks out of it ([dragging it in a
     fight](PLAYTESTING.md#walking-the-view-and-doors)); the party's squares on the walk map are
     DS:0546h (x, y a member; 129, 99 for one with none, as the leader at the ambush's start,
     whose square others can then walk onto).
   - **G puts the member on Guard** with no menu up (both games; the END MOVE menu's GUARD the same): a
     loop pressing G on each party turn guards the whole party. In `fountain-user` Pehtucl walks up within
     two or three rounds, a quick case for a Guard or a walk-out test; the may-react bytes
     (`(load + 3931h) * 16 + 231h + creature`) hold the blows left, the top bit the Guard
     (logs/2026-12-09-guard-strikes.md).
6. **Spells**: USE (24,17), the level page (LEVEL at 196,171), the icon, then the target; check
   the dice log for the spell's line before going on. The detail: [Casting spells for a
   test](PLAYTESTING.md#casting-spells-for-a-test).
   **Being shot at** (a test of what arrows do to the party, as the thri-kreen's dodge,
   logs/2026-12-08-thri-kreen-missile-dodge.md): in `fountain-user` the Arena Guards shoot from afar; edit the
   party first (`foeset.py N ... hp=200`, autosave and quick saves off), click the speech away and pass every
   party turn with `passto.sh 99` (it never reaches turn 99, so it passes until PASS_LIMIT). Hide the combat
   log panel first (`panel.sh hide`), or passto's clicks land on it and the turn waits.
7. **Shots**: a bow is used only against a foe not beside the archer: with the Walk pointer Tab + Return walks it up and
   strikes (with its melee weapon, or bare-handed with none), even from afar. To shoot: on its
   turn `pointer.py attack`, then a click on the foe's figure 10 pixels above its feet (`foepos.py`
   lists each living foe's place on the screen), the archer not next to that foe (one beside a foe
   [shot another two squares off](HISTORY.md#an-archers-turn-and-the-quiver)). Enter is a left
   click on the enemy (with Move left the member walks up and fights hand to hand). A shot test
   needs a clear line, a target in range, and a readied missile weapon with ammunition in the
   missile slot. [An archer's shots and its turn](#an-archers-shots).
   **An attack on an object** (the fountain, a junk pile: an item thing, not a creature) in a fight ends the
   member's turn with no walk, no blow and no dice log line, in DOSBox and on the recompiled program; behind a
   wall it says NO PATH FROM HERE; on bare floor the attack click does nothing (logs/2026-12-12-attack-an-object.md).
8. **Playing the party's turns to a member's.** Which tool:

   | Tool | Does | Use it for | Watch out |
   |---|---|---|---|
   | `passuntil.sh N` | passes turns to member N's through each END menu (a click on the figure, the menu checked by its pixels, then E) | the safe default when the party should only wait | stops "member N off screen": drag the view first (`scroll.py`) |
   | `toturn.sh N` | Tab + Return for each member's turn, E when a turn stays up (no Move) | getting to N with the party fighting | E with no END menu opens the Effects screen (closing it leaves the view at the map's corner) |
   | `PARTY="A\|B\|C\|D" sh untilturn.sh NAME` | Tab + Return for the named members, messages clicked, foes waited out (a member not in `PARTY` is waited out too, for ever: with `fountain-user` give `PARTY="Lex\|Jenna\|Seneca"`, 2026-12-20) | the same, by name | keeps pressing Tab on a member with no Move left |
   | `passn.sh N` | passes N party turns by the END menu, dragging the view to each member | a party spread out | as passuntil.sh |
   | `fightout.sh` | finishes a story fight (foes at 1 HP, E for a member with no Move) | ending a fight the scripts watch | not for a fight whose foes must live (but `KEEP_HP=1`: their HP kept; `HEAL=1` heals the party each pass) |

   **A member held by a foe's Hold Person has no turn at all** (Lex in `fountain-user`, 2026-11-20:
   no "Lex's turn" for two rounds; not the END menu below): `passuntil.sh N` for that member passes
   turns until the party is defeated; check `effects.py` for 34 on it first, and paralyze the foes
   before passing turns. Rainbow Pattern (it can be aimed at bare floor) does the same: each
   creature in it saves at its turn's start, and a failure skips that turn at once (no save while
   walking in it).
   **The combat log panel covers the party's figures** when they stand low on the view: a click
   at `memberpos.py`'s place then lands on the panel and `passn.sh` presses E with no END menu (the
   Effects screen comes up; Escape closes it). `panel.sh hide` first (2026-11-20); `passuntil.sh` says
   "no menu for N (1248)" and GAVE-UP then, 2026-12-06).
   By hand: `memberpos.py N` gives a member's figure on the screen; a click there opens its END
   menu, and E in that menu ends the turn (E with no menu opens the Effects screen). A Stuck or
   Paralyzed member's turn opens with its END menu up: E ends it, Escape closes it to act. So does
   a member with no Move left at its turn's start (seen after memory edits that moved foes):
   `untilturn.sh` then presses Tab for ever; click the figure and E, or use `passuntil.sh`
   (logs/2026-11-23-ravager-weapons.md). Tab and Return sent with `xdotool key --window` can also stop reaching the game once the dice
   log's window has taken the focus (untilturn.sh stalls on a member with Move): a real click on the game
   first (`xdotool mousemove --window W 265 15 click 1`, the member's box) brings them back
   ([2026-12-12](logs/2026-12-12-hoods-and-caps.md)). A turn
   passed can come straight back (the round's last but one, then first in the next): check the round
   order in the dice log. `stepfight.sh` from the arena gate clicks south until the fight is on. The
   incidents behind these notes are in [HISTORY.md](HISTORY.md).
9. **"target AC" in the dice log** is the AC the game uses for an attack: check it against
   `gd.counted_ac` (`acs.py`) whenever the foes seem to hit too often. A test fight that
   goes badly: `healparty.py` puts the party's hit points back in memory (never save after).
10. **R, F10 and Alt in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).

### Foes in a test fight

- **Put the walk arrow back before a Computer Control fight**: with the sword, the eye or an item on the pointer the computer's
  turn waits for as long as it is there, in both games. It looks like a freeze (logs/2026-12-24-playthrough-recompiled.md).
- **"HP 1/1" in Look after a fight** is `hp.py 1`'s work (fightout.sh runs it): it lowers everybody past the party, foe or not.
- **`fightout.sh` under a short `timeout`** leaves the END TURN box up and the fight half done: run it detached. `PT_NO_EDIT=1`
  makes it fight unedited.
- **Who is in a fight** is what the dice log's "Round 1:" line lists. A fight can begin with only the party in it, so
  for a test that somebody attacks, find their name there and let their turn come (logs/2026-12-23-caught-thief.md).
- **The arena's opening show, either way** (logs/2026-12-14-celgor-replaces-kalzith.md): edits before Round 1 are
  lost (the bout makes its fighters afresh); a loop by name from "Watch and enjoy" on holds one fighter's HP (the
  Rampager at 1 for Celgor's win; the Defiler at 1, side 1 only, after the Loader's 45, for his death). A dead
  creature's object reads 0 at once: tell a fighter by its creature number after. The show's end (GPL 2, run several
  hundred times a second while the party stands) counts in number 139 and the outcome is number 138
  (`gameflags.py n138 n139`). A script's walk (3Ch) needs the creature near the party (one put back 18 squares
  off never moved, its 6Fh "arrived" ran at once) and its field 75 set to 8 first, as script 2 does Semyon's.
- **A thrown weapon's power in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).
- **A creature's spells** (logs/2026-12-23-creature-spells.md): the quickest way to see one cast is a map of the area
  editor's with casters whose lists hold only that spell. Raise the party's hit points (`setmem.py hp=0:400`), then end
  its turns: Q for each member, E for the round, over and over. Press neither with no fight on (E opens EFFECTS).
  - The computer draws its target at random and a spell by weight, so give it a dozen rounds. It needs INT 10.
  - Its casts are counted at its first turn, from its level and times its hit points over its most: raise a caster's
    hit points only before that. The count stands at selector 2F8h in Shattered Lands (rows of 10 bytes: the thing's
    number, then for each place of its list the casts left in the high four bits) and 320h in Wake (rows of 21h: the
    number, then 15 words, each 2 at most). A count going down is a cast, which is easier to watch than the dice log.
  - In Wake give several creatures the same list: Thy'rokh paralyses or charms a lone caster before its turn.
  - `placefoe.py` moves a creature's square, not its picture, until it next acts: to aim a touch, walk the caster
    beside the foe instead.
  - A new map's creatures come back at full hit points on each load. Its casters won't hit a crowd of their friends, so
    stand the party apart from them.
  - On Dark Sun Recompiled read the casts from the dice log ("Fire Seeds damage", "Caster 207's turn"): `ravdice.py` takes the
    program with `cp $WORK/dsun.pid $WORK/rav.pid`. If the fight doesn't start by itself, walk two squares nearer.
- **The tools count AC with the Options' rules** (`live.py` reads `settings.json`: *Helms give AC 1* and the
  like, on by default; logs/2026-12-08-chitinward-spread.md).
- **One foe's AC or attacks out of several** (logs/2026-11-18-champions-gear.md): name the foes
  apart in memory (the creature record's name, `game.CREATURE_NAME`, 16 bytes: the champions are
  all "Champion"; `foeset.py C name=S` writes it, logs/2026-11-23-ravager-weapons.md: a tripped
  foe's lost turn seen that way), put the others at 1 HP and the one wanted at 200 (`foeset.py C hp=N`, by the
  combatant number `foeset.py` lists), then `KEEP_HP=1 HEAL=1 sh fightout.sh` (the foes' HP kept,
  the party healed each pass): the party's Tab + Return kill the rest and then strike the one, each
  line its "target AC". Never save after.
- **One foe's attacks on the party** (logs/2026-11-18-champion-chill-arrows.md): name the foes apart
  as above (a loop over creatures 6-11 writing `game.CREATURE_NAME` through `live.py`'s `g.write`),
  Paralyze every other foe (`foeset.py C eff=34`), the one wanted at 200 HP, then `passn.sh 1` and
  `healparty.py` a pass at a time until the dice log has its "NAME attacks" lines: the elf champion
  shot at Cermak on the third pass, 2 shots. In the champions' bout the elf is combatant 45
  (creature 10, a level 7 fighter). **The dice log's HP lines can lag a hit** when two hits land
  close together (a weapon's spell's damage put on the next arrow's line): add up the "hits for"
  and spell damage lines, not the "now N/M HP" ones.
- **Seeing foes attack, without killing them** (logs/2026-11-05-champions.md): not `fightout.sh` (it
  puts every foe at 1 HP); pass the party's turns instead (rule 8), stopping once the dice log has N
  more "attacks NAME" lines (`passmiss.sh` does it for a miss, then drags the view and takes a
  shot). Between waves click the messages and walk about in the arena (staying brings more fights).
  It can lose the whole party ("YOUR PARTY HAS BEEN DEFEATED"; a level-1 party loses to the
  champions): have a save to go back to.
- **The two braxat in Draj's arena after the war** (logs/2026-12-25-draj-braxat.md): a raised save after the war, day (`gameclock.py 10`),
  `startat.py 0x2A 30 12`. At Papan's menus answer "We're looking for a fight.", "We'll fight your braxat.", "Yes. Open the gate!", click her
  words on, then `camera.py 330 330` and a click at (158,110) with the walk arrow: the party walks out, and the braxat come and talk. A visit
  before the war needs `pens-after-arena` (a bout) or `temple-saved` (nothing but the old Announcer in his box: `pointer.py look`, then
  `camera.py 330 0`; with the walk arrow up the view stays where it is). `whereis.py` doesn't list who speaks from the box.
- **An item nobody may use**: ask `canuse.py` about the party before suspecting the item. The kits forbid too, and a party of a Spellarcher, a Battle
  Dancer, a Poisoner and a druid can use no shield at all.
- **The ambush defeats the party when turns are only passed** (from `fountain-user`: a Templar's
  Hold Person, the archers): paralyze every foe first (`foeset.py C eff=34` on each, 17 to 47
  there, more coming as the guards are sent), free one with `addeffect.py del C 34` to watch its
  turns. **Archers crossing out the caster's icons every turn** (hit before its turn): the same,
  Paralyzed on each foe that shoots; then the turns come clean. Paralyzed foes also fail every save
  (handy for a failed save on demand). With every foe held, Seneca's backstab: [below](#foes-in-a-test-fight).
- **A memory-edit hold lasts only until a real one reaches the foe** (logs/2026-11-20-paralyzed-ends-oddity.md): an effect put on a creature that has it already takes the
  old record's place, with the new spell's time. Rainbow Pattern's area (no save line: a held foe fails
  without a roll) or a Hold Person on a `foeset.py`-held foe gives it a timer, and it acts again when
  that runs out (the dice log: `..., in place of the one it had`, later `Paralyzed ends on`). Keep holds
  and areas off foes that must stay held, or run `foeset.py C eff=34` again after. **With the whole
  party Paralyzed and the foes held, the game plays the rounds through in a blink**
  (logs/2026-11-20-round-one-oddity.md): no jump, but one round after another, 60 s each on the
  clock, every turn skipped, a tenth of a second for six rounds, until a hold ends; the dice log
  says `Rounds 4-5 go by at once: no one in the fight can act`. A watcher sampling every 50 ms
  sees only the clock leap. **Getting the whole party held for real**: Lex's Rainbow Pattern
  (`spellsetup.py 0=9 2=9 50`, wizard level 4, the only icon 176,59) at the floor among the party
  (158,148), a second one the next round if he is still free, then `passn.sh 1` a pass at a time
  while a count of the party's 34 records (a few lines over `live.py`) is under 4: each member saves
  at its turn's start; each of three loads had all four held within four rounds (the pattern lasts
  2d3 rounds: once it is gone, load again).
  **Untimed holds on both sides (`addeffect.py N 34` on the party, `foeset.py C eff=34` on the
  foes) never end by themselves**: the blink then runs at about 190 rounds a second until a hold is
  taken off by hand, the dice log's ring overruns ("N rolls came too fast to record"), and the
  game's turn (`state.py`'s `turn`, `gd.whose_turn`) stays the same through it, so nothing waiting
  for the turn to change fires (logs/2026-11-20-open-prs-checks.md). For a short burst take one
  member's hold off within a second of passing the last free turn. The helper keeps the
  fight and round it is in: `symread.py initiative_fight initiative_round` (the first word of each).
- **Held foes are hit automatically, for normal damage** (the rule `held_hit`,
  logs/2026-11-10-held-damage.md: the dice log's `Paralyzed: hit automatically` under the attack).
  So a to-hit test needs a free target (the rule is always on, and DSCLOG has no off path for it:
  no memory edit turns it off). **A Paralyzed target gets no save line from Hold Person** (it fails every
  save; the game logs only "gives Paralyzed"): free it first (`addeffect.py del C 34`).
  **Hold or Charm Person on a thri-kreen or a monster** is spent with no save (the game takes races 1-7
  only): the dice log says `... is a thri-kreen, not a person -> unaffected`. For a test on a non-person,
  set a foe's sheet race (+18h) to 8 in memory (logs/2026-12-08-hold-person-thri-kreen.md).
  **Every other immunity** (Free Action, WIS/INT 19+, undead, a Minor Globe, a 5th-level fire cleric) is
  also spent with no save, and the dice log says why (dsloader/immunity.py, aimed one-target spells only:
  a cone's or an area's [BP+8] is no creature). To test one: `foeset.py C eff=21` (Free Action),
  `eff=26` (Englobed), `race=9`, `cls=3,0,0 lv=5,0,0`; WIS is the creature's +22h + 4
  (logs/2026-12-08-spell-immunity-lines.md). **Never delete an effect with a timer** (a real spell's
  Paralyzed: `addeffect.py del` leaves its timer in the event queue) and play on: the game hung at the next
  foe's turn. Delete only effects foeset/addeffect put on (handle 200+, no timer).
- Seneca is a **Poisoner**: each of her weapons' first melee hit in a fight also poisons (10, no save
  for a held target: the log's `is poisoned by the hit` line), landing about 0.5 s later, after her
  next swing's line; a weapon's later hits that fight don't. Her Hayneedle is in the left hand,
  Shadowseeker in the right (logs/2026-11-14-quiver-turn.md part 6). To check a weapon's own
  damage, free the target (`addeffect.py del C 34`) or use a member who isn't a Poisoner, and read
  the "hits X for N" line.
- **Seneca's backstab round on demand** (logs/2026-11-19-backstab-str-line.md): from
  `fountain-user` with every foe held, `passuntil.sh 3`, the Templar (41 HP) freed (`addeffect.py del 25 34`),
  Tab + Return: she backstabs only when the dice log has both `hides in shadows ... -> hidden` and
  `moves silently ... -> unheard` (about half the loads; `heard` or `seen` gives plain attacks), so
  loop the load until the dice log has `BACKSTAB`. Her round is the Hayneedle (left hand) first,
  then one or two Shadowseeker swings, **all in one call of the attack routine**: a later swing's
  frame shows what the first left behind.
- **An attack's frame** (the same log): a copy of `rolog.py` (in the scratch folder) printing
  `e.parent_local(-N)` under each dice-log line with ` attacks ` in it gives the attack routine's
  locals at the roll: [BP-20h] the THAC0 before [BP-8] (the weapon's and specialization's), [BP-1Ah]
  from behind, [BP-24h] the backstab, [BP-22h] the attack's number in the round. The way to tell a
  wrong THAC0 from a log that only names a part wrong.
- **An ordinary attack from behind on demand** (the same log; a memory edit, never save): the
  game's from behind is the target's facing byte (segment DS - 4356h + 37BDh, **+5Bh + creature**,
  the creature's number, not the combatant's; 255 none yet, set by the first attack on it) equal to
  the attacker's direction to it (DS:494Ch after the attack, also the attacker's creature +38h).
  Let the member attack the target once, read DS:494Ch, write that into the target's facing byte
  before the member's next turn (standing where it was), and its next round is from behind.
- **Hidden members** (logs/2026-11-05-fight-test.md): Cilla, thief level raised to 12 in memory,
  hides at 95. Hidden, Tab + Return walks the thief up and backstabs; it is drawn solid from the
  blow on. The see-through drawing: [see-through figures](RESEARCH-PICTURES.md#see-through-figures).
- **A hidden member who waits** (logs/2026-12-27-hidden-thief-waits.md): W waits, G guards, Tab then Return attacks, in both games.
  Nobody hides with an enemy beside them, so kill those in memory first; `RAV_STEALTH_ROLL=1` to `ravdice.py` hides Wake's thief every time.
- **A Cloak of Fear in memory needs its one charge** (`addeffect.py N 18 110 1`, `ravkeys.py effect N 36 168 1`): with 0 it never
  wears out, and two wearers frighten each other for ever, which looks like a freeze ([log](logs/2026-12-23-three-original-faults.md)).
- Foes and effects written in memory (`foeset.py`, `addeffect.py`, `effects.py`, `kinds.py`, a
  foe's saves, level and class, Psionic Blast without a blaster, held targets on any roll):
  [fights and foes in memory](RESEARCH-MEMORY.md#fights-and-foes-in-memory).
- **A birthday in the dice log** (logs/2026-12-16-tyrian-birthdays.md): `tyrcalendar.birthday_clock(tyrcalendar.birthday(NAME,
  RACE))` is the clock of the first one; `clockset.py` to it less 300 s (a long jump, no birthday), 2 s, then to it
  plus 60 s (a steady look across it: the line). Either game (`--sequel` for Wake of the Ravager). A talk box or an
  open screen stops the clock, so write twice rather than wait. A memory edit: never save after.
- **A rule of the hour in a test fight** (logs/2026-12-06-day-night-rules.md): `gameclock.py HOUR` moves the
  game's clock (a memory edit, never saved) and prints the KIT_OUTDOORS byte the Loader writes a second later
  (10h night, 20h a map open to the sun, 40h dark, 80h starlight from 00:00 to 03:00): the slave pens at 23:00
  give 70h, at 01:00 F0h. The night's `-1 moonlight` / `-3 starlight` needs a race without infravision:
  `fountain-user`'s Ester is an elf, so make her race 1 in memory (sheet +18h) for the shot; the Templar carries
  a lantern, so he is lit: write his `WORLD_PROFILES` byte 0 for an unlit target (logs/2026-12-09-night-visibility.md).
  By starlight (KIT_OUTDOORS 80h) such a shot at an unlit target isn't made at all: the click does nothing while the
  pointer still shows its chance; write the byte 82h (lit) and it shoots. A thief or ranger with Night Vision shoots there
  all the same, so use another class for the refusal (logs/2026-12-28-night-vision.md). In the sequel `WORLD_PROFILES` is at the
  tail + 624h (SL's + A46h), and a map thing's number is not its creature's (the opening's Draxans: things 21-27,
  creatures 31-25); one `xdotool` click into the window first, or `ravclick.py` can't move the pointer.
  **A band's light** (`npclights.SL_BANDS`/`RAV_BANDS`: one in three of a kind's people): the Tyr ambush's three
  Draxans (object 204) give one torch; the warrens' six thugs (`warren-gate`, object 64) two. A bearer gets its
  profile byte only while its picture is loaded (on the screen or near it), so walk up to it before reading
  (logs/2026-12-09-night-visibility.md). The draw list itself holds the whole area in both games, so only a thing
  the game has taken out of the area is off it, and that gives no light (logs/2026-12-20-unlit-wick.md, #1162).
  **The opening show's Defiler** (`npclights.SL_SHOW`, logs/2026-12-13-opening-defiler-torch.md): creature 6,
  object 296, side 1, while the party's leader stands on side 4 (`rings.SIDE_NEUTRAL`) for the whole show; in the
  arena's own bouts the party is on side 1. If he dies, `bodyitems.py` straight after the show lists his body's
  Bone Dagger and Torch (thing 306), which the party loots after the waves.

- **Where a creature not of the party keeps its things**: as the party, worn things in its first item
  list (+08h, the one the AC routine counts), weapons in the second (+0Ah, the ones it fights with). A
  survey (each creature's three lists, each item's slot and type, against `pickpocket.list_for`) shows
  any out of place: Kalzith's robe, cloak and quarterstaff were, 2026-12-14. The game caps no AC (a Look
  box read -11).

### A quick fight in Wake of the Ravager

`startat.py --rav 0x32 94 8` puts the party among the Draxans of Tyr's soldiers' house. With the crossed swords, a click on the nearest
begins the fight; the others are made harmless by their side (+15h: 1), and the party hard to hit by the sheet's base AC (+21h: -30).
Never save after it ([log](logs/2026-12-29-aid-and-kill-shares.md)).

**Long fights there, for a party's new spells** ([log](logs/2026-12-28-wake-long-fights.md)): the flayers' kitchen in the Underdark (area
0x3A, about (58, 88)), with the foes at 110 hit points in a copy of a save, lasts 20 rounds. The silt giants (0x41, about (40, 40)) stand
under the open sky, for a night fight. Saves of 11 to 20 December have shorter sheets: don't write a party into them.

### A burst, a missile or another mark in the wide view

What the game draws on its own page alone (a blow's red burst) lasts 0.4 seconds: film the fight at 30 frames a second and look at single frames
([log](logs/2026-12-30-red-burst-by-night.md)). `DS_WIDE_CENTRE_DUMP=FOLDER` with `DS_WIDE_CENTRE_DUMP_MIN=250` writes the game's page beside the
map, the marks in magenta: a hole in the magenta is a dot left out. It stops after 60 pictures, and moving the clock uses up a few.

- **A night fight in the arena**: `arena-celgor-user`, `gameclock.py 0`, then the arrow keys: south to row 17, west or east to column 30, south through the
  gap in the bones. The Announcer speaks at row 25 and six clicks bring the first bout. Clicks on the map before that walk the party back.
- **A lantern for the night rules**: `wearlight.py 0` puts one on the leader, in either a fight or a walk (Shattered Lands). `lightprobe.py 2 0 0 0` lights only
  the picture: blows at lit foes keep their `-3 starlight` ([log](logs/2026-12-30-lifelike-light.md)).
- **The Draxans' ambush by night**: START GAME, `3`, Return four times, `ravclock.py 0`. The pid must be in `rav.pid` for `ravclock.py` and `ravmem.py`.
- **One copy of the mod's folder runs one game**: a second game at the same time is refused, even from a copy of the folder.

### Killing somebody to see what the story makes of it

`whereis.py NAME` gives the person's place, `pointer.py attack 60 150` the attack pointer, and `click.py` at their chest (place less camera, 14
pixels up) the first blow; then let the game play the fight. Read the flag with `gameflags.py nWORD` before leaving.

- A kill with the Obsidian Chatkcha +1 counts since 2026-12-24; on an older build nobody may hold it for this ([why](../obsidian-edition/DEVELOPMENT-AREAS.md#creatures-that-see-are-attacked-catch-a-thief-or-are-killed)).
- Then leave for another map and come back, with the visits' bits cleared as a real exit clears them: an `every` encounter puts back
  the dead unless a flag keeps them away ([Draj's people killed](logs/2026-12-24-draj-deaths.md)).
- Ask everybody else who speaks of that person, before and after, and look at the Journal.
- A friendly person's death line is narration, and `fightout.sh` clicks it away at once: keep a frame loop
  (`import -window root -crop 320x240+0+0` every half second) running to catch it ([Isles deaths](logs/2026-12-24-isles-quest-deaths.md)).
- A person with AC 0 (the old gardener, a raaig hurt only by +1 weapons) takes many rounds, and `fightout.sh` may report
  STUCK with Tab + Return doing nothing: give a member a magic weapon (`itemplus.py ITEM 3`, never save) and click the
  person with the attack pointer on each party turn (`foepos.py`'s screen x and y are its last two fields).
- Attacking Dirssa turns the whole ssurran village on the party; the shaman stays friendly.
- **After somebody who gets away instead of dying** look at the ground on a grab: a `killed` that ends in `leave` after a `spawn` or `fight` leaves the
  body, and one that leaves first ends the fight and loses what it spawned ([the white jaguar](logs/2026-12-26-draj-white-jaguar.md)). Shoot them
  with a bow too: every arrow of a volley runs `attacked` again.

### What a foe does with a psionic power

`foepower.py sl|wotr POWER` in a running fight makes every living foe draw that power (23 Superior Invisibility, 22 Psychic Crush, 15 Enhanced
Strength) and gives them the points. Pass the party's turns with G and read "uses" in the dice log: its next lines say who got the effect. An attack
goes to the party, anything else to its user ([log](logs/2026-12-27-sl-leftovers.md)).

### A whole fight played by the game

For a balance test, let the game's Computer Control play the party, with no foe or member edited, so many fights can
run side by side (logs/2026-12-21-isles-act-1-balance.md, where the numbers show what it can and can't tell):

- **The switch in memory**: bit 20h of the byte at +21h of a member's creature record (`CREATURES_PTR`). Set it for
  all four, and again every half second: a load or Space clears it. For one member to cast by hand, clear only theirs.
  On the inventory screen it is the lower small icon by the portrait. `autoplay.py SECONDS` in the background does it
  (2026-12-22: the Far Sands raid, [log](logs/2026-12-22-isles-people-gear.md)).
- **Read the result from the dice log's `Fight over:` line** (rounds, damage taken). HP read after the jump misses
  what the party lost before the script looked. No such line, with a member at 1 HP, is a defeat: the game never ends it
  with everyone down.
- **Computer Control never casts** for the party in Shattered Lands ([why, and how to make it](logs/2026-12-26-shapeshift-sl-plays.md#learned)), and it goes on swinging weapons that can't hurt the foe, walking
  through attacks of opportunity. A person does better: read a defeat as "melee alone fails here".
- **It stalled with a bow and no arrows** until 2026-12-23, our own fault ([log](logs/2026-12-23-fight-freezes.md)). If a turn still
  stands for 14 seconds with no change, note it as a bug, then press E for the turn.
- **To leave a fight half won** (some foes dead, some alive): end turns (Q, then E) until the leader's own turn, then
  `startat.py AREA`. The fight stays on in the new area. [Hours and shifts](logs/2026-12-22-hours-and-shifts.md)
- **`startat.py` skips a layout's exits**, so the "this visit" flags stay set and an encounter comes only once. Set the
  roll and ready numbers to 0 with `gameflags.py` before each jump (Far Sands 153 and 155, tunnel 154).
- **Check that the landing square is floor**: a jump into a wall shows the party there with an hourglass and no key
  moves it. The squares with value 0 in the layout's `grid` are floor. The grid is a list of `[column, row, value]`: read it into a dict by
  (column, row). On the giants' isle the gardener's stairs are columns 48-51 (`startat.py giants-isle 49 28`).
- **A rested party without resting**: write each slot's most over its left count (`SLOTS_LEFT` + 1Eh x member + level).

### Every pose of a figure, on film

`figfilm.py record DIR` films a fight that is on, and `figfilm.py check DIR FOE=ART` lists which of an Isles figure's 26
pictures the game drew and how many of their pixels match the art. Put three to five copies of the figure round the party
in a test layout, each with its own name: two or three some squares off (the walks), one straight above a member and one
straight below (the attacks to the front and the back). [What a map thing's record holds, and why no foe is ever drawn
hurt or fallen](logs/2026-12-22-figures-on-film.md) In Wake, end the last DOSBox by its pid before `ravload.sh`
starts another: its window stays on top at the same place, and the film shows the old game.
The hit and the fallen picture (24, 25) never come up by themselves: `figfilm.py --fallen record DIR 20` asks for them.
In Shattered Lands one copy is enough: in the party's turn `figfilm.py --every record DIR 28` asks the first foe of each name for
every stance, walk and swing, the hit and the fall, and all 26 come up. Click the last box of a talk away first (`click.py 160 30`):
a fight that a talk starts waits for that click, and the film shows nothing but the box.

**Are the words over figures whole?** ("Miss", a spell's name, the chance to hit) `textfilm.py [--rav] film OUT.mp4 30` films the recompiled program's
wide view while the fight goes on, and `textfilm.py measure OUT.mp4` counts the frames in which each word is whole, cut or gone (2026-12-27). It wants a
1930x1113 window at 0,0 on a 1940x1200 display. `loadsave.sh`'s clicks miss at that size and with the wide view on: at the title, hold the button 0.15 s at picture pixels
(957,590), the first slot (660,270) and LOAD (1425,270); the picture starts at 5,28 in the window. For `fountain-user` wait 14 s for the speech, then click its arrow
(1430,290) till `state.py` says fight_on 1 (a click before the speech walks the party off). `placefoe.py` puts foes beside the party, `foeset.py N hp=300` and `hp.py 300`
keep all alive, `autoplay.py` plays. In Wake: `ravager-after-ambush`, `ravgo.py y 1224`, `ravgo.py y 1232 x 1839`, 3, `ravfight.py tabfight 30`. Only one dice log runs from a mod folder: stop one game's before the
other's, or its words never come. A text stands where the wide view is, not where the game's 320x200 view would be: at a map's edge the two are not centred on each other.

**Does a redrawn figure move as the one it is drawn on?** `walkfilm.py film` plays every walk and blow in one order, in either game, and
`walkfilm.py beside` sets the films next to each other: one build with the game's own body in the figure's place, one with today's pictures,
one with the new. Look at where the body is, not only at the weapon: a long one can push it aside
([why, and how the three builds were made](logs/2026-12-26-weapon-bearers.md)).

ART can be a picture's number in the Loader's copy of the game's objects instead (`check DIR Wyvern=8602`).
**Another figure on a member or a foe that is on the map** needs its animation script as well as its picture, or it plays the old
figure's moves: [what to write, both games](logs/2026-12-26-beast-figures.md#a-picture-alone-keeps-the-druids-own-moves).

Place them in the layout. A place written in memory alone leaves a foe drawn at its old square in Wake until it acts, and in the film it
seems to vanish: write its picture's top left (+3, +5) by as much too, as `walkfilm.py` does. A walk toward and away wants a passage three squares wide: Draj's pyramid has one at
columns 91 to 93, rows 50 to 73. If the area is missing (`RGN035.GFF`, or the game stops on arrival), read what the start
script says: "left out: the area in tyr.json" and why. A foe goes for the nearest member. Stop `record` before a third of its time, when
the foes go to 1 HP, or take a longer one. A black shape for an instant as a foe's turn begins is Shattered Lands' own
signal (Wake paints the member whose turn it is yellow). [The jaguar's films](logs/2026-12-23-draj-jaguar.md)

**People with two-handed weapons**, for a look at their pictures (jump with `startat.py`): Merzol's three gladiators, 0x29 122 43; Zeefram
and his polearm, 0x2D; in Wake a Draxan with a great sword and a gladiator with a lotulis, `--rav 0x34 30 23`. Those two are neutral until
the creature's side byte (+15h) is 7. [How they were filmed](logs/2026-12-23-two-handed-arms.md)

### A druid in a beast's shape

The button works only in a fight, on the druid's own turn ([the plays of 2026-12-26](logs/2026-12-26-shapeshift-plays.md)).

- **A druid of the level you want**, Shattered Lands, before the fight: `kitset.py 2 6 LEVEL KIT` makes member 2 a druid (class 6),
  KIT 0 none, 1 Grove Warden, 2 Lifebinder, 3 Shapeshifter. Wake: `ravlevel.py set 1 200000 1 6,0,0 LEVEL,0,0`. The Loader sees the new class at its next pass.
  7 is a wyvern, 12 a mastyrial, 17 in Wake a fire drake; the Shapeshifter's jaguar from 2.
- **Bare hands**: in Shattered Lands put the weapons in the pack before the fight (`itemedit.py 0 3 slot=22`, `0 10 slot=23`). In
  *Wake* a changed slot byte leaves the weapon in use: set the creature's list of held items (its record's word at +0Ah) to 9999
  before the fight. The first Return then only warns of the attack of opportunity, and a second one attacks
  ([log](logs/2026-12-27-kits-natural-attacks.md)).
- **Loads and the dice log**: two saves of one party made minutes apart in one area are the hard case (same names, same XP, the
  clock forward). Make the second by a memory edit (`clockset.py`, HP, `setitem.py`) and F5, load the first with F2 (PAGE 1 at 266,87, the
  row at 120,46, LOAD at 252,47), then F9 and LOAD. F9 needs `notegame.py` first: `game.lock` names one game, so of two games side by side
  only the one noted last has quick saves. A load reads `DS:0BC9h` (Wake `0DABh`) as 1, 2, 4, 1; the clock stands still in the 4.
- **What the classes learn by level** ([log](logs/2026-12-31-class-proficiencies.md)): `proffight.sh` and `ravproffight.sh` fight with a party remade by
  `profset.py`, `profcheck.py` holds the log against the game's hit points, `profset.py rows` shows what the helper holds, and `profdice.py` has the switch.
- **Any fight at hand**: `startat.py 0x05 88 32 --run` with [an area fight's script](#foes-in-a-test-fight), or Wake's `ravager-after-ambush` and its robbers.
- **The button**: U, then a click at 156,146 (175,146 when the druid has Turn Undead too). The same place changes back.
- **What to read**: the dice log's line (`Taru becomes a wyvern, healed 15 HP: ...`), the creature's scores (12 and 12 as a beast) and the map
  thing (Shattered Lands DS:6694h + 32 a member): +18h the picture, +12h and +13h its size. FFh FFh there: the picture isn't loaded, and nothing is drawn.
- **Try it standing still, facing each way**, not only just after a walk: the first build drew nothing in that case.
- **Held foes keep the turns the party's** (effect 34, Paralyzed, on each): but the game then gives them no saving throw, so free the foe a sting
  or a spell is tested on. Several games side by side and a member's numbers before and after: [the script](logs/files/2026-12-26-shapeshift-drv.py).
- **The change is an animation** of about 1.1 seconds. Read the thing's picture and step (+18h, +17h) every few milliseconds from the click: 8610 to 8689 while
  it runs, then the beast's own. A wait of 3 to 4 seconds is the helper's limit: the animation did not run.
  [How the change was looked over](logs/2026-12-26-shapeshift-animation.md): sheets of every druid and beast from
  `shapechange/make.py --sheets`, then films at 30 frames a second laid out frame by frame.
- **Walk a step or two first in one of the tries**: a druid that walked and then changed in the same turn stood 4 pixels aside when it was itself again. Compare
  its feet (+9, two words) before the change and after the change back.
- **A Shapeshifter's change is free but once a round**: pass the turn (G) before the way back.
- **The change back once more**: the three changes a day are counted in saved long 17; write 0 there for more.
- **Dice log restarted for new Loader code**: `sh -c '. ./env.sh; python3 session.py stop $WORK/dice.pid; cd ../obsidian-edition; start_dice' /full/path/playtest/x.sh`
  (env.sh finds the kit by the script's own path, so sourced from a bare shell it takes `/` for the repository).

### The same fight many times, for a balance question

How [Shapeshift's balance](logs/2026-12-26-shapeshift-balance.md) was played: a script read and wrote the game's memory, four to six games side by side.

- **New dice for each fight**: every load of a save rolls the same dice. Write a random number to the game's seed, the 32 bits at DS:4122h, before the fight.
- **`startat.py`'s boxes stay** round the leader and put the foes down again at the next step into one. Take them away once the fight is on
  (its `take_boxes`). Its scripts hold 32 bytes, room for one foe: raise `ROOM` in a copy for two.
- **A defeat's own flag**: SL's word DS:116Ah, the sequel's byte DS:13FBh, up from the last fall until the main menu. Don't judge a defeat by the
  members' statuses: just before the defeat window the game stands everybody Out Cold up with 1 HP. For a quick defeat put each member to 1 HP and
  pass their turns ([the log](logs/2026-12-30-fight-summary-defeats.md)).
- **A loss without the party's defeat**: give the member 1000 HP more and count the fight lost when its own HP are gone. Not 9000: the dice log then
  leaves out the lines with its HP.
- **Look at every fight's log before counting it**: the foes in the round's order must be the ones asked for, and a win needs a foe killed.
- **What the member wears**: play the same test on an unchanged member too. An acid test on Cermak proved nothing at first, since he wears no armor.
- **In Wake of the Ravager** put the foe down the same way (`startat.py --rav`) and start the game afresh after some 20 fights: with the street full of bodies
  no more foes come. A member with spell slots left casts under Computer Control and steps back to do it, so empty the slots for a test of arms.

### An archer's shots

- **A Computer Control archer in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).
- **An archer's shots and its turn** (logs/2026-11-14-quiver-turn.md): `shotinfo.py [MEMBER]` lists
  the foes on the screen with their places (click about 10 pixels above the feet in attack mode);
  `turnwatch.py MEMBER SECONDS`, started in the background just before the click, prints each
  change of whose turn it is and the member's turn bytes. **An attack command spends the turn
  unless it kills its target**: against one still standing the turn passes after the shots
  whatever is left; a kill with attacks left keeps it (walk, ready, strike again). For a kill on
  demand, `foeset.py C hp=1`. **Arrows set in memory must be set before the fight starts**
  ([arrows in memory](RESEARCH-MEMORY.md#items-in-memory)). With no arrows at all, a click on a far foe
  with the attack pointer says "Out of ammo" and puts the walk arrow back; the next click walks the member up
  to strike with its melee weapon (logs/2026-12-23-empty-quiver-label.md). Wake of the Ravager bars
  the attack pointer instead, and a stack made 0 in memory still shoots there. A held foe's label is "Hits" whatever the weapon: free it (its effect 34) to
  compare numbers.
- **Readying arrows in a fight** (logs/2026-11-14-quiver-turn.md): on the member's turn, I, then
  the quiver (66,26) and a backpack cell (195,26) by clicks; another member's arrows: its portrait
  (20,63 the second), its quiver, the archer's portrait (20,104 the third), the archer's quiver
  (a same-kind stack merges). Escape, then `pointer.py attack` again: **closing the inventory leaves
  the pointer in walk mode** (DS:11B8h 1), and a click then walks. **A stack made in memory
  (`npcitems.add_to`) never shoots**: test readying with the game's own items. After a volley at a
  target still standing, a second shot at it that turn does nothing even with arrows readied (not
  yet understood).
- **An archer's test fight in one step**: `sh tofight.sh N` loads `fountain-user`, gives Ester N
  arrows (`setarrows.py MEMBER N`, before the ambush starts), starts the fight, holds every foe and
  passes to Ester's turn; the Templar is at screen (240,144). `ammodump.py` prints the archers' item
  records. **The floating arrow count** (the quiver's) shows for about a second in `shot.sh` grabs
  half a second apart (crop round the figure and montage them).
- **The large dice in the item box**: I on the fight's first turn opens the member whose turn it
  is; a portrait (20,104 the third) shows another; a right-click on the right hand (66,92) opens its
  item box (crop `-crop 110x80+70+60`, scaled 200%). The inventory's weapon block (Ester's bow and
  two long swords, its worst case) ends at y 162 and the panel's stone at about 176: no room for
  more lines. **No weapon name is wider than "+1 Shadowseeker"** (82 pixels, the panel's whole 82;
  "+3 Dag's Dagger" the same; measured in the game's font, `art.GameArt(GAME).font`).
- A weapon or a rule tried in a fight by a memory edit (a weapon put on a member, a named weapon, a
  shot with a weapon put in memory with `setitem.py`, melee reach, grand mastery, a rule by size):
  [items in memory](RESEARCH-MEMORY.md#items-in-memory) and [fights and foes in
  memory](RESEARCH-MEMORY.md#fights-and-foes-in-memory).

### The chance to hit against the swing

- **The chance to hit against the swing** (logs/2026-11-17-hit-chance.md): from `fountain-user`
  (nobody held, so the d20 counts), on a party turn `sh tabhit.sh` presses Tab, prints the dice
  log's `Chosen with Tab` line (the Loader's prediction), presses Return and prints the attack's
  lines (`needs N+`, THAC0 and the target's AC); `tabhit.sh 1 nohit` only chooses. `python3
  hitcheck.py [ATTACKER]` prints what a number is made of for every enemy (the squares between,
  the target's facing, the AC from the front and from behind, THAC0 by weapon); it is not the
  session's Loader, so it has no dance, Wild Fighting or AC gap (Ester read 1 off there while the
  Loader agreed with the game). The fountain's party: Lex 0 (short sword, bow), Jenna 1 (two long
  swords, bow; hides as a Stalker), Ester 2 (two bone long swords, bow; a Battle Dancer), Seneca 3
  (Shadowseeker +1, Hayneedle +1, sling; hides). The Templar there wears a Ring of Protection +1
  (AC 4, 5 from behind) and bone brigandine; the Guards are AC 10.
- **What the fountain's fight showed of the game's attack**: the weapons swing in the order of the
  creature's item list (the left hand's often first: Seneca's Hayneedle, Jenna's obsidian sword),
  and that first one is the backstab; `REAR_FRESH` (#116) judges each swing's "from behind" on
  its own; a target's facing (a byte a creature at +5Bh of the round's segment, FFh for none) is the
  way to its round's first attacker, 0 north and on clockwise.
- **A shot on a turn where Tab was pressed**: Tab scrolls the view to the chosen enemy by DSCLOG's
  pan, which `state.py`'s camera doesn't show, so a click worked out from the camera misses. Take
  a grab (`shot.sh`, the panel hidden with `panel.sh hide`: it covers the bottom right) and click
  the figure about 8 pixels above its ring, with `pointer.py attack X Y` first (X, Y bare floor).
  **Move the pointer with `xdotool mousemove`, never with a click on the floor**: with the walk
  arrow a click walks the member and spends its Move.

### The chance to hit under the pointer

- **The label against the swing** (logs/2026-11-18-hit-chance-hover.md): from `fountain-user` on a
  party turn, `sh hoverhit.sh C [attack]` puts the pointer on enemy combatant C's figure (the walk
  arrow, or the attack pointer), prints the label the Loader floats over it (`hoverlabel.py`,
  which reads the text back from DSCLOG's slot by its ink mask), clicks and prints the attack's
  lines. `hoverlabel.py X Y` or `foe C` only moves the pointer and reads; `watch SECONDS` prints
  the slots whenever they change (a label going, "Miss" taking its place, flicker), started in the
  background just before a click. `hovercost.py SECONDS` counts the map's loop passes and the
  frames shown, `hovercost.py loader` times the Loader's look.
- **Where to point**: `foepos.py`'s place (10 pixels above the feet) is the front figure's where
  two overlap (the game's finder takes the first picture with a pixel there, from the front): a
  back one's head is 22 to 25 pixels above its feet. Between a half-giant's legs there is nothing.
  The thing the game has under the pointer is DS:0BCBh (`hoverlabel.py` prints it).
- **Never bring the pointer to the screen's edge** (x 318 scrolled the view 480 units in one
  probe, and every place worked out from the camera was then wrong): drag the view back with
  `scroll.py`, the pointer in the middle first.
- **What a very slow computer does to the log**: stop Recompiled's thread named "game" with ptrace for 20 seconds as soon as a "hits" line comes. The hit
  points of a blow come off about 0.6 s after its damage roll (logs/2026-12-30-small-log-finds.md).
- **To end a fight at a chosen moment**: write 1 (the party's side) to each foe's side byte (`CREATURE_SIDE`). It ends when the turn's next action does.
- **A window that closes with a flash on a slow computer**: slow only Recompiled's thread named "game" (ptrace, run 5 ms, stop 15 ms) and film. A death by
  poison on demand, and Look's picture limit: [the log of 30 December](logs/2026-12-30-log-order-and-look.md).
- **After restarting the dice log in a fight** its Loader has not seen the round's dance, Wild
  Fighting or the AC gaps: a Battle Dancer's number is 1 off until her next dance. Compare on
  another member, or wait a round.
- **A click that walks a member out of Move** opens END <NAME>'S MOVE (no label then: a menu is
  up); Escape closes it and a click on a foe next to the member still attacks.
- `panel.sh hide` can print "panel hidden" with the panel up and empty: look at a shot, and press L
  by hand (`xdotool key --window W l`).
