# Wake beyond Tyr: evening playtest of 12-28

Build 3.0.2 / 0.3.2 (mod 05ab9afcb, Recompiled 91f9b52), wide view, 1920x1080. No crash and no lost save. Everything on the "not played" list was played.

**How it was played.** One party of four from an old save, by the walkthrough. Not plain play: Solurnis's foes and the Draxans in the Maze were weakened or the party raised to 150 hit points; the flag for the saved volcano, the Hero Flask, the dye and thread for the second time at Utella's, and one trip to the crypt were set by hand. The mended game was used for "after" looks.

## Finds, worst first

The mended ones are on mod branch `claude/beyond-tyr-mends`, tip 38d8f0a99 (scripts and text only, no helper change, no new lift). Seven start-up tests and the script and text tests pass there.

| # | What the player sees | Original does it? | State |
|---|---|---|---|
| 1 | **Resting at the Verini temple's fire ring moves no time.** Xarax's potions and Zydeko's scrolls take 8 to 36 hours, so they never get ready by resting. | No, the mod's own, in every 3.0 release | Mended, seen in play |
| 2 | **Paying Utella gives you money.** "Here's 10,000$" took the purse from 55,308 to 65,308. | Yes | Mended: 65,308 to 55,308 ([before](beyond-tyr/pictures/utella-before-paying-purse.png), [after](beyond-tyr/pictures/utella-paid-purse-mended.png)) |
| 3 | **The torn tapestry can be had twice.** With dye and thread given, the talk still offers it back while Utella goes on mending it. | Yes | Mended, seen in play ([two in the pack](beyond-tyr/pictures/two-tapestries-pack.png)) |
| 4 | **Cleave vanishes when cured**, into the map's far corner, so the thanks can't be heard. | Yes | Mended ([by the bed](beyond-tyr/pictures/cleave-thanks.png)). The cure was run by its script, not from the flask |
| 5 | **Xarax drops orders without a word.** After one "No", or one price you can't pay, every later order in that talk is lost. | Yes | Mended, seen in play |
| 6 | **Dmitri asks "the soldiers or Humbleton?" and offers neither reply**, until a new talk. | Yes | Mended, seen in play |
| 7 | **Talo says "I'm going to my quarters" while standing in them**, if the party leaves the hall first. The next change of place puts it right. | Yes | Left alone: all the priests' daily walks share that clockwork |
| 8 | **The same tapestry in the Maze leads to two places.** Used from right at its foot it goes to the pyramid's garden, a few steps back to Magnolia's tent. | Yes | Left alone. The way back works |
| 9 | **The pyramid's cabinet asks "Enter the portal?" only when you close it.** | Yes | Left alone |
| 10 | **Text slips**: 21 in all, such as "locket his tomb", "The kidnapped you!", "I Akhmed Windcaller, sultan of the jann say, am humbly". | Yes | Mended; only a few seen in play, the rest by tests. A search of every line of Wake's talk for misspellings, doubled words and spaces found little more |
| 11 | **DUAL window**: the experience line runs on to the EXIT button. | Not checked | Left alone |

The small loading picture is in the first half's list already.

## A lost quest: the psurlons in House Gazit

**Brought back 12-29 on Daaki's choice (the first half):** mod branch `claude/house-gazit-psurlons`, for the next release. Bohumir asks on Tyr's road after a return to the city, and beating the psurlons earns Acar's chest (four gems). Pictures: [house-gazit](beyond-tyr/house-gazit/).

In Tyr, Acar's tapestry lets psurlons into the west wing. His servant should ask the party in the street for help. The original never starts it: the step that would bring the servant is switched off. It is written almost to the end, and I started it by hand:

- The servant shouts for help and three psurlons stand by the tapestry ([picture](beyond-tyr/pictures/house-gazit-psurlons.png)). They charm, and they beat this party.
- With the quest's step set to "beaten", Acar gives thanks and a chest ([picture](beyond-tyr/pictures/acar-reward-chest.png)). He promises "much more" to whoever stops them for good.
- The second half has talk (the psurlon ambassador Garzak wants a magic tapestry; Acar's last reward is a magic chatkcha), but I found no way to reach Garzak and nothing that ends it. That part would have to be written.

## Played, nothing wrong

- Solurnis; Dmitri joining; the halflings' north-west exit (30,000); Glade (75,000); Ptar's pocket; Kell's sword; Talo's recipes to the end.
- Sorval's locket (10,000); the caravan from Tyr to the oasis and back, ten days each way.
- Asim's note and the Sultan's reward (75,000); the treasure room.
- The Sultan's death, Halik's wagon, the Maze. Magnolia led out alone and with the Draxans (100,000), with the fight in the tent.
- Quelles and Hiuwar's peace (75,000). The weapon does arrive; one walkthrough says it doesn't.

Not replayed by me: the volcano's core, which another thread played earlier on 12-28.

## Files

[Pictures](beyond-tyr/pictures), [saves](beyond-tyr/saves) (tapestry mended and back in Tyr; arrival with the Sultan dead; the Maze with peace made; Utella waiting for the dye), [combat log](beyond-tyr/dice-log.txt).
