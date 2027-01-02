# Casting spells for a test

Part of the [playtest guide](PLAYTESTING.md): read its [startup procedure](PLAYTESTING.md#startup-procedure) before any play. Places are in the
game's pixels (320x200). Wake of the Ravager: [its spells](RESEARCH-RAVAGER.md#its-spells).

### The USE screen

- **To teach spells** ([log](logs/2026-11-08-manual-spells.md)): in `fountain-user`, clicked into Pehtucl's ambush, `spellsetup.py 0=9 2=9 hp=200`
  teaches the spells, fills every slot and sets each of the member's casting classes to level 9. Lex, #0, is the preserver there, and Ester, #2,
  the priest. It prints the pages the LEVEL button will offer (`0 Wizard: LEVEL pages [1, 3]`), and names the spells outside the caster's spheres
  ("cast at level 0"). `hp.py 150` keeps the foes up. Give it the spell's number, not the SPIN chunk (the spell + 1).
- **Cat's Grace out of a fight**, in either game: [the steps](logs/2027-01-01-prime-bonus-and-cats-grace.md).
- **In a fight**: U, or the USE button (24,17), opens the USE screen for the one whose turn it is. Page to the spell (LEVEL at 196,171) and click its
  icon. The screen closes and gives an aiming pointer, with the spell's range drawn as a ring of beads. A click on a figure inside casts.
- **Out of a fight**: U, the caster's portrait (Cermak 66,108), the icon (177,59 the first), then the target's portrait on the same screen (Gerakis
  66,62). The dice log says it ("Cermak gives Enlarged to Gerakis"). No name floats, because the screen covers the map.
- **Check the dice log for the spell's line before you go on.** If none comes, look at the screen: usually a menu was left open, it is the wrong
  page, or no Move or slots are left. Try Tab and Return at the targeting step before you click a figure.
- **The USE screen remembers the spell level page** each caster was last on: the LEVEL button is
  at **(196,171)** (not y 187) and steps 1, 2, ... 5, 1; shoot the page before clicking an icon.
  The arc at (266,171) is RETURN TO GAME. Icons are about 18 apart, five a row: x 176, 194, 212,
  230, 248; y 59, 77, 97; in spell-number order of the spells known at that level (`gd.spell_level`).
  Hover an icon for its name in the bar at the bottom (y 182-194).
  Wake of the Ravager's USE screen: [its recipe](RESEARCH-RAVAGER.md#its-spells).
- **The LEVEL button skips levels with nothing known**, with no slot, or past the cap of the caster's level: Lex at preserver 10 with only 3rd-level
  spells known went from 1 to 3, and at preserver 4 stayed on 1. `spellsetup.py` prints the pages and warns when a human's second class counts 0
  ([the game's rule](RESEARCH-MEMORY.md#spells-and-powers-in-memory)). A stuck button means a caster level of 0 or 1: check what else was written
  to the sheet.
- **The screen opens on the kind with slots**: PSIONIC when a member has no wizard or priest slots. The kind button (CLERIC/MAGE) is at 150,171. The
  first click after U was lost twice: take a picture of the page after each LEVEL click.
- **Quick spells** ([log](logs/2026-12-28-priest-spells-in-armour.md)): a right-click on the top left icon (24,17) opens the last
  spells cast, x 14, 33, 52, 71 at y 12. To fill it for a test, write six words a member, each the spell's number and 1:
  DS:4AFDh + 1Eh a member, Wake DS:445Eh + 22h a member (there it is the leader's: keys 1-4 choose who leads).
- **SPELLS LEFT**: the words and the most are text the Loader writes (`_write_slots`); the casts left are the game's own count, which the helper
  reads as it draws the line (once, about 10 ms after the cast on Dark Sun Recompiled). So the number is right with the Loader stopped too: stop its
  dice log (`kill -STOP`) and cast, to test just that.
- **More casts for a test**: a wizard's casts left are bytes at `game.SLOTS_LEFT["Wizard"]` + 1Eh a member (22h in Wake) + the spell level. All the icons are crossed
  out for the rest of a round in which the caster was hit: end the turn and try in the next.
- **On Recompiled at 1920x1080** (logs/2026-12-30-floating-texts.md; the picture's own pixels, the same in both games): the USE screen's icons are at x 1038, 1132,
  1228, 1324, 1418 and y 340, 438; LEVEL 1146,900; the portraits 510 and 750 by 310 and 620; its arch 1490,895. A cure is cast on a portrait there: the texts over
  figures come once the screen is closed.
- **Clicks that do nothing in DOSBox** while the game's pointer moves: the display's pointer is outside the window (`xdotool getmouselocation`).
  `xdotool mousemove 160 120` before `click.py`.

### Aiming

- **Aimed spells** close the screen and give the aiming pointer, a ring of beads, or a box for an area. Harmful ones are refused on the party ("can't
  cast X there: not a creature that spell can be cast on"). "No creature there" means that the click missed the figure: click lower, on the body. A
  cast that logs nothing but takes a slot was a click beside the figure: aim from a zoomed shot.
- **Touch spells** (record +0Ch 3 or 5: Free Action, Ironskin, Blood Flow, Cure Light Wounds, Remove Paralysis...) keep the screen up and wait for a
  **portrait** (66,62; 112,62; 66,108; 112,108): their icon "does nothing" until one is clicked. Through a portrait even Blood Flow lands on the
  party. Self spells (Minor Spell Turning) cast at the icon's click.
- **In Wake of the Ravager** Blood Flow closes the screen and is aimed at a creature on the map. Spike Growth is aimed at two points, like a wall: a
  click shows its line as a row of dots, and the next one casts it.
- **Touch spells: adjacent only** ("too far away" from two squares, diagonally too): click a floor
  square beside the target with the walk arrow on the caster's turn, then cast in the same turn (it
  worked with Move left) or the next. Moving a combatant in memory (DS:669Dh + 32n) moves neither
  its figure nor what a click finds.
- **Prayer reaches only those near the click**: aim beside the caster, and read the "gives Prayer to" lines for who has it.
- **Range**: Cloudkill at about 230 map units said "too far away"; at 80 it cast. Rainbow Pattern
  and Cloudkill are areas that stay: Rainbow Pattern (2d3 rounds) made Lex, Jenna and Seneca save
  each turn and paralysed some, so aim them away from the party; Cloudkill near the party: raise
  the party's levels in memory first (6 and up only take damage). Flaming Sphere cast at a foe two
  squares off struck the caster; farther off it took a slot and logged nothing.
- **Dust Cloud and Wall of Fog block only under their pieces**: the squares under each copy of the
  cloud's picture get bit 80h on the live walk map (DS:0556h); a line of sight crossing one is refused
  ("no line of sight"), one through a gap between them is not. To test a spell or shot without the
  cloud, clear those bits in memory (squares that read exactly 80h, or E0h with a figure on them).
- **Cancelling an aim**: a right-click while aiming cancels, and passes the turn. **Escape
  while aiming** opens the game menu, and closing that leaves the aim up (the next map click casts at it, and Guard ends no turn till then). Escape on the USE screen is safer. Hold Person's pointer
  stays up for its next target after a cast.
- **A cast that leaves the aiming pointer up holds the turn** ([log](logs/2026-12-15-dwarf-halfling-saves.md)): G then says "Ester GUARDS" again and
  again and the turn stays. `pointer.py walk` first, then G.
- **A foe's race for a test of saving throws**: `foeset.py C race=2 con=17` (the sheet's race is shared by its kind). DSCLOG's `race_save_count`
  counts each racial bonus given.
- A touch spell's miss ("touch attack ... MISS") spends the slot: cast again the next turn.
- **Crossed-out icons**: a caster hit just before its turn ("YOU WERE HIT" in the bar) has every
  icon crossed for that turn, the psionic powers too; plain again the next round. Pointing at a crossed icon still
  shows its name. Clicks on them do nothing, and RETURN TO
  GAME then a map click walks the caster instead. A caster hit before its turn can also fail to
  cast with its icons plain: try again the next round. Archers doing it turn after turn:
  [paralyze them](PLAYTESTING-FIGHTS.md#foes-in-a-test-fight).
- **A caster under a Storm of Vengeance can't aim** (Wake, NO LINE OF SIGHT at every spot tried, 2026-12-29): cast the next spell first, or load again.

### Spheres, slots and what a cast does

- **A spell outside the caster's spheres is cast at level 0** (logs/2026-11-08-touch-level-and-hd.md):
  the USE screen lets it be cast, but its time and damage count only classes sharing a sphere with
  it ("caster level 0", taken as 1): set a class of that sphere in memory. In `pens-after-arena`
  Cilla is an earth druid (Ironskin, Free Action, Quicksand) and K'ratchek a fire druid (his priest
  levels move with the sky: K'ratchek counts as a Wasteland Seer). Out of a fight, U then Cilla
  (108,108), the CLERIC/MAGE button (150,171) switches the spell kind; an aimed summon there did
  nothing (red no-sign). In a fight a summon keeps no effect timer (effects.py shows none) and no
  "lasts" line. The detail: [spells and powers in memory](RESEARCH-MEMORY.md#spells-and-powers-in-memory).
- **Several casts a slot**: Magical Stone gives three throws a casting (the stone pointer comes
  back; the turn ends after the third). With the manual's spells
  (logs/2026-11-09-turn-undead-meteors.md), Minute Meteors gives five casts a slot (the pointer
  comes back after each, as Magical Stone's), each with its attack line (`+2 Minute Meteors`), and
  Flame Arrow one cast for every five levels (2 at preserver 10, 3 at 15, 1 at 9), each 5d6 with no
  attack roll. Click the target once per cast, 4 s apart.
- **An area spell's saves by level, in one cast** ([log](logs/2027-01-02-cloudkill-and-blade-barrier.md)): cast it on the party, each member's level set in memory (the sheet's +24h to +26h,
  in Wake +1Eh to +20h) and their saves too (+37h, in Wake +31h: 1 always saves, 20 almost never). Members beside each other stand in one wall or cloud, and foes needn't be led in.
- **A lasting area's harm comes at three moments**: as it is made, as a creature steps into it, and as the turn of one in it starts. A test of a rule about it follows
  the caster, the one right after the caster in the order and one before, for two rounds (the same log). `PROBE_MOVE` and `CAH_MOVE` are the ROUND's start, not a turn's.
- **A burn or a harm that comes each round** ([log](logs/2027-01-02-acid-arrow-burns.md)): count it on a target that takes its turns AND on a paralyzed one. The game's own
  harm at a turn's start never reaches a creature that gets no turn, so a paralyzed target alone hid the double burn. Wake without one of the mod's fixes: `RAV_SKIP=names` before `ravstart.sh`.
- **Aiming a spell at one foe in Shattered Lands** (the same log): click 2 pixels left of and 4 above `foepos.py`'s place. In Wake, 12 right of and 18 below `ravfight.py state`'s.
- **The mod's new spells** aren't taught by `spellsetup.py`: set the sheet's bits (+45h in Shattered Lands, +3Fh in Wake: 40h Fogbolt, 80h Spook).
- **A foe's sheet in Wake** (the same log): the combatants' table gives its creature, whose record's +4 is its sheet; creatures of one name can have different sheets.
- **A wall in Wake** lies about 20 pixels right of and below the two clicks (the same log): aim at the figures' heads, not their feet.
- **Haste on the whole party** (logs/2026-11-20-open-prs-checks.md): `spellsetup.py 0=9 29`, on
  Lex's turn U, LEVEL to page 3, the icon (176,59), a click on a member: one cast hastes all four,
  each with the Loader's system shock roll and a year. Cast again the next turn, the dice log says `Lex gives Hasted to ..., in place of the ones they had`, with no ageing.
- **Color Spray** (preserver 1, its icon first on Lex's page in `fountain-user`) can catch a
  member beside the figure clicked. **Hold Undead** (preserver 3) aims with the spell's icon as
  the pointer, takes a second click for another target, and logs "lasts N rounds" for each
  landing even on an immune target (then nothing more: no save, no effect). For a level-1 test
  spell: Ester's Magical Stone, `spellsetup.py 2=9`, the priest page's second row, second icon. An
  Arena Guard off the right edge was in reach.
- **Saves in the dice log**: a "cannot save" is the save's -100 (a natural 20 is shown first and
  saves); a natural 1 is shown before it too. Since `save_signed` (always applied, in no switch) a
  "cannot save" fails ([it used to save](HISTORY.md#cannot-save-used-to-save)). Look at the effect
  or the HP, not only the save line.
- **Spells rolling to hit** (logs/2026-11-08-spell-to-hit.md): each missile
  or hostile touch spell has a line `X's SPELL at Y: [touch ]attack d20 = ...` after its damage
  roll; each of Magical Stone's three throws rolls. Hits on demand and a weapon's spell on a hit:
  [spells and powers in memory](RESEARCH-MEMORY.md#spells-and-powers-in-memory).

### The party of fountain-user

- **Without `spellsetup.py`** (logs/2026-11-20-f10-after-spell.md): Ester's level-1 page is Bless
  (176,59), Curse (194), Cure Light Wounds (212), Cause Light Wounds (230), Entangle (248);
  Invisibility to Undead (176,79), Protection from Evil (194), Remove Fear (212), Cause Fear (230).
  **Entangle's aiming box is as wide as half the view** at the ambush's start and took the party in
  wherever it was put (2026-11-21): cancel with a right-click (the turn stays the caster's). Bless
  aimed at a member (Jenna, 170,140) blesses those near ("Ester gives Blessed to Jenna, Ester").
  Lex's: Shocking Grasp (176,59), Erdlu Claw (194), Reflected Image (212, a self spell: cast at the
  icon's click), Friends (230). Hover an icon and shoot to read its name; the first hover after U
  can show nothing.
- **Ester's pages in `fountain-user`** (after `spellsetup.py 2=9`; logs/2026-11-19-final-audit-fixes.md):
  level 1's second row, second icon (194,79) is Magical Stone; LEVEL (196,171) to level 2, whose
  second row's first icon (176,79) is Hold Person (a spell save on a free target).
- **The fountain's fight (`fountain-user`) with ranger enemies opens on Jenna's species-enemy window**: answer it (88,50) before the five clicks that
  let the talk go, or every key after it goes to the window (2026-12-30, [log](logs/2026-12-30-psionic-powers-by-the-book.md)).

### Curses, spell weapons, arrows and turning

- **A curse on a party member, and its cures** ([log](logs/2026-12-06-bestow-curse-remove.md)):
  - **The icons**: Ester's priest level 3 page in `fountain-user` holds Remove Curse (176,97), Bestow Curse (194,97), Remove Paralysis (212,97) and
    Dispel Magic (176,79). Lex's Dispel Magic (26) is the first icon of his level 3.
  - **The click**: Bestow Curse is refused on the party. Make the target's creature +1Dh/+1Eh (a member's 1/0) 2/2, a foe's, for the click, and put it
    back after. It reaches only a square beside the caster. A failed save on demand: Paralyzed in memory (`addeffect.py M 34`) before the cast. Hide the
    log's panel first: Seneca and Ester stand under it there.
  - **What should follow**: the curse has no timer (effects.py: `secs None`), and the member's attacks log `-1 Cursed`. Remove Curse (a touch: the
    portrait) ends it (`Cursed ends on X`). Dispel Magic rolls for the other effects and none for Cursed, and a Bless puts Blessed on beside it. In
    the original game Remove Curse left it, and Dispel Magic and Bless ended it.
  - **Pass turns with `passto.sh N`, not with Q and E**: in Shattered Lands a loop of them stalled on Seneca's turn. Q, E is the sequel's way.
- **Spell weapons (Shillelagh, Flame Blade, Spiritual Hammer)** need an empty hand ([log](logs/2026-12-20-body-weaponry.md)). In Shattered Lands the
  hands are item slots 3 and 10 (`itemedit.py 2 3 slot=22`, `2 10 slot=23`). In the sequel a readied chatkcha or bow in slot 2 also stops the cast
  ("Failed, missile weapon in hand"): move it to the pack on the inventory screen. The spell's weapon then sits in slot 2 and can't be moved while
  it lasts.
- **A foe made undead**: its sheet's race 9 (`ravfoeset.py N race=9`; `foeset.py` in Shattered Lands).
- **Spell arrows** (a Spellarcher): the USE screen on it shows, under its spells, a button for each
  touch spell it knows (Chill light blue, Shocking blue: 157,147 and 176,147 with those two; no
  Burning Hands button); a slow press makes one arrow ("makes one of the shocking arrows in the
  pack (1 of 24 now)") and **closes the screen** (an Escape after it opens the game menu). With
  wooden arrows in the quiver the new stack goes to the pack: swap them in the inventory (quiver
  66,26, a backpack cell). **In the sequel** the same buttons and places ([spell arrows made in
  the sequel](RESEARCH-RAVAGER-RECORDS.md): the party to ADD again at every start, the way out to a fight, the quiver).
- **Turn Undead** ([log](logs/2026-11-08-turn-undead.md)): U, the TURN UNDEAD button at (158,146) with a slow press (out of a fight the thief's purse is
  beside it, at 176), then the aiming box: a click on an undead's figure. Each use ends the turn, and out of a fight it starts one.
  - **The box takes every undead it reaches.** Four Arena Guards made undead stood together off the right edge of `fountain-user`'s view: `scroll.py
    -150 0` brought them on, and one click inside the ring took all four. A turned undead walks off and doesn't attack.
  - **In the pens** Kalzith's pen (`route.py 1592 584`, then `route.py 1560 880`) puts the party beside him for a turning. The guards west of Kurzak's stop
    are behind a wall ("no line of sight").
  - A cleric and undead made in memory (`turnsetup.py`): [spells and powers in memory](RESEARCH-MEMORY.md#spells-and-powers-in-memory).

### Psionic powers

- **A power out of a fight** (logs/2026-11-15-kit-rebalance-checks.md): U, the user's portrait,
  the kind button (150,171) CLERIC/MAGE -> PSIONIC (the P-METAB powers then: Animal Affinity 176,59,
  Energy Containment 194, Life Draining 212, Cell Adjustment 230), the icon, the target's portrait.
  A failed power check costs 2 PSP and logs "psionic power check fails"; try again. In a fight U on
  the member's turn opens the PSIONIC page; icons in power order; Adrenalin Control and Cell
  Adjustment then take a portrait.
- **A power in a fight that isn't on the first discipline** (Psychic Crush, logs/2026-12-20-body-weaponry.md):
  `setmem.py power=M:P` (P = the power's number - 138: Psychic Crush 22, Flesh Armor 16), then on the member's turn U
  and the discipline button (197,171): the USE screen opens on the first discipline (Metabolic) every
  time, so click it again before each cast and hover the icon to check its name.
- **The USE screen remembers PSIONIC** for a member who used a power last: the kind button (150,171) then turns it back to
  CLERIC or MAGE. Take a picture before pressing it (2026-12-30, [log](logs/2026-12-30-psionic-powers.md)).
- **A power given in memory**: `setmem.py power=M:P` in Shattered Lands; in the sequel `ravkits.py power M P 2`. Its byte 8 gives
  a rank of 4, which adds 3 to every score the dice log shows and spoils a test of Synaptic Static.
- **The AC a power gives**: press I on the member's turn (in a fight the inventory shows that member alone) and read AC there
  ([log](logs/2027-01-01-flesh-armor-psionicists.md)).
- **A power aimed at a party member**: the game refuses a member as a power's target: "can't cast X
  there"; the member's creature +1Dh/+1Eh made 2/2 (a foe's) takes the click ([the defence modes'
  play](logs/2026-12-04-psionic-defence-modes.md)). Wake of the Ravager's side, and aiming a spell in
  its fights: [its spells](RESEARCH-RAVAGER.md#its-spells).
- **A member who was hit can't use a power that round** (YOU WERE HIT): for a test of powers paralyze the foes near by (`foeset.py C eff=34`), or set
  their THAC0 to 40 for the rounds it takes to set up, and back to 0 when they are meant to hit.
- **Superior Invisibility takes 15 blows to end** (15 charges, one a blow). Energy Containment lasts ten rounds.

### Pictures of spells

- **Hover a spell for a picture** ([both games](logs/2026-12-17-spell-icons.md)): aim six game pixels down and right of the icon's centre with
  `click.py X Y none` or `ravclick.py X Y none`. The name stays in the bottom bar, and the pointer leaves the sign clear. For a Ravager picture
  with New Spells off use `RAV_SETTINGS=1` with the switch off, and check the resulting RESOURC2.GFF with `ravspells.in_copy`:
  `RAV_SKIP=new_spells` alone can leave the records in.
- **A spell's picture in one minute** ([log](logs/2026-11-19-final-audit-memory.md)):
  1. Load `fountain-user` and run `dismiss.sh`: the ambush starts, on Lex's turn.
  2. On Ester's turn press U and click her priest icon at (194,59). That is Curse: the aiming ring comes up.
  3. Click the Templar on the view's right, 6 pixels above where `foepos.py` puts him (screen 224-240,134). At 10 above it said "no creature
     there" for Magical Stone and Hold Person.
- **An area spell over creatures** ([log](logs/2026-11-29-trails-and-exp.md)): the same start, a trail spell (Stinking Cloud, Web, a Wall...) cast
  on the Templar. **The view moves to the next turn about 0.7 s after the cast**, so grab within that. To compare with a patch of the Loader's
  left out, set its replacement to its original bytes for the run, start again, play the same steps, then put it back (`git diff` empty before the
  commit).
- **A spell's description box** ([log](logs/2026-12-14-new-spells-mid-game.md)): U, a member's portrait (66,45; 110,45; 66,108; 110,108), then a
  right-click on a spell's icon (five a row, 19 apart: x 176, 195, 214, 233, 252, y 59, the second row y 78). A left-click on the box closes it. In a
  fight the same on the USE screen.
  - **Seven lines fill the box**: an eighth spills over its edge, so check a lengthened text in the game ([the box's
    limits](../obsidian-edition/DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)).
  - **A doc panel** like `new-spells.png` is a 148x90 crop of `shot.sh`'s picture at (85,52), scaled 200%. Move the pointer off first: the box stays.
  - **All six new wizard spells known**: `sheetbyte.py M 0x45 or0xF8` and `sheetbyte.py M 0x43 or0x80` (Friends' bit is the kit byte's). **The new
    6th-level priest page**: `spellsetup.py M=12 200` for a cleric or a druid, then LEVEL five times.
  - DSCLOG writes the new spells' records in memory at the first spell list or fight, not at a load: before that they read as zeros or old data.
  - Friends works on its caster, so the left-click on its icon casts it.

### A whole fight with spells

Computer Control never casts, so a fight it plays says how hard that fight is for weapons alone
([Draj's plays](logs/2026-12-23-draj-side-by-side.md)). `castfight.py 900 PLAN` plays one with spells: each caster casts by a plan
file, one spell a turn, and Computer Control does the rest.

```
1 strongman Hold Person
1 area48 Flame Strike
1 named:Moon,Maxt Flame Strike
2 near Magic Missile
3 m3 Stoneskin
```

- **Once for a game folder**, teach it the pages: the USE screen open on a caster's first page, then `castfight.py learn Wizard 1 2 3 5`
  (the levels as the LEVEL button steps through them), and the same with `Priest`.
- **The armour off first**: a wizard in armour can't cast, and a helm counts as armour. The screen still says 5 spells left and
  the icons are plain, but no cast comes.
- **Protection before the talk that starts the fight** (Stoneskin on the casters, Haste). Without it archers and swordsmen
  hit the casters before nearly every turn, and a caster hit before its turn has every icon crossed out. The same party lost
  to Maxtlixoco without protection and beat him with it.
- **Enemy casters first, with spells that do damage** (2026-12-24, [log](logs/2026-12-24-playthrough-draj.md)): the priests' Insect
  Plague hurts everybody in it each turn, so no caster in it casts again. Hold spells at Maxtlixoco fail 80 times in 100. Flame Strike,
  Cone of Cold and Fireball at the priests in the first two rounds won the fight that Hold spells had lost.
- **Out of a Blade Barrier, and wait**: nobody inside or outside it sees the other, so no spell is aimed through it, and it hurts its own
  caster too. A summoned creature some squares outside draws him out into the open.
- **A fight can end and begin again at round 1** while clouds hide the sides from each other: the game's own way, nothing is lost by it.
- **"No slot gone yet"** isn't a miss: Hold Person takes its slot when the last target is chosen. The dice log has the saves.
- **A Lightning Bolt runs on past its target**: it hit the party's own gladiator twice, and Cermak too. Aim along a line with no friend on it.
- **Escape** on the bare map opens the game menu. Leave the USE screen by RETURN TO GAME (266,171), an aim by a right-click. The
  right-click also passes the turn.
- **Computer Control does nothing while an item or an aim is on the pointer** (DS:11B8h 3 or 5): put it back, and it goes on.

### Rests for a test

- **Press the ring's stones, not its middle** (2026-12-24, [log](logs/2026-12-24-draj-rest-and-drain.md)): over the hole the
  eye is red and the press does nothing. Any ring: `pointer.py look`, a slow press (button down 0.15 s) on the stones, about
  2 s after a teleport, once the view stands still. Then the ring's menu: **1** rests ("THE PARTY RESTS"
  and 8 hours on `gameclock.py`), 2 waits until dusk, 3 until dawn, 4 asks for the hours, 5 leaves. `ringrest.sh` and
  `resthere.sh` press 1 themselves, `RING=2` another. An inn's paid room in the sequel rests at once.
- **Hours without a rest**: a jump between two neighbours on the map takes the way's hours (`startat.py 38 40 40`, then
  `startat.py 10 40 40`: 2 hours; [travel time](../obsidian-edition/PLAYING-WITH-THE-MOD.md#travel-and-waiting)). **A test that needs the clock to stand goes by way of an
  area that is no neighbour**, or with the switch `travel_time` off. The rule reaches the helper from the dice log: with no dice log
  attached no trip takes any time ([log](logs/2026-12-24-travel-time.md)).
- **A free ring in Wake of the Ravager**: `startat.py --rav 51 8 63`, the ring at the leader's feet. Press 6 (the leader alone)
  and step three squares up, or the click falls on a member.
- **A rest in the pens**: `loadsave.sh pens-fire-count4`, then `ringrest.sh`. Load again before each test: two rests bring Kurzak's call, and his
  patience runs out ([resting and Kurzak's call](ROUTE.md#resting-and-kurzaks-call)).
  - `setmem.py` sets hit points (negative too, with status 3 for Out Cold), PSP, a power known (`power=1:13`, K'ratchek's Cell Adjustment) and DSCLOG's
    rules. K'ratchek, a druid there, knows Neutralize Poison and has a 4th-level slot.
  - The dice log's lines: `At rest: ... casts ...`, `X rests 8 hours: +3, +6 (CON 22) = +9, now 19/54 HP`. A CON of 20 and more adds its regeneration's
    +12 for the 8 hours as an HP line after.
  - An effect given in memory before a rest (`addeffect.py`, `restfixmem.py`): [fights and foes in
    memory](RESEARCH-MEMORY.md#fights-and-foes-in-memory).
- **Rest after rest**: `loadsave.sh rest-no-call-user`, then `resthere.sh 205 120` as often as wanted (no
  call from Kurzak there). `restvars.py` (`--rav` for the sequel) reads the rest pass's `rp_level` (each
  member's casting level) and `rp_best` afterwards. **A ranger for it**: `kitset.py M 13 LEVEL KITBYTE`
  (13-16 the ranger by sphere; the kit byte 0 plain, 1 Stalker, 2 Justifier, 3 Seeker), `sheetedit.py M
  flags=0x200`, and `knownbyte.py M 71 1` (the creation screen marks a ranger's sphere spells known, 01h, as a
  priest's; a member turned ranger in memory has none). One rest gives it its slots, the next has it cast
  ([the log](logs/2026-11-30-ranger-rest-cures.md); the sequel's side: [RESEARCH-RAVAGER.md](RESEARCH-RAVAGER.md)).
- **Shattered Lands on Recompiled at 1920x1080** (2026-12-30): `loadsave.sh` with the window small (320x240), then `xdotool windowsize W 1930 1113` for the
  play too: U, a click on the power's picture (1058,358), a click on the target. Q, then E, ends a turn. The aim stays up after a refused target: Escape,
  then the menu's Walk, puts it away. The wheel zooms the map, and a click on a picture on the Effects screen ends that effect.
