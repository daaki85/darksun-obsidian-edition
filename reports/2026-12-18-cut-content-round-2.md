# The second cut-content pass

ElWardoLoco (Preserver Engine) found the missing answers and fleeing hires.
See [the first reading](2026-12-18-cut-content-reading.md) and the
[DOSBox log](../playtest/logs/2026-12-18-round-2.md). Offsets below are
hexadecimal in SSI's scripts. L means a local answer flag, F a story flag.

## The genie

The [first count](2026-12-18-cut-content-reading.md) grouped answers by
destination. Two ways of naming a sender lead into the palace exchange.
One of them opens a second question. Several answers share a reply.

| GPL and reply | What kept the line out and how to reach it |
|---|---|
| 167 at 4C3 | “King Dwyer sent me.” L5 never came on. Allow this bluff after Dwyer's introduction (105 at 235, F403). He never actually commissions the party. |
| 167 at 4FF | “The psurlon at the front gate sent me.” L6 never came on. The gate psurlon sets F402 at 103 at 8F1. His request leads straight to the question about killing Cragg. |
| 167 at 545 | “To release the palace from Cragg's curse.” Naming Dwyer sets L7, but 3FA asked only once. Ask again after 4F9 with both senders removed. After the answer, use the same decision as the other offer at 5B9 to release the people. |
| 167 at 67C | “To give it to you.” L8 had the same problem. This answer already shares the question about killing Cragg. No bottle changes hands here. |
| 168 at EEA | “I want to release the city from this curse.” L15 was cleared but never set. Set it on entry to the purpose menu after F402, F403 or asking Cragg why the city was buried (140F clears L34, 1D1D sets L37 on leaving). SSI still removes the choice if the party commits to a different purpose. |
| 168 at F95 | “With the genie, the psurlons would do it.” The nested menu at F2A needed EEA. Cragg's refusal set F613 and ended the opening, but left the purpose menu running. Keep F613 and also set F612 for reconsideration and L14 to leave that menu. |
| 168 at 1016 | “I'd use it myself.” Same missing entry. Cragg sets F611 and asks for his body in a coffin. Exit on L14 so his outer script records F614 and asks about the body on return. |

The palace decision at 6DB now closes the outer loop on either “proceed”.
One refusal gets a second chance. Two reach the original attack at 79A.
Cragg still handles possession of the body before asking about purpose.
His ordinary evasion, combat, forgiveness and delivery code remains in place.
GPL 187's shadow-army flag 271 stays closed.

## Other Shattered Lands answers

| Speaker and reply | Missing link and condition |
|---|---|
| Wind Druid, 12 FC2 | The request for the hook ended by clearing L15. It now also offers L20 to ask why he wants it. |
| Tidzio, 34 1D6 | The dinner greeting at 134 disabled L2. Introduce yourself at that greeting. This is hunter 210, separate from Alhena (212) and her victory visit. |
| Mehtar, 37 709 | After his speech on mortality, 4B7 cleared L6 without offering L8. Ask whether he cares if the villagers die. |
| Chaya, 39 E2A | The apology required L19, set by the apology itself. Offer L12 until she hears it, including after a rebuke. |
| Uskuye, 43 4C4 | His introduction sets L5. The menu cleared it at 41D before the next choice. Challenge his defence of Cedrilte. SSI checks the bandits before mentioning them. |
| Egrus, 107 8A0 | After his warning at 7B1, L7 was missing. Ask why he is out here. |
| Tari, 115 490 | At 223, having grain and trade count 88 at zero set only L0. L8 lets the party decline. |
| Theofil, 153 391 | The challenge at 1FF omitted L4. Ask the templar to identify himself. |
| Ssovan, 160 1A9D | After his vision at 199A, L35 was missing. Ask what the dust devil does. |
| Dominy, 189 1908 | After he mentions Kwerin at 1902, L19 was missing. Ask if he dislikes Kwerin and hear his concern for the well. |
| First Folk, 196 1707 | L25 had no writer. In the prince's trade introduction at 15A7, check the queen's death as 202 does at 171 before calling him the new ruler. |
| Outcast, 201 103D | D94 erased L22 just set by 1037. Challenge his account with the spider killings. |
| Kalinin, 208 F5F | Only the question about the missing women at CAE opens L17. SSI's persuasion roll still decides the outcome. The question about the men has a different subject. |
| Demothi, 214 DAD | At A86 the account of the pilgrims enabled L11 but omitted L15. Ask more about the wagon train. |
| Guards, 215 11E3 | The empty test at F5A was repaired in #1075. Its two trailing END SWITCH bytes interrupted the talk. Use the full seven bytes for one assignment from the Blind One's F42 to L27. |
| Guards, 215 121C | The preceding bluff already sets L28 at 1216. It opens “That is none of your concern!” Keep the one existing roll at 4AE, random(4) + 2 × L27 > 2. |
| Slave, 216 4D3 | At 48A, after the whip gesture, L4 lacked its companion L6. Offer help and ask for the leader to get directions west. |

## El's Temple in Wake of the Ravager

MAS 55 at 5B–6B binds conversations to 458–460. Its hit entries at 8B–A3
share GPL 246 at D8. I found no group morale roll. GPL 246 at 96 starts
the assault (F554), orders two hires to fight and already sends 460 to
(95,95) with a ten-tick timer to 245 at B51. The choice here is to break
morale when **Surrakina falls during that assault** and the enemy still
holds the temple. Check the same five yuan-ti IDs as the victory test at
245 at 6C2. Losing a hire alone does nothing. A hire that already left
cannot flee again.

RGN037 places two warriors of each kind. Moving by template ID sends both
away at once. Check twice per kind, using the individual returned in
variable 40 by the distance check, then by CREATE.
On a break, the script checks each standing hire, saves its coordinates,
cancels its timer and sends it off the map. A peaceful runner takes that
square, walks towards the same exit and gets the same removal timer.
The map and speech use Wake's own resources.

| Hire | Runner | Figure | Portrait |
|---|---|---|---|
| 458 | 231, human | 2419 | 99 |
| 459 | 232, human | 2462 | 97 |
| 460 | 233, dwarf | 2422 | 86 |

GPL 253 at 36 required the speaker to be at least −231 and at most −233.
Reverse the limits for anyone who talks to a runner. The ordinary exit
at C3 now closes the conversation itself. Its former second instruction
at C8 gives the hit handler a separate entry to call the same four random
speeches at F0. The runners have no items. The Loader gives them separate
zero-award sheets. Leaving either type of warrior on a shared sheet could
change a survivor's XP value. In the six-person test, two runners
remained after combat. At 245 B51 the first runner's timer to expire
now takes all the runners off the map. The original timer for 460
still removes just that warrior. Victory and re-entry also clear any
runners left on the map. The existing victory payment and dispersal at
245 at 713 and 762 are unchanged.

## Comparison with the other game

I checked both games' decoded scripts for reversed inclusive bounds on
the same speaker ID. Only Wake 253 matched. Shattered Lands has no
Surrakina encounter. Wake's references to a genie's wish (93) and
Hrampulpi's treasure (283) have no Cragg, Dwyer or coffin bargain.
The scattered conversations and the Blind One's advice belong to
Shattered Lands. I found no corresponding Wake dialogue to patch.
