# 2026-12-24: the Old Pilot's new talk on four isles

Shattered Lands, DOSBox 0.74 with the Loader's patched game, save `selling-junk-celgor`, jumps with `startat.py` and
the talks opened with `talkface.sh`'s own steps. Branch `work/pilot`. Story bits set with `gameflags.py` before each jump, as named
in the table. Nothing saved. The game was started twice: two replies were reworded after the first half
("How do we get in?" is now "How do we get to the Druid?", "How do we get past them?" is now "How do we get past the giants?"),
and both were seen again after it. Pictures 14 and 25 still show the old words. The build check named one routine that differs from the EXE
(`label_put`, a floating label's; nothing of a talk); its cause was not looked for.

| Step | Seen | Picture |
| --- | --- | --- |
| The merchants' isle, a stranger (nothing set) | "This is the lady's own skimmer." with three questions and Goodbye; each answer offers the other two | 01-stranger.png, 02-whos-the-lady.png, 03-paid.png, 04-took.png |
| The plea heard (n164 = 2816) | "The lady told me to take you anywhere you ask. Where to?", only the Druid's isle to sail to, and Tell us about the isles. | 05-plea.png |
| Tell us about the isles. | six replies, five on screen; each isle asked about leaves the others open | 06-isles.png, 07-giants.png |
| What about this isle? The cages, the house, her husband, the lady as a girl | each leads back to the isles or to "Where to, then?" | 08-this-isle.png, 09-cages.png, 10-girl.png, 11-where-to.png |
| The Druid's isle. | the skimmer's ride, and the landing on the Druid's isle (area 25) | 12-ride.png |
| The Druid's isle, before the Druid is met | the baby, "And you never asked her?", the way in, the other isles | 13-druids-first.png to 16-way-in.png |
| The flower wanted (n189 = 13, n179 = 256) | the giants' isle is offered; "That baby was the Druid's son." and "Did you ever tell anyone?" | 17-flower-wanted.png, 18-the-druids-son.png, 19-told.png |
| You helped her steal the boy! | "I steered a skimmer.", the talk ends on a click, n166 = 4096 | 20-insult.png |
| The giants' shoal after it | "The child thief's ready to sail." with the isles and the apology, no questions | 21-thief-on-the-giants-shoal.png |
| We're sorry we called you a thief. | "You weren't far wrong.", n166 = 0, his questions open again | 22-sorry.png |
| The same at the dock (n166 = 4096) | the same, and he sails to the giants from there | 58-thief-at-the-dock.png, 59-sorry-at-the-dock.png |
| The giants' shoal, his questions | how far they throw, "All I can tell you is to duck.", the silk seller, the black ruins; then the ride back to the dock | 23-giants.png to 26-black-ruins-rumour.png, 60-back-at-the-dock.png |
| Called in by the giants (n175 = 3), and the giants fought (n175 = 8) | a greeting for each; the way past them is no longer asked | 27-asked-in.png, 28-giants-fought.png |
| The boy cured (n189 = 61) | "The boy's asleep under the sail."; he sails, and on the Druid's isle "The boy jumped off before we'd even stopped!" | 29-boy-asleep.png, 30-landed-with-the-boy.png, 31-boy-jumped-off.png |
| The boy home (n189 = 125), both keys (n178 = 3080) | "How's the boy?", both answers; three isles to sail to | 32-hows-the-boy.png, 33-ask-him-yourself.png, 34-doing-well.png |
| The black ruins | the kept greeting; what he has seen from the deck, coming along, waiting, her husband's trip | 35-ruins-first.png to 40-steered-it-home.png |
| We'll wait here a while. | the narration, a rest of two hours (08:21 to 10:21) | 48-wait.png, 49-after-wait.png |
| The ruler dead (n177 = 64) | "The screaming stopped a while ago.", "Is it dead, whatever it was?", both answers | 41-screaming-stopped.png, 42-is-it-dead.png, 43-its-dead.png |
| The husband unmasked, back at the dock | three isles; "That thing wished me a good day"; the ride to the black ruins | 44-husband-unmasked.png to 47-all-three.png |
| The lady dead (n165 = 2048) | "she told me to take you where you ask, so I will."; n166 = 8192; at the ruins only "I'm only here to steer." | 50-lady-dead.png, 51-only-here-to-steer.png |
| The boy killed in the house (n165 = 4096), the daughter killed (n165 = 256) | a line for each, then only sailing | 52-heir-dead.png, 53-daughter-dead.png |
| The Druid killed (n180 = 8) | "It's gone very quiet in there. I won't ask." | 54-druid-dead.png |
| The boy killed on the Druid's isle (n180 = 4) | "I can see it in your faces."; at the dock "I haven't told her what you did." | 55-boy-dead-druids-isle.png, 56-boy-dead-dock.png |
| The lady dead before the plea (n164 = 0) | "Her skimmer stays where it is, and so do I." and a click ends it | 57-lady-dead-stranger.png |

## Learned

- Right after a landing by skimmer, a talk opened with a jump on the same map misses the person: the view isn't centred again, and the
  click falls on the party's leader, which opens the USE screen. Close it (Escape), jump to another map, then come back.
- With the USE screen up a jump says the leader "did not step". On the giants' shoal the same jump twice can leave the party on rock
  it can't leave (65, 88): `teleport.py 968 1368 848 1264` puts it back on the landing, and the next jump works.
- "Them" in a reply is read against the line just said. "How do we get past them?" came under a line about the black ruins: seen only
  when the menus were played in another order.
- Water: he says there's water on the Druid's isle (the spring in the grove, as the area's notes have it). None was looked for.

## Not played

- The way back from the black ruins by skimmer, and the ride between the Druid's isle and the giants' isle: the replies and their
  actions are as they were (`test_he_sails_where_he_always_did`).
- "The child thief" and "I'm only here to steer." on every one of the isles: seen on two isles and on one; `test_talk_pilot.py` walks all.
- Any of the deaths done by hand: the facts were set in memory.
- Night on the dock and at the ruins.
