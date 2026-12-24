# 2026-12-24: the bartender's new talk in Draj

Shattered Lands, DOSBox 0.74 with the Loader's patched game, save `selling-junk-celgor`, the market of Draj (area 46) reached with
`startat.py`. Story bits set with `gameflags.py` (138 = 1 for the war won, the others named below). Nothing saved.

| Step | Seen | Picture |
| --- | --- | --- |
| The first meeting | "Welcome to the Headless Giant!" with the jar, the rumors, the giant, the sick and Goodbye | 1-first-meeting |
| Have you heard any rumors? | the rich, the hungry or the pens | 2-rumors |
| The rich | the stranger at the villa; "Who is he?", "You're making that up." and "Where's the villa?" keep the other two open | 3-the-rich, 4-who-is-he |
| The hungry | his fat rats; "Who's in charge of the grain?" names Balint and nothing more | 5-the-hungry |
| Is somebody hiding grain? | a jar first: pay 2, offer 1, or threaten his jars; six replies, one of them under MORE | 6-the-bargain |
| We'll give you 1 ceramic. | "For one, I'll let you smell a jar." The name is still for sale | 7-one-ceramic |
| Here's 2 ceramic. Who is it? | "It's Cuetzal you want." (n214 = 4096) | 8-the-name, 9-what-sacks |
| The next visit | "You're back! You pay, and you don't sing." | 10-good-customer |
| His jokes and his doorman | sewer water, the giant's head and the rats, the sleepers, bad water, "We'll find out what it is." | 11-sewer-water to 16-find-out |
| Talk, or we'll break your jars! | he gives the name and sends the party out (n214 = 8192) | 17-the-threat |
| The next visit | "They're five ceramic each for you now": pay, wash jars or go | 18-cold-return |
| Here's 5 ceramic. No hard feelings. | a jar, and his questions are open again (n214 = 4096) | 19-forgiven |
| We'll wash your jars instead. | three boxes one after the other, then the usual price (n214 = 0) | 20-wash-1 to 20-wash-3 |
| Pehtucl sent us. (551 = 1) | the nine jars; "Not for him." sells the party a jar instead, 76 to 74 ceramic | 21-pehtucl-sent-us, 22-pay-for-your-own |
| The pens | the new pen, what its people did, how many guards by day and by night; seven replies, two under MORE | 23-the-new-pen to 25-get-them-out |
| The old slave pens | Pehtucl still runs them; with fact 218 set, "The guards swear he was dead." | 26-old-pens, 30-pehtucl-again |
| Ylakez has named Cuetzal (n214 = 32) and the sleepers (n168 = 128) | "Does Cuetzal drink here?" and "It's the ones closest to the pyramid." | 27-does-cuetzal-drink-here, 28-closest, 29-south-gate |
| The basin stopped, the grain open, the pen empty (n169 = 1024, n195 = 20, n168 = 2176) | the doorman is up, the hungry eat, two debtors are gone; "That was us." gets "Don't tell me that!" | 31-doorman-up to 36-a-secret |
| Izel has the pens, Kurzak spared (n215 bits 15 and 10) | the stranger is in the pens, Pehtucl locked up, Kurzak in chains | 37-stranger-in-the-pens to 39-kurzak |
| The count and Pehtucl dead (n215 = 16, n170 = 512) | the dead guest, the dead debtor; "Pehtucl sent us." isn't offered | 40-the-dead-guest, 41-pehtucl-dead |
| One ceramic in the purse | no jar on offer; the party can offer 1, threaten him or ask on | 42-poor-party |
| By night (20:00) | "He sits over there every night", and he does: Cuetzal at (312, 504) | 44-the-name-at-night, 45-cuetzal-at-his-table |
| Cuetzal, without Ylakez | what he does, a jar, how much grain, where it is written down (n195 = 1), 72 to 70 ceramic | 46-cuetzal-talks to 48-the-tally |
| The bartender after that | "Is somebody hiding grain?" is gone, and nobody is sent to Cuetzal again | 49-after-cuetzal |
| A jar bought before the question (n214 = 4096) | the name comes without paying again | 50-name-for-a-customer |

## Learned

- In the pulque house by night `talkface.sh` puts the party on top of Cuetzal's table, and the click opens the USE screen. From square
  (16, 30) he is in sight: `pointer.py look`, a click 12 above his feet, then the lips. From (24, 31) a wall gives NO LINE OF SIGHT.
- People who come by night need a fresh visit: `gameclock.py 20`, a jump to another of the chapter's maps, and back.
- `breakitem.py money=N` alone sets the party's ceramic, for a talk that asks for a price.

## Not played

- The bartender with an empty purse, and washing the jars with fewer than five ceramic: `test_talk_bartender.py` walks them.
- "Tell me about the hungry." and "Tell me about the pens." from every other line: the test walks each road.
- The pen by the south gate freed for real, or the stores opened: their facts were set by hand.
