# Fights for a test

Part of the [playtest guide](PLAYTESTING.md): read its [startup procedure](PLAYTESTING.md#startup-procedure) before any play. The ten rules
below hold for every fight. The recipes after them are for one job each.

- [Which foe does what](#foes-in-a-test-fight): held foes, one foe alone, spells, backstabs, the hour's rules
- [A whole fight played by the game](#a-whole-fight-played-by-the-game) and [the same fight many
  times](#the-same-fight-many-times-for-a-balance-question), for balance
- [What the classes learn by level](#what-the-classes-learn-by-level)
- [Archers](#an-archers-shots), and the chance to hit [against the attack](#the-chance-to-hit-against-the-swing) and [under the
  pointer](#the-chance-to-hit-under-the-pointer)
- [Films of every pose](#every-pose-of-a-figure-on-film) and [a druid in a beast's shape](#a-druid-in-a-beasts-shape)
- Wake of the Ravager: [its fights](RESEARCH-RAVAGER.md#its-fights)

1. **Story fights: once the fight is on, run `sh fightout.sh`.** It sets every foe to 1 HP (not the arena's prisoners) and finishes the
   fight through the party's turns, so the game's scripts see every kill. Each turn it presses Tab and Return, clicks messages away, and
   presses E (END TURN) for a member with no Move left. A Tab and Return loop of your own stalls on that member.
   - It refuses to run with no fight on. `fountain-user`'s ambush needs Pehtucl's speech clicked away first: five clicks on it (`click.py 160
     30 left`, 3 s apart) start the fight.
   - **"DONE" between waves isn't the end**: `fight_on` is 0 for a moment between two waves. If another comes, run it again.
   - Under a short `timeout` it leaves the END TURN box up and the fight half done: run it detached.
   - Its variables: `PT_NO_EDIT=1` edits nothing, `KEEP_HP=1` keeps the foes' hit points, and `HEAL=1` heals the party each pass.
2. **Never `killfoes.py` in a fight a script waits on.** The scripts don't see kills made in memory (in the arena, none of the Announcer's
   lines). It is only for fights that no story depends on, and the fight still needs its turn ended.
   - It kills friendly people and those the scripts wait on too ([the maze](logs/2026-12-22-isles-helm-and-talks.md)). It leaves the dead
     standing at 0 hit points, so a layout's `gone` never holds after it.
   - To kill one foe by name where the story doesn't matter: `aging.kill` (never save).
3. **The arena sends waves.** After one fight ends, messages, then another fight: run
   `fightout.sh` again until the wave messages stop (a YES/NO question ends them).
4. **Whose turn**: `state.py`'s `turn` (0-3 the party); never guess from sleeps. Act only on party
   turns; enemies act alone.
5. **Movement**: a member with no Move left can't reach anyone, and a click then opens its END menu or does nothing. **Move running out
   doesn't pass the turn**: END <NAME>'S MOVE opens and waits, and shows what is left ("Move : 12"). For a test that needs reach raise the
   Move in memory first ([the turn's movement word](RESEARCH-MEMORY.md#fights-and-foes-in-memory)), restore it after, and never save while
   it is raised.
   - **F10** takes the move back, with no menu up (Escape closes the END menu first): the member stands where its turn began with its points.
     More: [walking square by square and F10](RESEARCH-MEMORY.md#walking-square-by-square-and-f10).
   - **An attack ends the member's turn, unless it kills.** (Jenna's turn once ended on a kill all the same.) For "walked out, killed, F10" put a
     foe at 1 HP on the last step's next square (`foeset.py C hp=1`, autosave off), then Tab, Return, F10.
   - **A click on the square behind a figure is a click on the figure**: its END menu, or an attack on a foe that ends the turn. A walk test
     leaves out the two squares north of anyone.
   - **A walk can begin a second or two after the click**: wait for the member's place to change before you wait for it to stand still.
   - **The view** follows a member that walks out of it ([dragging it in a fight](PLAYTESTING.md#the-view-in-a-fight)). The party's squares on
     the walk map are DS:0546h (x, y a member; 129, 99 for one with none).
   - **G puts the member on Guard** with no menu up, in both games: a loop that presses G on each party turn guards the whole party. In
     `fountain-user` Pehtucl walks up within two or three rounds, a quick case for a Guard or a walk-out test. The may-react bytes (`(load +
     3931h) * 16 + 231h + creature`) hold the blows left, the top bit the Guard ([log](logs/2026-12-09-guard-strikes.md)).
6. **Spells**: USE (24,17), the level page (LEVEL at 196,171), the icon, then the target. Check the dice log for the spell's line before you
   go on. The detail: [casting spells for a test](PLAYTESTING-SPELLS.md).
7. **Shots**: a bow is used only against a foe not beside the archer. With the walk pointer Tab and Return walk the archer up to strike, even
   from afar. To shoot: on the archer's turn `pointer.py attack`, then a click on the foe's figure 10 pixels above its feet (`foepos.py` lists
   each living foe's place on the screen). It needs a clear line, a target in range, and a readied missile weapon with ammunition in the missile
   slot. More: [an archer's shots](#an-archers-shots).
   - **An attack on an object** (the fountain, a junk pile) ends the member's turn with no walk, no blow and no line in the dice log. Behind a
     wall it says NO PATH FROM HERE, and on bare floor the attack click does nothing ([log](logs/2026-12-12-attack-an-object.md)).
   - **Being shot at**, for a test of what arrows do to the party ([log](logs/2026-12-08-thri-kreen-missile-dodge.md)): in `fountain-user` the
     Arena Guards shoot from afar. Edit the party first (`foeset.py N ... hp=200`, autosave and quick saves off), hide the log's panel, click
     the speech away, and pass every party turn with `passto.sh 99` (it never reaches turn 99, so it passes until PASS_LIMIT).
     For sling stones, make the guards' bows slings first (`setitem.py ITEM 64`, the items from `npcgear.py`'s people); with a chatkcha they use their
     sword. In Wake, `ravsetitem.py ITEM 705::2` on every melee weapon the foes hold ([log](logs/2027-01-01-juggling-close-quarter.md)).
8. **Playing the party's turns to a member's.** Which tool:

   | Tool | Does | Use it for | Watch out |
   |---|---|---|---|
   | `passuntil.sh N` | passes turns to member N's through each END menu (a click on the figure, the menu checked by its pixels, then E) | the safe default when the party should only wait | stops "member N off screen": drag the view first (`scroll.py`) |
   | `toturn.sh N` | Tab + Return for each member's turn, E when a turn stays up (no Move) | getting to N with the party fighting | E with no END menu opens the Effects screen (closing it leaves the view at the map's corner) |
   | `PARTY="A\|B\|C\|D" sh untilturn.sh NAME` | Tab + Return for the named members, messages clicked, foes waited out (a member not in `PARTY` is waited out too, for ever: with `fountain-user` give `PARTY="Lex\|Jenna\|Seneca"`, 2026-12-20) | the same, by name | keeps pressing Tab on a member with no Move left |
   | `passn.sh N` | passes N party turns by the END menu, dragging the view to each member | a party spread out | as passuntil.sh |
   | `fightout.sh` | finishes a story fight ([rule 1](#fights-for-a-test)) | ending a fight the scripts watch | a fight whose foes must live needs `KEEP_HP=1` |

   - **By hand**: `memberpos.py N` gives a member's figure on the screen. A click there opens its END menu, and E in that menu ends the turn. E with
     no menu opens the Effects screen (Escape closes it).
   - **Hide the combat log's panel first** (`panel.sh hide`): a figure low on the view stands under it, and the click lands on the panel.
     `passuntil.sh` says "no menu for N" and GAVE-UP then.
   - **With the party stacked on one square** `passn.sh` may not find the figure: walk the member off until its Move is 0, click its figure and
     press E in the END menu.
   - **A Stuck or Paralyzed member's turn opens with its END menu up**: E ends it, Escape closes it to act. So does the turn of a member with no
     Move left at its start, where `untilturn.sh` presses Tab for ever: use `passuntil.sh` ([log](logs/2026-11-23-ravager-weapons.md)).
   - **A member held by a foe's Hold Person has no turn at all**: `passuntil.sh N` for that member passes turns until the party is defeated.
     Check `effects.py` for 34 on it first. Rainbow Pattern does the same: each creature in it saves at its turn's start, and a failure skips
     that turn at once.
   - **Tab and Return sent with `xdotool key --window` can stop reaching the game** once another window has taken the focus: one real click on the
     game first (`xdotool mousemove --window W 265 15 click 1`) brings them back ([log](logs/2026-12-12-hoods-and-caps.md)).
   - A turn passed can come straight back (the round's last but one, then first in the next): check the round's order in the dice log.
   - `stepfight.sh` from the arena's gate clicks south until the fight is on.
9. **"target AC" in the dice log** is the AC the game uses for an attack: check it against
   `gd.counted_ac` (`acs.py`) whenever the foes seem to hit too often. A test fight that
   goes badly: `healparty.py` puts the party's hit points back in memory (never save after).
10. **R, F10 and Alt in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).

### Foes in a test fight

#### Who fights, and with what

- **Who is in a fight** is what the dice log's "Round 1:" line lists. A fight can begin with only the party in it, so
  for a test that somebody attacks, find their name there and let their turn come (logs/2026-12-23-caught-thief.md).
- **"HP 1/1" in Look after a fight** is `hp.py 1`'s work (fightout.sh runs it): it lowers everybody past the party, foe or not.
- **The tools count AC with the Options' rules** (`live.py` reads `settings.json`: *Helms give AC 1* and the
  like, on by default; logs/2026-12-08-chitinward-spread.md).
- **An item nobody may use**: ask `canuse.py` about the party before suspecting the item. The kits forbid too, and a party of a Spellarcher, a Battle
  Dancer, a Poisoner and a druid can use no shield at all.
- **Where a creature not of the party keeps its things**: as the party, worn things in its first item
  list (+08h, the one the AC routine counts), weapons in the second (+0Ah, the ones it fights with). A
  survey (each creature's three lists, each item's slot and type, against `pickpocket.list_for`) shows
  any out of place: Kalzith's robe, cloak and quarterstaff were, 2026-12-14. The game caps no AC (a Look
  box read -11).
- **Take an item or an aim off the pointer before a Computer Control fight**: the computer's turn waits for as long as it is there, in both games,
  and it looks like a freeze ([log](logs/2026-12-24-playthrough-recompiled.md)).

#### One foe alone, and holds

- **One foe's AC or attacks out of several** ([log](logs/2026-11-18-champions-gear.md)): name the foes apart in memory (`foeset.py C name=S`; the
  champions are all "Champion"). Put the others at 1 HP and the one wanted at 200 (`foeset.py C hp=N`, by the combatant number that `foeset.py`
  lists), then `KEEP_HP=1 HEAL=1 sh fightout.sh`. The party kills the rest and then attacks the one, each line with its "target AC". Never save
  after.
- **One foe's attacks on the party** ([log](logs/2026-11-18-champion-chill-arrows.md)): name the foes apart as above, Paralyze every other foe
  (`foeset.py C eff=34`), put the one wanted at 200 HP, then run `passn.sh 1` and `healparty.py` a pass at a time until the dice log has its "NAME
  attacks" lines. In the champions' bout the elf is combatant 45. **The dice log's HP lines can lag a hit** when two hits land close together:
  add up the "hits for" and spell damage lines, not the "now N/M HP" ones.
- **Seeing foes attack, without killing them** (logs/2026-11-05-champions.md): not `fightout.sh` (it
  puts every foe at 1 HP); pass the party's turns instead (rule 8), stopping once the dice log has N
  more "attacks NAME" lines (`passmiss.sh` does it for a miss, then drags the view and takes a
  shot). Between waves click the messages and walk about in the arena (staying brings more fights).
  It can lose the whole party ("YOUR PARTY HAS BEEN DEFEATED"; a level-1 party loses to the
  champions): have a save to go back to.
- **The ambush defeats the party when turns are only passed** (from `fountain-user`: a Templar's Hold Person, the archers). Paralyze every foe
  first (`foeset.py C eff=34` on each, 17 to 47 there; more come as the guards are sent), and free one with `addeffect.py del C 34` to watch its
  turns. Do the same to archers who interrupt a caster every turn. Paralyzed foes also fail every save, which is a failed save on demand.
- **A hold made in memory lasts only until a real one reaches the foe** ([log](logs/2026-11-20-paralyzed-ends-oddity.md)). An effect put on a
  creature that has it already takes the old record's place, with the new spell's time. A Hold Person or Rainbow Pattern's area on a held foe
  therefore gives the hold a timer, and the foe acts again when it runs out (the dice log: `..., in place of the one it had`, later `Paralyzed
  ends on`). Keep holds and areas off foes that must stay held, or run `foeset.py C eff=34` again after.
- **With the whole party Paralyzed and the foes held, the game plays the rounds through in a blink**
  ([log](logs/2026-11-20-round-one-oddity.md)): one round after another, 60 seconds each on the clock, every turn skipped, until a hold ends. The
  dice log says `Rounds 4-5 go by at once: no one in the fight can act`.
  - **Holds without a timer on both sides never end by themselves.** The blink then runs at about 190 rounds a second and the dice log's ring
    overruns ("N rolls came too fast to record"). `state.py`'s `turn` stays the same, so nothing that waits for the turn to change fires. For a
    short burst take one member's hold off within a second of passing the last free turn.
  - **To get the whole party held for real**: Lex's Rainbow Pattern (`spellsetup.py 0=9 2=9 50`, wizard level 4, the only icon 176,59) at the floor
    among the party (158,148), and a second one the next round if he is still free. Then run `passn.sh 1` a pass at a time until all four have an
    effect 34. Three loads of three had all four held within four rounds. The pattern lasts 2d3 rounds.
  - The helper keeps the fight and the round it is in: `symread.py initiative_fight initiative_round` (the first word of each).
- **Held foes are hit automatically, for normal damage** (the rule `held_hit`, always on; the dice log's `Paralyzed: hit automatically`). So a test
  of a to-hit roll needs a free target. A Paralyzed target fails every save with no save line: free it first (`addeffect.py del C 34`) for a test
  of a save.
- **Somebody immune is spared with no save, and the dice log says why** (`dsloader/immunity.py`, for spells aimed at one target;
  [log](logs/2026-12-08-spell-immunity-lines.md)).
  - Hold or Charm Person on a thri-kreen or a monster: `... is a thri-kreen, not a person -> unaffected`. The game takes races 1 to 7 only. For a
    test set a foe's sheet race (+18h) to 8 in memory.
  - Free Action, WIS or INT 19 and more, undead, a Minor Globe, a 5th-level fire cleric: `foeset.py C eff=21` (Free Action), `eff=26` (Englobed),
    `race=9`, `cls=3,0,0 lv=5,0,0`. WIS is the creature's +22h + 4.
- **Never delete an effect with a timer** (a real spell's Paralyzed) and play on: `addeffect.py del` leaves its timer in the event queue, and the
  game hung at the next foe's turn. Delete only effects that foeset or addeffect put on (handle 200 and up, no timer).
- Foes and effects written in memory (`foeset.py`, `addeffect.py`, `effects.py`, `kinds.py`, a
  foe's saves, level and class, Psionic Blast without a blaster, held targets on any roll):
  [fights and foes in memory](RESEARCH-MEMORY.md#fights-and-foes-in-memory).

#### Backstabs, hiding and a Poisoner

- **Seneca's backstab round on demand** (logs/2026-11-19-backstab-str-line.md): from
  `fountain-user` with every foe held, `passuntil.sh 3`, the Templar (41 HP) freed (`addeffect.py del 25 34`),
  Tab + Return: she backstabs only when the dice log has both `hides in shadows ... -> hidden` and
  `moves silently ... -> unheard` (about half the loads; `heard` or `seen` gives plain attacks), so
  loop the load until the dice log has `BACKSTAB`. Her round is the Hayneedle (left hand) first,
  then one or two Shadowseeker swings, **all in one call of the attack routine**: a later swing's
  frame shows what the first left behind.
- **An ordinary attack from behind on demand** (the same log; a memory edit, never save): the
  game's from behind is the target's facing byte (segment DS - 4356h + 37BDh, **+5Bh + creature**,
  the creature's number, not the combatant's; 255 none yet, set by the first attack on it) equal to
  the attacker's direction to it (DS:494Ch after the attack, also the attacker's creature +38h).
  Let the member attack the target once, read DS:494Ch, write that into the target's facing byte
  before the member's next turn (standing where it was), and its next round is from behind.
- **An attack's frame** (the same log): a copy of `rolog.py` (in the scratch folder) printing
  `e.parent_local(-N)` under each dice-log line with ` attacks ` in it gives the attack routine's
  locals at the roll: [BP-20h] the THAC0 before [BP-8] (the weapon's and specialization's), [BP-1Ah]
  from behind, [BP-24h] the backstab, [BP-22h] the attack's number in the round. The way to tell a
  wrong THAC0 from a log that only names a part wrong.
- **Seneca is a Poisoner**: the first melee hit of each of her weapons in a fight also poisons (10, no save for a held target: `is poisoned by the
  hit`), about half a second later. Her Hayneedle is in the left hand and Shadowseeker in the right. To check a weapon's damage free the target
  or use a member who isn't a Poisoner, and read the "hits X for N" line.
- **Hidden members** (logs/2026-11-05-fight-test.md): Cilla, thief level raised to 12 in memory,
  hides at 95. Hidden, Tab + Return walks the thief up and backstabs; it is drawn solid from the
  blow on. The see-through drawing: [see-through figures](RESEARCH-PICTURES.md#see-through-figures).
- **A hidden member who waits** (logs/2026-12-27-hidden-thief-waits.md): W waits, G guards, Tab then Return attacks, in both games.
  Nobody hides with an enemy beside them, so kill those in memory first; `RAV_STEALTH_ROLL=1` to `ravdice.py` hides Wake's thief every time.

#### A creature's spells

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

#### The hour's rules, lights and birthdays

- **A rule of the hour in a test fight** ([log](logs/2026-12-06-day-night-rules.md)): `gameclock.py HOUR` moves the game's clock (a memory edit, never
  saved) and prints the KIT_OUTDOORS byte that the Loader writes a second later: 10h night, 20h a map open to the sun, 40h dark, 80h starlight from
  00:00 to 03:00. The slave pens at 23:00 give 70h, at 01:00 F0h.
  - **The night's `-1 moonlight` and `-3 starlight`** need an attacker without infravision: `fountain-user`'s Ester is an elf, so make her race 1
    in memory (sheet +18h) for the shot. The Templar carries a lantern: write his `WORLD_PROFILES` byte 0 for an unlit target
    ([log](logs/2026-12-09-night-visibility.md)).
  - **By starlight a shot at an unlit target isn't made at all**: the click does nothing while the pointer still shows its chance. Write the byte
    82h (lit) and the archer shoots. A thief or a ranger with Night Vision shoots there all the same, so use another class for the refusal
    ([log](logs/2026-12-28-night-vision.md)).
  - **In the sequel** `WORLD_PROFILES` is at the tail + 624h (SL's + A46h), and a map thing's number is not its creature's (the opening's Draxans:
    things 21-27, creatures 31-25). Click once into the window with `xdotool` first, or `ravclick.py` can't move the pointer.
- **A band's light** (`npclights.SL_BANDS`, `RAV_BANDS`: one in three of a kind's people carries one): the Tyr ambush's three Draxans (object 204)
  give one torch, and the warrens' six thugs (`warren-gate`, object 64) two. A bearer gets its profile byte only while its picture is loaded, on the
  screen or near it: walk up to it before you read.
- **The opening show's Defiler** (`npclights.SL_SHOW`, [log](logs/2026-12-13-opening-defiler-torch.md)) is creature 6, object 296, side 1, while the
  party's leader stands on side 4 (`rings.SIDE_NEUTRAL`) for the whole show. If he dies, `bodyitems.py` straight after lists his Bone Dagger and
  Torch (thing 306).
- **A birthday in the dice log** (logs/2026-12-16-tyrian-birthdays.md): `tyrcalendar.birthday_clock(tyrcalendar.birthday(NAME,
  RACE))` is the clock of the first one; `clockset.py` to it less 300 s (a long jump, no birthday), 2 s, then to it
  plus 60 s (a steady look across it: the line). Either game (`--sequel` for Wake of the Ravager). A talk box or an
  open screen stops the clock, so write twice rather than wait. A memory edit: never save after.
- **A Cloak of Fear in memory needs its one charge** (`addeffect.py N 18 110 1`, `ravkeys.py effect N 36 168 1`): with 0 it never
  wears out, and two wearers frighten each other for ever, which looks like a freeze ([log](logs/2026-12-23-three-original-faults.md)).

#### Special fights

- **The arena's opening show, either way** ([log](logs/2026-12-14-celgor-replaces-kalzith.md)): edits before Round 1 are lost, because the bout
  makes its fighters afresh. From "Watch and enjoy" on, run a loop that holds one fighter's HP by name: the Rampager at 1 for Celgor's win, or the
  Defiler at 1 (side 1 only, after the Loader's 45) for his death. A dead creature's object reads 0 at once, so tell a fighter by its creature
  number after. The show's end (GPL 2) counts in number 139, and the outcome is number 138 (`gameflags.py n138 n139`). A script's walk (`3Ch`)
  needs the creature near the party and its field 75 set to 8 first, as script 2 does Semyon's: one put back 18 squares off never moved.
- **The two braxat in Draj's arena after the war** (logs/2026-12-25-draj-braxat.md): a raised save after the war, day (`gameclock.py 10`),
  `startat.py 0x2A 30 12`. At Papan's menus answer "We're looking for a fight.", "We'll fight your braxat.", "Yes. Open the gate!", click her
  words on, then `camera.py 330 330` and a click at (158,110) with the walk arrow: the party walks out, and the braxat come and talk. A visit
  before the war needs `pens-after-arena` (a bout) or `temple-saved` (nothing but the old Announcer in his box: `pointer.py look`, then
  `camera.py 330 0`; with the walk arrow up the view stays where it is). `whereis.py` doesn't list who speaks from the box.
- **A thrown weapon's power in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).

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
- **A turn that stands for 14 seconds with no change** is a bug: note it, then press E for the turn.
- **To leave a fight half won** (some foes dead, some alive): end turns (Q, then E) until the leader's own turn, then
  `startat.py AREA`. The fight stays on in the new area. [Hours and shifts](logs/2026-12-22-hours-and-shifts.md)
- **Before each jump back to a layout** clear its roll and ready flags: `startat.py` skips the map's exits, so an encounter would come only once
  ([what a jump does not do](PLAYTESTING.md#getting-the-party-there-startatpy)).
- **Check that the landing square is floor**: a jump into a wall shows the party there with an hourglass and no key
  moves it. The squares with value 0 in the layout's `grid` are floor. The grid is a list of `[column, row, value]`: read it into a dict by
  (column, row). On the giants' isle the gardener's stairs are columns 48-51 (`startat.py giants-isle 49 28`).
- **A rested party without resting**: write each slot's most over its left count (`SLOTS_LEFT` + 1Eh x member + level).

### Every pose of a figure, on film

`figfilm.py record DIR` films a fight that is on, and `figfilm.py check DIR FOE=ART` lists which of an Isles figure's 26 pictures the game
drew and how many of their pixels match the art ([what a map thing's record holds](logs/2026-12-22-figures-on-film.md)). ART can be a picture's
number in the Loader's copy of the game's objects instead (`check DIR Wyvern=8602`).

- **Put three to five copies of the figure round the party in a test layout**, each with its name: two or three some squares off (the walks), one
  straight above a member and one straight below (the attacks to the front and the back). A walk toward and away wants a passage three squares
  wide: Draj's pyramid has one at columns 91 to 93, rows 50 to 73. A foe goes for the nearest member.
- **In Shattered Lands one copy is enough**: in the party's turn `figfilm.py --every record DIR 28` asks the first foe of each name for every
  stance, walk and attack, the hit and the fall, and all 26 come up.
- **The hit and the fallen picture (24, 25) never come up by themselves**: `figfilm.py --fallen record DIR 20` asks for them.
- If a frame is on film but `check` misses it, compare the recorded size with the drawing after trimming transparent edges.
  Remove empty rows at the top and subtract their count from the foot's y to leave the feet in place ([Dragon](logs/2027-01-02-zdragon.md)).
- **Place the copies in the layout.** A place written in memory alone leaves a foe drawn at its old square in Wake until it acts, and in the film
  it seems to vanish. Write its picture's top left (+3, +5) by as much too, as `walkfilm.py` does.
- Click the last box of a talk away first (`click.py 160 30`): a fight that a talk starts waits for that click.
- Stop `record` before a third of its time, when the foes go to 1 HP, or take a longer one.
- In Wake end the last DOSBox by its pid before `ravload.sh` starts another: its window stays on top at the same place, and the film shows the
  old game.
- If the area is missing (`RGN035.GFF`, or the game stops on arrival), read what the start script says: "left out: the area in tyr.json" and why.
- A black shape for an instant as a foe's turn begins is Shattered Lands' signal. Wake paints the member whose turn it is yellow.

**Are the words over figures whole?** ("Miss", a spell's name, the chance to hit.) `textfilm.py [--rav] film OUT.mp4 30` films the recompiled
program's wide view while the fight goes on, and `textfilm.py measure OUT.mp4` counts the frames in which each word is whole, cut or gone.

- It wants a 1930x1113 window at 0,0 on a 1940x1200 display. The picture starts at 5,28 in the window.
- `loadsave.sh`'s clicks miss at that size. At the title hold the button for 0.15 s at picture pixels (957,590), then the first slot (660,270) and
  LOAD (1425,270). For `fountain-user` wait 14 s for the speech, then click its arrow (1430,290) until `state.py` says fight_on 1: a click before
  the speech walks the party off.
- `placefoe.py` puts foes beside the party, `foeset.py N hp=300` and `hp.py 300` keep all alive, and `autoplay.py` plays. In Wake:
  `ravager-after-ambush`, `ravgo.py y 1224`, `ravgo.py y 1232 x 1839`, 3, `ravfight.py tabfight 30`.
- Only one dice log runs from a mod folder: stop one game's before the other's, or its words never come.
- A text stands where the wide view is, not where the game's 320x200 view would be: at a map's edge the two are not centred on each other.

**Does a redrawn figure move as the one it is drawn on?** `walkfilm.py film` plays every walk and blow in one order, in either game, and
`walkfilm.py beside` sets the films next to each other: one build with the game's own body in the figure's place, one with today's pictures,
one with the new. Look at where the body is, not only at the weapon: a long one can push it aside
([why, and how the three builds were made](logs/2026-12-26-weapon-bearers.md)).

**Another figure on a member or a foe that is on the map** needs its animation script as well as its picture, or it plays the old
figure's moves: [what to write, both games](logs/2026-12-26-beast-figures.md#a-picture-alone-keeps-the-druids-own-moves).

**People with two-handed weapons**, for a look at their pictures (jump with `startat.py`): Merzol's three gladiators, 0x29 122 43; Zeefram
and his polearm, 0x2D; in Wake a Draxan with a great sword and a gladiator with a lotulis, `--rav 0x34 30 23`. Those two are neutral until
the creature's side byte (+15h) is 7. [How they were filmed](logs/2026-12-23-two-handed-arms.md)

### What the classes learn by level

- `proffight.sh NAME ROUNDS "MEMBER words" ...` (the sequel: `ravproffight.sh`) loads `fountain-user`, remakes its members with `profset.py`, and
  fights until that round with every foe at 400 hit points ([log](logs/2026-12-31-class-proficiencies.md)). The dice log is then in
  `$WORK/prof/NAME.txt`.
- `profcheck.py LOG` holds that log against the game: each attack's needed number, and each hit's damage.
- A multiclass kit needs its race too: `profset.py M race=4 cls=2,13 lv=9,7 kit=1 enemy=5` is a Rescuer ([log](logs/2027-01-01-rescuer-tend-wounds.md)).
- `profset.py rows` shows what the helper holds for the fight, and `profdice.py` has the Options tab's switch at hand.
- **Strong Draw** is rolled for every arrow, with a score made by `profset.py`'s `scores=` ([log](logs/2027-01-01-strong-draw-every-arrow.md)). In the
  sequel `ravfight.py shoot [SECONDS]` shoots a missile on every party turn at a foe not beside the member: arm the members before the fight with
  `ravsetitem.py`.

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
- **An archer's shots and its turn** ([log](logs/2026-11-14-quiver-turn.md)): `shotinfo.py [MEMBER]` lists the foes on the screen with their places:
  click about 10 pixels above the feet in attack mode. `turnwatch.py MEMBER SECONDS`, started in the background just before the click, prints each
  change of whose turn it is and the member's turn bytes.
- **An attack command spends the turn unless it kills its target.** Against one still standing the turn passes after the shots, whatever is left.
  A kill with attacks left keeps it (walk, ready, attack again). For a kill on demand, `foeset.py C hp=1`.
- **Arrows set in memory must be set before the fight starts** ([arrows in memory](RESEARCH-MEMORY.md#items-in-memory)).
- **With no arrows at all** a click on a far foe with the attack pointer says "Out of ammo" and puts the walk arrow back. The next click walks the
  member up to attack with the melee weapon ([log](logs/2026-12-23-empty-quiver-label.md)). Wake of the Ravager bars the attack pointer instead,
  and a stack made 0 in memory still shoots there.
- **A held foe's label is "Hits"** whatever the weapon: free it (its effect 34) to compare numbers.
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

- **From `fountain-user`** (nobody held, so the d20 counts), on a party turn `sh tabhit.sh` presses Tab and prints the dice log's `Chosen with Tab`
  line, the Loader's prediction. It then presses Return and prints the attack's lines (`needs N+`, THAC0 and the target's AC). `tabhit.sh 1
  nohit` only chooses ([log](logs/2026-11-17-hit-chance.md)).
- `python3 hitcheck.py [ATTACKER]` prints what a number is made of for every enemy: the squares between, the target's facing, the AC from the front
  and from behind, THAC0 by weapon. It is not the session's Loader, so it knows no dance, Wild Fighting or AC gap.
- **The fountain's party**: Lex 0 (short sword, bow), Jenna 1 (two long swords, bow; hides as a Stalker), Ester 2 (two bone long swords, bow; a Battle
  Dancer), Seneca 3 (Shadowseeker +1, Hayneedle +1, sling; hides). The Templar there wears a Ring of Protection +1 (AC 4, 5 from behind) and bone
  brigandine. The Guards are AC 10.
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
