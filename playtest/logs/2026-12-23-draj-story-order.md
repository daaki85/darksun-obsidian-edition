# Draj in another order (issues #1451, #1452, #1455, #1457)

2026-12-23, Shattered Lands in DOSBox, three games side by side (`pens-after-arena`'s party in Draj by `startat.py`; the story's
flags set with `gameflags.py`, never saved after). First on the build before the fix, to see each fault happen, then on the fix.

## The four reports, all real

| Issue | Before | After |
| --- | --- | --- |
| #1455 | The letter with the third member, the speaker's 12 pack cells full. Kalkin takes the letter, "You can't carry any more!" comes twice, no gem, and he counts as helped | "You cannot carry them? Then make room, and come back with my letter." The letter stays and nothing is set. With one free cell the same, and no single gem is left behind. With two free: both gems, the letter gone, his thanks set |
| #1457 | The basin stopped, then Ylakez for the first time: "They're waking up!", and she is never counted as met (word 168 bit 6) | A greeting of its own, and she is met. The second greeting is a different one |
| #1451 | "We'll open his stores.", then goodbye before she asks for his life. With Balint dead: "I asked you not to, if you could help it." | "My father's dead, then. I don't know what to feel." With her plea heard, the old line |
| #1452 | Goodbye to Ylakez at once, then Cuetzal: the party knows whose brother he is and that his father hides grain | Only "What do you do here?" and the jar. After the first jar the question about his father's grain comes once he has named him |

## The same shapes elsewhere

| Who | Played on the fix |
| --- | --- |
| The serf in Teaquetzl | With Ylakez met, his news no longer offers "Who is Ylakez?" or the way into Draj. "Did you find Ylakez?" comes only once he has sent the party. After the basin: "They say everybody in Draj woke up, all at once!" |
| Cuetzal | The robes come with a name for the priest in the hall (Izel) |
| Balint | "Your daughter told us about you." once Ylakez has said whose daughter she is |
| Ydris | Balint dead and the tally in the pack: he still wants it and hands over the tunnel. Balint dead and no tally: he has burned it, the tunnel is free. The tally sold back: he refuses, and "What do you want from us?" no longer opens the bargain again after the news of his brother. Without the bones: "A shapechanger took his place." and "Then where is he?" |
| Xicotencatl | From a party that only fed the woman: "That woman was hungry.", nothing about sleepers |
| The pen's night guard | "We've come for the captives." lets the party in |
| The temple hall | On the way up from the gate: "Something roars in the east passage.", once, so the party can say it feeds the jaguars |
| Chimali | Left at once, then again: "Did anybody see you come in?". "Have you been up there yet?" only after he has named the garden |
| Tionaca | Left at once, then again: "You came back. Have you remembered what you wanted to say?". Her wish comes back only once she has told it |

Not played, only tested: the high templar's and the warriors' replies about the queen, and Cuetzal in the office with his father dead or gone.

## Learned

- **"BAD GPL EXIT" near the serf again came from the save**, a quick save made in Teaquetzl with an older build. `whereis.py Serf` showed
  two, and the leftover's number (20336) belongs to another map's thing by now. Taken off by script, no more such lines.
- **After a look the eye stays up and holds the game**: a jump then says "did not step". Put the walk arrow back first (`pointer.py walk
  60 150`).
- **A click to turn a page (152, 98) when no page is up lands on the map**, on whoever stands there, and can start a fight. Click a talk
  on only while its box is up.
- **A pack with one free cell**: `give.sh`-style fills by script, then `dropcell.py MEMBER CELL` frees cells one at a time.
- **Three games and a test run at once** starve the start: the save's page came up late and the load missed. Start the games first.
