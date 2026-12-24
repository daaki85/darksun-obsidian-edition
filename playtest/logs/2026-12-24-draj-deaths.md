# Draj's people killed (issues #1489 and #1490)

2026-12-23 and 24, Shattered Lands in DOSBox, three games side by side (the raised saves of the Draj plays), each person reached by
`startat.py` and struck with the attack pointer. First on the build before the fix, to see both faults, then on `claude/draj-deaths`.

## The two reports, both real

| Issue | Before | After |
| --- | --- | --- |
| #1489 | Ylakez killed: the serf in Teaquetzl still asks after her and can be told "She's fine." On the next visit she stands in the weavers' back room again | The serf hears "Ylakez is dead." once, and says no more of her. The weaver throws the party out. Nobody in the back room on the next visit |
| #1490 | Ydris killed: "Does Ydris know you're here?" is still offered to Tlotipec, who answers as if he lived | The reply is gone, and the villa's cook speaks of a dead master |

## The rest of Draj

| Killed | Seen on the fix |
| --- | --- |
| Cuetzal | Gone from the tavern by night and the office by day; the tally's chest opens by day |
| Izel | Her guards attack ("They killed the templar!"), the pens' keys are the party's, her chest opens. "Izel did." makes the hall's priest attack: "Izel? Somebody killed Izel! Who are you?!" The guard in the old pens lets the party by: "The new templar's dead, and nobody tells us anything." |
| Tlotipec | Gone on the next visit; his pupil speaks of it |
| A sick wizard | Chimali, Cocoton and Nauhyotl fight. The hideout is empty on the next visit, and Xicotencatl knows |
| The queen | Her flag is set |
| A captive by the south gate | "The guards only yelled at us. You killed one of us!" Xicotencatl by night: "Was it my friend? No, don't tell me!" |
| One of the four in the old pens | The three others have lines of their own, and are gone on the next visit |

The four in the old pens were also met in peace, on a first and a later visit, with every question asked: none of them has seen the
party before.

A check of every line that names somebody who can be killed (`test_nobody_names_the_dead_as_alive`) then found two more, both played
on `claude/draj-names-the-dead`:

| Killed | Before | After |
| --- | --- | --- |
| Tlotipec, once he had promised to speak for the party | Xicotencatl by night: "Tlotipec told me about you." | "You're asking who falls asleep. Why do you care?" With Tlotipec alive he still says the first |
| Xicotencatl, once he had opened the way | Chimali: "So Xicotencatl trusts you." | "Somebody trusts you, or you wouldn't have found us. I'm Chimali." |

Three small faults that the bug hunt found, played on the same branch:

| What | Seen on the fix |
| --- | --- |
| Pehtucl gives the key for the count's letter, and is killed | No word of a purse, and no money. "Old master dead" is set |
| The villa's back door by night, its watch marked as paid and then killed | "Do you let them in?" comes once on a square. At a no it comes again only when the party walks on to another square of the threshold, as every question of a walk trigger does |
| Ydris's two guards by day | Race 5 in the running game, a half-giant's |

Not played, only tested: the smith, the two sellers and Xicotencatl killed, the freed people in Teaquetzl hurt, and the Journal's endings.

## Learned

- **An `every` encounter puts back the dead.** Its group is whoever is missing, however they went. A flag set in `killed` and named in
  the encounter's `unless` keeps somebody dead.
- **A kill at the first blow skips `attacked`**: the first sick wizard to fall left the others standing there. `killed` needs the `fight`, too.
- **A last foe killed by the Obsidian Chatkcha +1 isn't noticed** (three times out of three; the thrower had it from the Guardian): its Produce Fire
  ends the fight and takes the body away before the game runs the creature's script. A sling and Ballistic Attack are noticed. To test a death,
  strike with somebody else, or see that another foe is still up.
- **Produce Fire cast on the ground beside peaceful people starts no fight**, and hurts them.
- **A jump inside the same map keeps its people**: go to another map first, and clear the visits' bits (word 219 bits 0 to 4 too), or the dead's
  places aren't filled again and nothing is proved.
- **Don't poke a game that is still starting**: `gameclock.py` and a jump sent before the save was loaded stopped two games with an error.
  Wait till `gameflags.py n138` gives a number and not None.
- **A talk that opened by itself on arrival holds the next jump** ("did not step"). Leave it by its last reply first.
