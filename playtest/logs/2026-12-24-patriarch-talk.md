# 2026-12-24: the Patriarch of House Tsalaxa's new talk

Shattered Lands, DOSBox 0.74 with the Loader's patched game, save `selling-junk-celgor` (85 ceramic), jumps with `startat.py` to the
outpost's hall by day. Branch `work/patriarch`. Story bits set with `gameflags.py` (n164, n165, n166, n178) where a road needed them.
Nothing saved. Played twice, the second time on the final wording. Not repeated then, their lines being the same: Six hundred and fifty it is.,
Do you have any more work?, the visit after the pay, hired at 500, the young killed, and the start of the fight in the hall.

| Step | Seen | Picture |
| --- | --- | --- |
| The first meeting | "Travellers!" with Who are you?, What kind of work?, We're not for sale. and Goodbye (n164 = 1) | `01-first.png` |
| Who are you? Do you come from Draj? | his house, then "I have not seen Draj for a year"; the work is still on offer under both | `02-who.png`, `03-draj.png` |
| What kind of work? How much will you pay? | the raids, then 500 | `04-work.png`, `05-pay.png` |
| That's not enough. | "Give me a good reason to pay more" with two reasons, Five hundred will do. and Goodbye | `06-bargain.png` |
| We fought in Draj's arena, and lived. | the quiet threat; "Is that a threat?" "No, it is a price." | `07-slaves.png`, `08-price.png` |
| A lost skimmer costs you more than that. | 650 (n165 bit 14) | `09-offer.png` |
| Goodbye at the 650, and back | the 650 still stands, and We'll stop them. takes it | `47-offer-stands.png` |
| Six hundred and fifty it is. | hired (n164 bit 1); the next visit has "How much will you pay?" with the 650 | `10-accept.png`, `11-hired.png`, `12-agreed.png` |
| The raid fought, at 650 | paid once: 85 ceramic to 735 | `13-pay650.png` |
| Any more work? What did they want here? | none; plunder, and meat | `14-after.png`, `15-plunder.png` |
| One raider talked about hatchlings. | "nothing under my floor but salt"; We never said anything about a floor. ends the talk | `16-salt.png`, `17-floor.png`, `18-ended.png` |
| Paid, the next visit | "You have your ceramic", no second pay | `19-paid.png` |
| We've seen your pens. | the thousand, and six replies (one under MORE) | `20-pens.png`, `21-offer.png` |
| You keep children in cages! They'll die there! | the arena, then "The house is paid before the fight" | `22-arena.png`, `23-die.png` |
| Why pay us to say nothing? | what more guards would cost him | `24-why-pay.png` |
| Free the children, or we will. | the captain and four guards; no fight | `25-threat.png` |
| Keep your thousand. | n165 bit 13; the money stays 735 | `26-refused.png` |
| The next visit | About the young in your cellar.... "The thousand is still yours" | `27-back.png`, `28-still.png` |
| We'll keep quiet. | 735 to 1,735 (n164 bit 8); the cages are not on the menus any more | `29-kept.png` |
| Fight your own battles. We're not for sale. | both leave the work open | `30-braver.png`, `31-first-again.png`, `32-weapons.png` |
| The first visit with the cages already seen | We've seen your pens. is on the first menu too (n164 = 513) | `48-first-pens.png` |
| Why do they raid you? and on | the honest work, the guards he buried, and They want their children back! to the thousand | `49-why-raid.png` to `52-children-back.png` |
| Make it eight hundred. | back to 500, the talk ends, bit 14 gone; the next visit offers the work as before | `33-greed.png`, `34-met-again.png` |
| Hired at 500, the raid fought | 1,735 to 2,235 | `35-hired-500.png`, `36-pay500.png` |
| The cages opened | "Thieves!"; You kept children in cages! | `37-thieves.png`, `38-sold.png` |
| The same after his thousand, the raid unpaid | "I paid you a thousand"; You still owe us for the raiders. pays nothing | `39-cheated.png`, `40-owed.png` |
| The young killed | nothing about the cages on any menu | `41-young-dead.png`, `42-young-dead.png` |
| The hall called | as before: "Ask him, lady.", his wife's question, "Enough of this!", he changes (n178 = 264); in the first play the fight with him and three guards began | `43-hall.png` to `46-changed.png` |

## Learned

- He is not in the hall if the visit's roll (n165's "Audience roll", bit 0 to 4 and 10 set: 1055) is written before the first arrival.
  Leave n165 at 0, let the map roll, and write 1055 plus your bits after it.
- `talk.sh` missed him twice, with the USE screen up in place of the talk: Escape, and the same call again.
- `gameflags.py n165=` writes the dice bits of that number too: read it first and add your bit.

## Not played

- The raid itself, his wife's talk and the fight after the unmasking to its end: the raid was set with n166, and the fight was left once it
  had begun.
