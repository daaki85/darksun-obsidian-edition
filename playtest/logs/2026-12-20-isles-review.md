# Grey Isles Act 1 review, Shattered Lands

Three disposable installations with autosave and quick save off. Each starts from
`pens-after-arena` with existing levels set to 8 in the disposable slot.
A temporary step in the pens moves the party to each approach. Decode
the built scripts before crossing. No edits to foes or combat results.

## Crossing in daylight

Entered 22 at (56,53). The party from the arena still had plain weapons.
For this fight only I set the plus on the two swords, chatkcha and staff
(items 188, 183, 182, 177) to +3 with itemplus.py. No changes to HP.
I walked to (61,59) and then (63,59). Combat started on the strip.
The Earth Elemental had 63 HP, AC 1 and THAC0 7. The first blow hit
Cilla for 24 (4d12). It struck Cermak for 29 on its next turn.
Gerakis finished it in round two. The log credited the kill at
10,000 XP. Both fallen party members came back with one HP.
I restored all four plus bytes to zero. Walked east past (77,65) to
(93,62), looked at (91,64) and spoke to the Watcher.

## Why the crossing has its own flag

The first build used `unless dead Stone`. Its counter, word 160, was
six after one kill. I decoded MAS 22 and the only routine writing this
word, GPL 247. Its 65h handler adds one per call. Repeating the fight
while sampling the elemental's HP and word 160 showed the first
increment **while it still had all 63 HP**, after an attack it resisted.
The counter reached two at 48 HP, three at 37 and four by the end.
A hit can satisfy this test too early.

The revised map uses bit 3 of word 152. It records the encounter at
the bend. The game handles combat and the Watcher can speak once
the party reaches him. I replayed this build from the same starting
square with the same temporary equipment. The word changed from 0
to 8 at (63,59) and stayed at 8 as HP fell from 63 to 23 to 7 to
defeat. The elemental hit Cilla for 29. Gerakis finished the fight in
round two. Restored the equipment, repeated the conversation as far
as Grey's Scale and retraced the bend to (61,59). No second fight.

## Night on the Cliff

From (61,46) on 1 set the test clock to 54000 (23:00).
Words 147 to 149 were one and bit 0 of word 150 was clear.
Stepped onto (64,46). Bit 0 set. foepos.py showed eight floaters,
13 HP each. This party used the arena equipment unchanged.
Both fights used PT_NO_EDIT=1 KEEP_HP=1 and fightout.sh, Tab and
Return on party turns. Four rounds, eight kills, six damage taken.
The floaters tried Psychic Crush.
Walked west to (63,46) and back to (65,46). No replacements.
Restored the clock. The eight took twice as many rounds as the old
four in the [first route test](2026-12-20-isles-crossing.md), though
they did little damage in this particular run.

## The Watcher and the fall

After the kill I chose the lips and Continue, then asked if we could
get through. He remembered the familiar faces, the strangers' silence
and the last bell. Asked who knew the way. He spoke of the Druid
and Grey's Scale. Walked north via (93,55), (89,43) and (105,32).
At (109,32) the lintel warned against digging on this side.
Stepping back to (108,32) and returning repeated the warning.
I walked west through the cleared bend to (61,59) without a fight.

## The wreck and the brood guard

Started at (37,71) in 19. The camp crate at (34,70) gave Gerakis the
Hooded Lantern and Skimmer Key. I walked north past the fork, then east
via (88,35) to the Cliff doorway at (126,56). At (56,50) pan down,
Look and Use the skimmer at (53,54) to read the bite clue. The locker
at (56,53) opened with the key. The item list showed Metal Great Axe +3
alongside the key and lantern. Right-clicking the axe in Gerakis's pack
showed +3 and two hands. No change to party equipment for the fight.

The first entry had rolled the soldier guard. I returned through
(1,56) to 19 and approached from (81,74). They attacked at (71,76).
I panned west to see all five. foepos.py reported five Soldier Kanks
with 13 HP each. The log used 175 XP per kill.
The pincer rolls were 1d8 at THAC0 17 against Cermak. When an
approach failed with NO PATH FROM HERE, another character could
reach the target on the following turn.

All five fell in four rounds.

## Repeating the test

Use the [disposable setup](../../obsidian-edition/DEVELOPMENT-AREAS.md#testing-the-grey-isles)
and a save from before the campaign. These runs used DOSBox 0.74-3
at 320 by 240. I decoded all scripts after building each copy.
No new water sources. No saves kept. The party's class levels alone
do not reproduce the spells, HP or equipment of a developed party.
The thief route was played in the [earlier run](2026-12-20-isles-rewards.md).
This run tested the key and the new reward.

## Dialogue at 320 by 240

I replayed the revised lines in fresh copies. To keep Laussa and
Algernon still I skipped the wandering registrations at MAS 10 +86h
and MAS 7 +4Ah in the test copies only. Laussa gave directions in
four lines. Both of Algernon's menus opened the same answer about
the lamps. Space returned to a working menu each time.

For the new Watcher wording I started at (93,62) with the boat and
crossing bits set in the disposable save (word 152 = 12). The fight
tests above started with that word at zero. The menu showed the boat
question. The questions were indented and Goodbye was flush left.
I asked about the Grey Isles, the last sledge and the tunnel. The
Watcher recognized the traders and named the Druid who enchanted
the Grey Scale. I tested the new warning separately from (105,32).
It appeared at (109,32) and again after stepping west and back.

I repeated the camp to wreck walk with the new text. The crate
warning, the marked hide and the axe each fit one box. The inventory
held the key, Hooded Lantern and Metal Great Axe +3 together.

At 23:00 I stepped from (12,42) onto (13,42) in the Far Sands.
The moonlight message appeared once. I moved to (13,40) without
another box, stepped east and returned to see it again. In the tunnel
I entered the lamp strip at (14,87), moved west to (12,87), stepped
north and returned. Again the message appeared only on entry and
return. At (25,65) the carved boat appeared and word 152 held 4.
