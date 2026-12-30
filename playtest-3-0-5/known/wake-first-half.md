# Wake of the Ravager, first half: 28 December, evening

Played 20:29 to 01:10 UTC on 3.0.2 / 0.3.2 alpha (mod 05ab9afcb, Recompiled 91f9b52), wide view, players' default settings. A new party from the
creation screens: a gladiator, a ranger, a druid, and a preserver/thief. No test edits and no jumps. The game's memory was only read, to aim clicks and count hit points.
Pictures and saves are in `wake-first-half/`.

**No lost save, no lost item, no crash.** One find can hold the main story up (1), and one makes the game easier without a word (2). Both are mended on branches of their own, and so is find 3.

## Finds, worst first

| | What the player sees | How to see it again | Original? | State |
|---|---|---|---|---|
| 1 | **Arslan runs off to the Veiled Alliance and is home again without a word.** Until he tells of the hidden stairs, the button on the bath house's basin does nothing, so the story stands still. About ten tries failed, with animations on or off | Load `saves/before-arslan-walk.SAV` (at the inn), talk to Arslan, "Yes, let's go", follow him | Yes: his five-minute wait used a clock left over from hours before | **Mended** on `claude/arslan-waits`. Played from the same save, 3 of 3, animations on and off: `arslan-told.png`, then `cabinet-open.png` and `matthias-welcome.png` |
| 2 | **Balanced turns to Easy at the first load of a save.** Foes lose half their hit points and nothing says so | New game on Balanced, F5, load it, look at Preferences: `difficulty-easy-after-a-load.png` | The first load is the original's, the quick save's part is ours | **Mended** on `claude/wake-starts-balanced`, handed over 21:35 UTC: `difficulty-mended-after-a-load.png` |
| 3 | **A new gladiator starts with a Metal Longsword +1 in each hand, and one taken off can't go back**: "CANNOT USE TWO HEAVY WEAPON:". Just trying another weapon on loses the pair for good. `two-long-swords-refused.png` | New gladiator, take off the second sword, put it back | The start gear is the original's; the mod's item weights made the pair too heavy | **Mended** on `claude/gladiator-second-sword`: the second weapon is a Metal Short Sword +1, which goes back (`gladiator-new-pair.png`, `gladiator-sword-back.png`). The coordinator's pick; Daaki can still change it |
| 4 | **Oberhan's key opens his east door only on one small spot.** The party must stand right at the door, and the click must land on the wall about 100 dots above the door's ring. Elsewhere nothing happens, and a click a little to the side drops the key behind the wall. About 15 tries, 7 minutes. `key-behind-the-wall.png`, `oberhans-door-open.png` | Templars' offices, the door by 107,8 | Not compared | Open |
| 5 | **S in a shop sells the Stone Pick just bought**, which the Sorrows need. The box shows only the sum, not the things. `s-key-offers-the-stone-pick.png` | Buy it, press S, YES | Ours | Open |
| 6 | **Tab and Enter on a foe with no free square beside it** sends the member the long way round, about 25 squares, once towards a Great Feyr. The log's "can't reach" comes after the turn is spent | A foe in a corridor with a friend before it | A click does the same | Open |
| 7 | **Bones and small things on the floor take a click only on their drawn dots**, though Alt draws a ring round them. One skeleton took eight tries, a bracelet three | The key's skeleton in the ruins, by night | Yes | **Mended** on `claude/small-things-click`: a click anywhere in the ring or on the picture takes the thing, both games |
| 8 | **The wrong name in the talk and the Journal.** The bald man in the overheard scene is "Kalaobuta", but she is the red-haired woman fought after it. Reyhan's goodbye has "the head digger" for a speaker. The seller at 36,70 is "The Alliance trader" from the first day, which gives away that Tasarla is a spy, long before Aleka tells it | The cabinet in Oberhan's offices; Reyhan's goodbye; the seller's first greeting | The names are ours | Open. Tasarla's was on 27 December's list too (`speakers.py`, face 33); a plain "The trader" would keep the secret |
| 9 | **A confused member gets no XP for a kill**, and that share is lost, as is a fallen member's | A hulk's gaze, then the kill | Not compared | Open |
| 10 | **Alt gives no ring and no name to Reyhan or Sirah**, nor to Aleka, though all can be talked to. `alt-reyhan-no-name.png` | The inn; the offices; the Alliance | Alt is ours | Open. The same fault as Kimindi's |
| 11 | The loading picture comes up at half size, with a bite where the pointer stood. 3 of 3 loads across regions. `loading-picture-small.png` | Enter Under Tyr, or load a save there | Not known | Known (beyond Tyr 13), now seen often |
| 12 | Giant skeletons leave the body of a man in green, 5 of 6. `giant-skeleton-leaves-a-mans-body.png` | The ruins Under Tyr | Not compared | Known |

## Small ones

- **Creation**: the new THAC0 is drawn over the old number after the scores change (`thaco-over-old-number.png`); stray letters beside the spell window (`stray-letters-beside-spell-window.png`);
  after a change of race the log's line about age names the character made before.
- **Combat log**: loot taken with T is written twice, "takes" and "receives"; names say the kind ("Fruit" for the orange, "Key", "Scroll"); nothing is written for a defeat, for Notaku's
  Chatchka, or for one thing sold with SELL; a chest's trap is only "takes 18 from Magic Missile"; "-1 moonlight" and "under the open sky" inside the templars' offices and the skeletons' house in Tyr.
- **Boxes**: S leaves gems and says NOTHING TO SELL over a pack with ten of them; a chest's box says Pethius finds a scroll, but with a full pack it goes to Khamarr with no word;
  in the look window on Kalaobuta's note the first icon shuts the window, and the second one reads.
- **Pictures**: at the dark hole and when Arslan reads the note, the story's words stand under the last speaker's face (`hole-text-with-frangels-face.png`); through the cabinet, the view stays on the
  old room while "Spies!" is said.
- **Sight**: "NO LINE OF SIGHT" to Gargal at the Sorrows' entrance from three sides, with him in plain view. He answers only from straight east.
- **After a load** animations are off again, whatever was set before it. Not checked: whether a new game starts with them on.
- **The Trader** says the thieves' way is "beneath a table in the back room". It is inside the big chest in the one room.
- **Words**: Tasarla "I can only help you if have a specific task in mind" lacks "you"; Matthias still puts Aleka's office "west" of the entry hall, and it is east (27 December); Notaku "Where am I suppose to get snake eggs?"; "the monster dissipates" with a small first letter and no full stop; Ladle hopes the party liked a pie nobody ordered; Bloodletter's
  book leaves a quote open on page 5; the bones and the trash pile give nothing for forty strokes of the pick, with no sign that it helps.
- **Stairs** in the Alliance: a walk click on the steps does nothing. The party must step on the one square at their foot.
- **Manual**: FIRST-EVENING says the fallen "wake when the fight is won" and leaves out bleeding.
- **A new gladiator** has Dragonsbane +4 in the pack and nothing tells of it.

## How the 3.0.2 rules feel

- **Bleeding** is good. It turns the third round into a race, and it did so in four fights. One death came from it: the druid fell at -9 and bled to -10 at the next round's start, before anybody had a
  turn. Everyone else woke with 1 hit point. In easy fights it changes nothing.
- **Raise Dead** was never cast. Both deaths came before the druid could, and a reload was quicker. I can't say how its roll feels.
- **Night vision** is hardly noticed. The blue picture is pretty; its -1 is only in the log. In the ruins the brown evening tint comes all at once, in the middle of a fight.

## How hard the fights are

Forty-two fights, two reloads: one with two dead, one whole defeat. Until 21:13 UTC the game stood on Easy by fault 2, so only the later ones, about thirty, are on Balanced.

- **Hard**: a Great Feyr (100 HP) took 115 from the party, and three in a row were the defeat. Rested, with spells cast first and a narrow place to stand, two at once cost 37 and then 78. Five Draxan
  soldiers in the street took 222, about 62 of it from my own second Fireball, and nobody fell.
- **Medium**: three thugs and thieves outside the inn, for a party that hasn't rested. That was the first reload.
- **Easy**: umber hulks, revenants and aurumvoraxes from level 8 or 9 on. Two fighters kill a 50 HP foe in a turn, and most of these fights cost 0 to 45.
- Rest, spells and a narrow place decide it, not levels. That feels right.

## What was played

The start, Tyr's ambush, the inn, Notaku's feyr teeth and skulls, Shandel's villager, Under Tyr's ruins, the stone pick's treasure, Bloodletter, Acar and Boric, Fayina, Oberhan's offices, Kalaobuta,
Arslan, and the Veiled Alliance: Matthias and his book, Aleka, Nnamdi, Silvain, the healing font, and Tasarla's password. All of these worked. The font cured the feebled minds the book gave.
Not reached: Kovar, the pyramid, and everything after.

## Mended

- `claude/wake-starts-balanced`, commit 83e4212d3 (find 2).
- `claude/arslan-waits` (find 1), handed over 00:46 UTC. Its log is `playtest/logs/2026-12-29-arslan-waits.md`.
- `claude/gladiator-second-sword` (find 3), on a branch of its own so that it can be dropped.
