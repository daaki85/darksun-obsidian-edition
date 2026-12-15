# 2026-12-14: the stronger Celgor, his win told, his walk to the party, Celgor in Kalzith's place

**Under test:** Daaki's asks of the day (thread "Handle Celgor winning the opening show"): Celgor a fairer
match for the rampager (a fighter 7 dual-classed to defiler 10, STR 18, 45 HP, Erdlu Claw for his dagger,
the Ashen Robe with Cloak of Bravery); if he wins, the Announcer says so and he walks back to the pens past
the party with a word for them; Celgor replaces Kalzith in the pens, and a Celgor who died leaves no pen
defiler and no scroll shop. Build: obsidian-edition `claude/celgor-wins-show` (celgor.py), DOSBox 0.74-3,
window 320x240, autosave and quick save off, new games from `start.sh`.

**The stronger Celgor, Loader as built** (one show, `oneshow.sh`-style, not touched): the dice log had
"Defiler now 45/45 HP (+27)", his spells at caster level 10, "THAC0 14, +2 STR, +1 Erdlu Claw = 11" on his
talons, no Bone Dagger, "+1 Ashen Robe +4 Cloak of Bravery" on each save against the rampager's Fear (all
three saved). He died in round 9 there; the outcome read RESULT (number 138) = 2.

**First try at the outcome:** the watch looked for him by object 296, but a dead creature's object is 0 at once
(creature 6 read `obj 0 status 5` after the fight): RESULT stayed 0. Fixed: the two fighters are found once,
then told by their creature numbers.

**The walk, three tries:**
- Put back where he stood (27, 28) and sent to the party (3Ch to 30, 12): he never moved, and his 6Fh "arrived"
  ran at once (his word to the party came while he stood far off). Semyon's walk out sets field 75 to 8 first
  (script 2 at 265); with it, still no walk from there.
- Put back at (27, 18), in view below the gate: he walked up to the party (488, 232 -> 488, 216) and spoke as he
  got there. The show's end is run several hundred times a second while the party stands (number 139 counted
  541 in his 1.5-second walk): the first wait limit (400 runs) took him off mid-walk; now 2,000 runs to wait for
  the dice log's word and 30,000 for the walk.
- A walk on through the gate (3Ch to 30, 8) ended at once (the party fills the gate): he is now taken off the map
  as he finishes his word, as the game's own Semyon is at the gate.

**Won, from a new game to the pens** (`topartyfight.sh`, `arenawaves.sh`, `leavearena.sh`, nothing pinned):
Celgor won in 5 rounds; the Announcer's "The rampager falls!...", then "[Celgor] Still breathing?..." at the
gate, then "Gladiators: Step forward"; RESULT 5. Through the waves to the pens: creature 33 there named
Celgor (object 1000), stocked (flag 763).

**The pens' talk** (`selling-junk-user`, RESULT set to 5 and flags 760-762 cleared in memory, never saved): his
Look box reads Celgor (his pen stats are still Kalzith's: level 5, 16 HP, THAC0 18); "You were at the gate. So
you saw it..." and the first menu with "How did you beat the rampager?"; its two pages (dual class, the
Arcanist), and the question gone from the menu after.

**Died, from a new game to the pens** (the same route; his HP held at 1 by a memory loop after the Loader's 45,
so he lost): "Defiler is killed" in round 1, then "Gladiators: Step forward" with no wait (number 139 at 0: the
script read RESULT 2 at its first run after the fight). In the pens RESULT read 6 (the pens' master script took
him off as the party came), no creature of object 1000 among the 32 there (in the won game Celgor was among the
same 32 from the same spot), and his stock flag 763 clear: no defiler, no shop.

**The Ashen Robe's bravery on a party member** (`selling-junk-user`, a robe given to Cermak's chest in memory,
never saved): nothing until the robe was taken off and put on again on his inventory screen (the game puts an
item's spell on whoever readies it), then `effects.py`: "owner=2 caster=2 id=9 Brave (15 charges)".

**Daaki's follow-up (11:04 UTC): the pens' Celgor at the arena's strength, and a greeting for a party that lived
through the arena.** `selling-junk-user`, RESULT 5 and flags 760-762 cleared in memory: his Look box read
"Celgor LEVEL 10 HP 45/45 AC 10 THAC0 14" (before: level 5, 16/16, THAC0 18), and his first words "So you lived
through the sand too. I saw you at the gate when the rampager fell; now we've both disappointed the templars...".

**Daaki's second follow-up (11:45 UTC): his words, the same AC, his saves, the XP for killing him.**
`selling-junk-user`, RESULT 5 and flags 760-762 cleared in memory, never saved: creature 33 Celgor, sheet
classes 18/9 levels 10/7, XP value 2,000, base AC -2, saves 10/9/11/12/10, STR 18 DEX 25, THAC0 14; his Look
box "Celgor LEVEL 10 HP 45/45 AC -8" (the show's Defiler, the same base AC and DEX, reads -9 in the dice log's
attack lines: the game's attack routine's own number, in nat1.txt and the built show alike). The robe and the
pens' gear sit in his later item lists, which the game's AC routine doesn't read for anyone not in the party
(counted_ac: first list only), so his AC is the base and DEX alone, in the show as in the pens. Daaki's greeting,
"Who are you?" (split over two pages: in one, "defiling." spilled onto a page of its own) and "How did you beat a
rampager?" shown. A new game's show with the Rampager pinned at 1 HP (Celgor's win): at the gate "Somehow I'm
still breathing. The templars may not be happy about that... if you survive, too, maybe we'll run into each other
again in the pens." Pictures redone: docs/celgor-wins.png (right half), docs/celgor-pens.png.

**Daaki's third follow-up (12:35 UTC): NPCs not wearing their gear.** A survey of every living creature's item lists
in seven saves (`selling-junk-user`, `fountain-user`, `arena-celgor-user`, `sewers-worshipper`, `temple-gate`,
`skull-temple-attack`, `warren-gate`): every one of the game's own people keeps armour, shield and weapon in the first
list (+08h). Only the Loader's gifts were elsewhere: in `selling-junk-user` Kalzith's Ashen Robe and Cloak sat in the
held list (+0Ah). With the fix the dice log said "Kalzith's Ashen Robe is now counted as worn" and "... Cloak ...",
and his Look box read AC 9 (was 10). Bracers of Defense AC 8 given to the pens' Celgor by the new `add_to` landed in
the first list; with base AC -2 his Look box read -11 (the game caps nothing), with base 0 -9, the show's. A new
game's show (untouched, s7.txt): the Rampager's attacks on Celgor read target AC -10 (was -9: the robe counts now).

**Daaki's fourth question (14:14 UTC): NPCs given custom items.** Every item of every creature in six saves
(`selling-junk-user`, `fountain-user`, `pens-after-scar`, `sewers-worshipper`, `skull-temple-attack`, `temple-saved`)
checked against the list the inventory screen would keep it in (`pickpocket.list_for`). This corrected the first
survey, which looked at armour only: the game's own people keep weapons in the held list (+0Ah), as the party does,
and worn things in the first. The mod's own gear is all in place: Kurzak's Shadowseeker (held) and helm, Legcrusher's
Inixhide, Pehtucl's Bloodwrath, Ring and Cloak of Protection, Churrr's Gutterknot. Out of place: only Kalzith's
Quarterstaff (in the worn list: not fought with), and in `pens-after-scar` Scar's band's old gear in their backpacks,
their slots taken by the champions' gear (left alone). After the fix the dice log said "Kalzith's Quarterstaff is
now held, ready to fight with", then the robe and cloak "now counted as worn"; Look box AC 9.

**Water:** none new (the arena and the pens' known places).

**Ravager:** no show fight in its opening; nothing to compare.

Pictures: obsidian-edition/docs/celgor-wins.png, celgor-pens.png; project files celgor-wins/.
