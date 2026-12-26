# 2026-12-24: the matriarch's new talk

Shattered Lands, DOSBox 0.74 with the Loader's patched game, save `selling-junk-celgor`, jumps with `startat.py` into the
outpost (area 24, she stands at 1392, 736) and the Druid's isle (25). Branch `work/matriarch`. Story bits set with
`gameflags.py` where a road needed them. The last two rows are from a copy of the tree with the patriarch's new talk in it
too, since his talk sets "Refused his money". Nothing saved.

| Step | Seen | Picture |
| --- | --- | --- |
| The first meeting, the cages seen (n164 = 512) | "You are my husband's new hirelings?" with three things to say and Goodbye | `01-cold.png` |
| We've seen what's in your cellar. And you let him keep children caged? | "He pays people to forget what they have seen."; she sends the party off; the next visit is the cold one again | `02-forget.png`, `03-my-children.png` |
| We go where we like. | "You go where I let you. Out!" | `05-out.png` |
| His money refused (n165 bit 13) | "The girl who pours my husband's wine heard you refuse his thousand ceramic." | `06-wine.png` |
| Is this about the cages? What's wrong with him? Can't a healer help him? Then go and ask him. | each answered, the rest still on offer | `07` to `10` |
| You stole a child? Why should we believe you? | "He is my son."; "Go and look at his arm." | `11-stole.png`, `12-doubt.png` |
| Why tell us? | "My husband could not buy you, so I may be able to trust you."; six replies, Goodbye under MORE; n164 bit 14 | `13-ask-refused.png` |
| What will you pay us? We want more than your word. | the promise, and "You know something I have never told my own son." | `14-pay.png`, `15-my-secret.png` |
| We can't help you. | "Then you never heard this."; Plea heard still clear | `16-no.png` |
| The next visit | "The scales are past my son's elbow."; the same six replies | `17-asked.png` |
| You stole a child? Then you had this coming. | "Perhaps I did. He did not. Leave me."; the next visit asks again | `18-leave-me.png`, `19-asked-again.png` |
| We'll find the Druid. What is the Druid like? | her pilot and the gate (n164 bit 11, n178 bit 12); "He could watch a seed for a whole day." | `20-accept.png`, `21-seed.png` |
| His money taken (n164 = 768): What if we tell your husband? | "Come in, and close the door."; "Go and tell him, then."; nothing set | `22`, `24-threat.png` |
| The cages opened (n164 = 1664) | "My husband's guards are looking for you."; "You opened those cages for strangers' young." | `25-guards.png`, `26-ask-cages.png` |
| Back with the flower asked for | "So he will do it."; "Worse. The heat keeps him awake" | `27` to `29` |
| The Druid killed | "You have killed my son, too."; with the cure in the pack, "I will not do that to my son twice." | `30`, `31`, `81`, `82-keep-it.png` |
| The cure, given out by the Druid ("We lost the cure.") | the whole hand-over with the second reply each time, to "Tell him first. We'll wait." | `33` to `39` |
| Tell him first. We'll wait. | her talk with the boy as narration, then the two old boxes, 6,000 XP, the boy gone, n189 bit 5; the pick windows for the levels, then "Take him, before I change my mind." | `40-tells-him.png`, `41-step1` to `41-step4`, `42-reward.png` |
| Five thousand ceramic. Free your slaves. Why say we took them? | "The counting house would miss more than two thousand."; Pens freed, House fought, Let in and Debt named set | `43` to `45` |
| The reward asked again (Debt named cleared): Two thousand ceramic. | "I bought salt."; Debt named set | `46`, `47-salt.png` |
| The boy gone, then at the grove | "Ask me in a year.", the healer in Draj, "Do not tell me if he misses me." | `48` to `50`, `54-safe.png` |
| A false face seen | "Then I am not mad." to "Meet me there."; what to do there, and what if she's wrong; Hall called set | `51` to `53`, `55-hall.png` |
| The hall over (n178 bit 3 set) | the ring, 4,000 XP, Signet given; then where to look and how she didn't know | `56` to `59` |
| The ruler dead (n177 = 68), in from another map | "Is it finished?", her husband, the shaman beside her; left at "What about the ones you already sold?" | `60` to `65` |
| The next visit, the young caged | "The shaman is still waiting."; Ask her: the shaman's own words; the oath on her son; "Open the cages first"; Pact, 10,000 XP, Pens freed | `66` to `74` |
| Left before the shield, then back | "One thing is still yours."; Ironbulwark in the pack | `75` to `77` |
| The visit after it | Draj's letter, her daughter | `78` to `80` |
| Her daughter killed | the old line once, then "I have one child left." with his money taken, "I told you to get out of my sight." without | `83` to `87` |
| Her son killed | "You came at him with blades."; stolen faces still on offer | `88`, `89-arm.png` |
| Her husband killed before she had asked | "There is something else you must hear.", and on to her son; with the son dead too, "Where is your old pilot?" sets Plea heard | `90` to `94` |
| After the ring, her son still sick | "Worse." with four questions, two of them naming her false husband | `95`, `96` |
| The shaman killed | "I would have made peace with the tribe." | `97`, `98` |
| Hire her hunters, and pay them. | "As guides?", then the oath | `99-guides.png` |
| Both new talks in one game: the patriarch's money turned down in the hall | "Keep your thousand." sets n165 bit 13 | `A2-refused.png` |
| Upstairs to her | "The girl who pours my husband's wine...", to "We'll find the Druid."; n164 = 18945, n178 = 4096 | `A3-wine.png` to `A6-accept.png` |

## Learned

- A gift refused by a full pack ("You can't carry any more!") leaves the talk on an empty line with only Goodbye. Free cells of the
  one who talks with `dropcell.py 0 25 24`, and ask again.
- When a member of the party stands in front of the person, `talkface.sh`'s look opens the USE screen, and it says MISS: Escape,
  `pointer.py walk 60 150`, and open the talk again.
- Points given in a talk can open pick windows for each member in turn, and the talk's next line comes only after the last of them. A power's
  first icon is at (120, 81), a spell's at (113, 73), EXIT at (202, 143), EXIT on the question at (115, 92).
- The shaman stands in the room only if the ruler was dead when the party came in: set the bits, go to another map, set n165 back
  without its roll bits, and come in again. The caged young the same way.
- Two people's new talks can be tried together in a copy of the tree: run both scripts on one layout, number it, and start from there.

## Not played

- The hall itself (her question, the false patriarch's fight): unchanged; the fact was set by hand after "Meet me there.".
- The killings of her daughter, her son, the Druid and the shaman: the facts were set. In the pictures of the deaths (81 to 98) and in
  `15-my-secret.png`, taken again at the end, the shaman still stands there from the scene of the pact.
- "Give him the cure first.", "Nothing. Keep it.", the slaves of the kitchens, the last drink of the cure, the line for a daughter killed after the
  cure or the pact, and a full pack at the ring and the shield: `test_talk_matriarch.py` walks them.
- Dark Sun Recompiled and DOSBox-X.
