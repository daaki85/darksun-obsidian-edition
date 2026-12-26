# 2026-12-24: the Weaver, the Dyer and the Potter of Draj, asked about their trades

Shattered Lands, DOSBox 0.74 with the Loader's patched game, save `selling-junk-celgor`, 320x240, jumps with `startat.py` to
Draj's market (area 46) and to the pens (41). Branch `work/craftsmen`. Story bits set with `gameflags.py` before a jump
(`n138` = 1 for the market, `n168`, `n169`, `n195`), but for Ylakez, who was met in play. Nothing saved.

| Step | Seen | Picture |
| --- | --- | --- |
| Weaver, nothing known of Ylakez | "We have nothing to sell." with the back, the thread, the weaving and Goodbye; no reply names Ylakez | w1.png |
| What do you weave here? What if you can't finish them? | "I can't have templars poking around in the back!" | w2-slip.png |
| What's in the back? | the fleas | w3-fleas.png |
| You're hiding something. We can keep a secret. | she sticks to the fleas; n168 unchanged | w4-hiding.png, w5-secret.png |
| Weaver, with the serf's news | "We're looking for Ylakez." first | w6-news.png |
| What's in the back? | six replies: five on screen and Goodbye under MORE | w7-fleas-news.png |
| You're hiding something. We can keep a secret. | the same two answers, with "We're looking for Ylakez." still first | w15-hiding-news.png, w16-secret-news.png |
| We're looking for Ylakez. | "Not so loud!", and the talk goes on (n168 35 to 1059) | w8-owns-up.png |
| Why do you hide Ylakez? | the bread under her cloak | w9-why.png |
| The next visit | "Ylakez is still in the back." with the same three questions | w10-again.png |
| Ylakez met first (bit set) | "We've met Ylakez.", not "We're looking for Ylakez."; she owns up (n168 99 to 1123) | w11-met.png, w12-known.png |
| Ylakez met first (really: by looking at her in the back) | Ylakez sets the bit herself, and the weaver's reply is there | w14-met-real.png |
| Weaver, everybody awake | nothing changes for her | w13-after.png |
| Dyer, the sister asleep | the greeting with four questions and Goodbye | d1.png |
| Your dye runs into the sewers. We had to climb up through it. | "Then I hope you like green!", and the questions again | d2-climbed.png |
| Who buys all this green? We beat that army. We don't owe you a thing. | the flags, the bill, "That's what the army said, too!" | d3-army.png, d4-pay.png, d5-no.png |
| It stinks in here. | the yellow | d6-yellow.png |
| Is anyone here sick? Who looks after her? | the sister, and the questions again | d7-sister.png |
| Dyer, everybody awake | "Is anyone here still sick?", What did she say? | d8-awake.png, d9-green-face.png |
| Dyer by night | among the vats as by day | d11-night.png |
| Potter, people asleep, bread short | the greeting with four questions and Goodbye | p1.png |
| What's happening in the city? Then why are you still here? | the brother's, the hundred pots; "Why go to your brother's?" leads to the old answer | p2-city.png, p3-stay.png |
| Why doesn't anybody want pots? Your pots look cheap. | the fist of grain; they hold water | p4-want.png, p5-cheap.png |
| What's that stone by the west wall? Where did they take the gem? | word for word as before, and the questions again | p6-gem.png |
| Potter, the grain stores opened (n195 = 16) | the same greeting; the beetles | p7-grain.png, p8-beetle.png |
| Potter, everybody awake and the stone lit (n169 = 1024, n168 = 33891) | the pot he sold, the three he offered, the hum | p9-awake.png, p10-sold.png, p11-mother.png, p12-hums.png |
| Potter, everybody awake and the stone still silent (n169 = 1024, n168 = 35) | the stone and the gem, word for word, and the questions again | p14-stone-awake.png, p15-gem-awake.png |
| Potter by night | not there | p13-night.png |

## Learned

- A jump leaves Draj's visit rolls (`n170`) set, so the people of the last hour still stand there: the Potter was out at night. Go to
  another map (the pens, 41 99 57), set `n170` to 0 there and come back.
- Don't jump by way of the sewers (40): the Drajian messenger can come there with his slaads, and that is a fight.
- `talk.sh`'s jump puts the party on top of Ylakez, and the click picks a party member, which opens the USE screen. Every later click then
  misses: Escape first, stand at 46 58 27 and look at her from there.

## Not played

- The story's own ways to three of the facts: the grain stores opened, the sleepers' basin stopped and the gem put back were set by hand.
- The dyer's new questions by night, and the potter's stone with only the grain stores opened: `tests/test_talk_craftsmen.py` walks them.
- "Ylakez fed half this street, and you killed her!": that line isn't on this branch. The talks keep it first when it comes.
