# 2026-12-22: Grey Isles, the second wrong turn, the giants, the helm and the reworded talks

Acts 3 and 4 as merged in the staged layouts (`obsidian-edition/grey-isles/areas/sl/`, PR 1279, with the
wording pass of PR 1273), copied into `areas/sl/` for the play and put back after. Save
`selling-junk-celgor` (Gerakis, K'ratchek, Cermak, Cilla), moved with `startat.py`. Memory edits for the
test (never saved): words 175, 177, 179 and 189 set by `gameflags.py`; the Old Metal Helm and the four
parts (objects 4610, 4606 to 4609) given to Cilla. Pictures: `pr-assets` f28c6b91 and df48f31d, `pr-isles-play-3/`.

## The maze's second wrong turn

Word 177 set to Lost once and Face one (257), party put in the lost-way room (`startat.py 21 18 9`).
Walking north gave "The passage bends twice..." and set Lost twice (259). Walking back south gave the
matriarch's false face, "The matriarch waits by the wall. 'My son is dead,' she says. 'You took too
long.' Then she smiles with too many teeth.", set Face two (771) and started the fight. In the fight the
foe keeps the name "Matriarch" (an ambush, not a reveal), so the Tab target and the dice log read
"Matriarch".

`fightout.sh` stalled there on Cilla with Move 0 and the foe out of reach; `killfoes.py` then killed every
creature in memory, friendly people too, and the fight stayed open at turn 3. That play was thrown away
unsaved. Use `fightout.sh` alone in the maze, and kill nothing by hand.

## The giants

Word 175 cleared, party put south of the steps (`startat.py 37 63 69`), walked north. The first line
fired: "A boulder smashes down in front of you! 'Go home, little people!' a voice roars. 'Nobody asked
you!'", Warned set, and the party was pushed back to (63,70). Walking north again gave "The ground
shakes. Four giants come down on you with their clubs up!" and the fight with the four guards. The dice
log shows their attacks at THAC0 7, as written.

The chief himself is a talker (mood `talk`), with his own stats (level 14, 63 hp, THAC0 7). His Look box
shows AC 3 where the layout gives 4; not fought.

## The chief's talk

With Warned set: "You waited! Nobody waits. Come and sit by the fire! Not there, that's a vent." Asking
"Do the shapechangers ever come here?" got "Here? Ha! There isn't one of them who could get this big!"
and the menu went back without the question, as the wording pass meant. "We need the healers' flower."
led to the gardener and the cove.

## The helm's enchanting

Word 189 set to Met, Golem passed, Gate open, Helm asked and the boy home (1039), the five things given
to Cilla, party put by the Druid (`startat.py 25 57 26`). His greeting: "The boy sleeps through the night
now. Did you find the helm?", with "Here's the helm, and all four parts." offered. Then "Put it on the
stone. Hold it to the wind.... Now the coal. Good. Leave it there until morning." and "We'll wait.":
the narration "The stone hums under the helm until the sun comes up.", a night's rest (the clock went
from 87541 to 116341), and "There. I should've finished it years ago." After: Helm enchanted set (word
189 bit 11), the helm and the four parts gone from Cilla's pack and a Grey's Scale (the helm, object
4612) in it.

"We'll take the armor now." then gave "It's right here, by his bed.", the chest (4611) went to Cilla and
Chest given was set (bit 9).

## The pilot on the Druid's shore

"I was here once, with the lady. Where to now?" Asking "What brought the lady here?" got "She never
told me. But we left with a baby." and only Goodbye after it.

## The prisoner's "caught" branch

Word 177 set to True bones (4), party put in the larder by the prisoner (`startat.py 21 35 93`). His
menu offered "Then who's the dead man in your robe?" first. Picking it got "Everyone asks that too late.
I do enjoy it.", the narration "He laughs, and his face runs like wet clay. Then the cell is empty.",
Caught out set (12) and the prisoner gone.

At the ruler (`startat.py 21 107 80`) the talk opened on the caught line, "You found his bones. One of
mine wore that face for a year. It was a good one.", and "What are you?" got "I was here before the
silt. I put one face in the house and one in the tribe. They did the rest themselves." Not fought here
(both ruler fights were played on 22 December's first play).

With Caught out set, walking south through the mirror room's line (`startat.py 21 119 63`, then
`route.py 1912 1112`) took the second court away: the house guard at (102,76) and the daughter at
(112,76) were gone, the first court (two ssurrans, a guard and the house agent) stayed.

## The giants after a fight

Word 175 set to Giants fought (8): the chief opened with "You killed four of us! If it's the flower you
want, take it. I won't lose any more people. Then go!", and "Nobody warned us." got "We threw a rock at
you! What did you think it was for?" After a fight his menu has no question about the shapechangers.

## Not played

The other reworded talks not named above (the matriarch's "giants" and "truth", the shaman's "pact",
the chief's "bell").
