# 25 December 2026 · The two braxat in Draj's arena

**Under test**: `claude/draj-braxat` (PR 1611), Shattered Lands in DOSBox, three games at once, then once on Dark Sun Recompiled
(lists `ds1o-675060cf`). Computer Control played every fight. The parties are the raised saves after the war (A: levels 8 to 10, B: 8 to
11, C: 9 to 12, its experience at the game's limit), their hit points full before each fight, and two people of party A alone.

## The fight

| Party | Rounds | Damage taken | Share of its hit points |
|---|---|---|---|
| A, four | 6 | 95 | 26% |
| A, come back after running away | 5 | 89 | 24% |
| A, for the film | 3 | 62 | 17% |
| A, for the film again (58 of it a Psionic Blast's imagined wounds) | 5 | 146 | 40% |
| A, the finished build | 4 | 79 | 22% |
| A, the finished build, for the film (58 of it imagined wounds again) | 5 | 137 | 37% |
| A, joined with the judge's fight (PR 1608) | 3 | 50 | 14% |
| A, on Recompiled | 4 | 60 | 17% |
| B, four | 3 | 56 | 18% |
| C, four | 6 | 80 | 19% |
| C, again | 6 | 78 | 19% |
| C, for the film | 5 | 30 | 7% |
| Two of party A | 10 | 155 | 83% |

One of party A was knocked out in the worst of the twelve fights of four; the others kept everybody on their feet. With one blow a round, as the book's page has it, the same parties lost 4% to 25%, mostly around 12%, so the braxat now strike
twice, as the Animated Statue does four times. Psychic Crush, Psionic Blast, Ego Whip and the acid breath were all seen, won and saved against.

## The rest of it

- **Papan** calls to a party that comes up from the pens, once, and answers from the ground below her box. Every line of hers up to the
  gate was walked. With the old Announcer spared at the oasis (fact 409) the party can say so.
- **The tips**: Xicotencatl by night at the pyramid's side in the market ("Do you feed anything but the jaguars?"), the bartender's rumor.
  After Xicotencatl's, her first menu already offers "We'll fight your braxat."
- **Let go**: the west door, the two gone, Papan's word, 3,000 experience points (one level gained there). Neither tip is offered again.
- **Won**: she calls it as the party walks on. This first came only on the sand, and a party that had won by the gate heard nothing: the
  layout has a second box there now (12-51, 21-24).
- **Run away**: the corridor to the pens asks, also in the middle of the fight. The fight ends in the pens after a few turns. Back in the
  arena both stand where they stood, and the fight starts again at the gate.
- **The old Announcer after the war**: the film caught his face over the fight, with "It just goes to show you... they may look tough, but
  underneath -- they're nothing!" GPL 3 (at 1068) has him jeer now and then when somebody below half their hit points is struck, and it asks
  nothing about the war. The layout has a hook at 1098 now: no crowd, no old Announcer, and Papan calls down once, "There's blood on the sand! Is that
  yours? Are you all right down there?" Seen in a fight begun with 45% of the party's hit points.
- **Lost** (the party's hit points set to 12): the game ends at the main menu, as after any lost fight.
- **Before the war** (`pens-after-arena`, the second trip): the old Announcer is in his box, the bout starts, runs to its end, and he sends
  the party back to the pens. **Between the escape and the last battle** (`temple-saved`): he is in his box, and nothing of the new stands there.
- **The loot**: one body holds the Braxat Shield +2 and a club, the other a club and two gems (250 and 500).
- **The shield worn**: a gladiator's AC went from -2 to -5. On a preserver/gladiator with a Cloak of Protection +1 it is 2 better, as the cloak doesn't
  work with a magic shield. Its look is a pale round shield with the magic's glow. Party A can't use it at all: a Spellarcher, a Battle Dancer, a
  Poisoner and a Wild Fury druid, whose kits and classes allow no shield.
- **On Recompiled** the same from Papan's call to her call of the win, with no function missing.

**Learned**

- `whereis.py` doesn't list Papan: she is a picture that speaks. Look with `pointer.py look` and `camera.py 330 0`; with the walk pointer up
  the view doesn't follow the camera.
- The kits decide who may use an item, so test one with a party that has plain classes: `canuse.py` says who.
- `DS_WIDE=0` for these scripts on Recompiled. Without it the talk's box took no click and the game looked frozen.
- Raising war-won-C does nothing: it stands at the experience limit.
- A dead body's items open with the look pointer from a few squares away.
