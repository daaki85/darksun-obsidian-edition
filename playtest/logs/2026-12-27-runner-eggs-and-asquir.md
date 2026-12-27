# The red egg and Asquir's questions (2026-12-27)

Branch `claude/runner-eggs-and-asquir`, on `claude/talks-keep-place`. DOSBox, Wake of the Ravager, the Loader's copies.

**The red egg** (object 1703, GPL 241 at 866, region 36h). The pit's view is set by GPL 238 at 4436: a jump straight into
the pit shows another room, so run that call (`startat.py --rav 0x36 70 38 --run 14115400ee`, twice if the room comes). Look at
the egg, then the hand button.

| Mend tried | Seen |
|---|---|
| None | "too far away to get the egg", the egg on the pointer |
| The distance test alone | "picks up the egg and puts it in her pack", a white egg in a pack, the red one still on the pointer |
| The distance test, TAKE (92) | the same |
| The distance test, `34 (15, 38)` or `34 (15, 39)`, the old 94 | the same |
| The distance test, `34 (15, 39)`, TAKE | one white egg, the pointer empty, no 1703 on the map |

**The white eggs** go when Runner has been spoken to and the party then comes to Traxiss: GPL 244 at 199 moves them away with
Runner near. The game's own story, in the walkthroughs of the original too. Left alone.

**Asquir** (GPL 104, a save from before his first talk, global number 166 at 0, Charisma set to 25 in memory; his talk by
`--run 1400010068`):

| Question | XP | Number 166 |
|---|---|---|
| "How can I kill the soul shards?" | 250 | 2 |
| The same in a later talk | none, the calmed answer | 2 |
| "Who is the other shadow?" | 250 | 34 |
| "What are those gray things?" | 250, the calmed answer | 16 of a fresh count |

The tests ask all fifteen, failed and calmed, in two rounds.

**Calls that keep a talk's locals**. The list of 211 calls that lose a talk's locals was too long: with a `34 (29, ...)` before the
call and a `34 (30, ...)` after it Wake keeps them. Played: two eggs sold to Notaku pay 2,400$ (the count is read after the
bracelet's call), and without the mends of the log before this his first deal for two air drake hides pays 2,000$ and is
noted (number 86 from 32 to 800), and Asquir answers as calmed at the first try, on the gray things and on the soul shards. The same on b230819fe, before any
of these mends (there the talk closes after the deal, which `hide_count_3` and `hide_count_4` mend). The two stay as guards.

Read, of the calls with no such pair: none left that costs a player anything. In Shattered Lands a gift to the
beggar woman (GPL 33 at 936) takes no money, because the sum is lost at the award before it.

Not played: Asquir's other twelve questions, and the recompiled program.
