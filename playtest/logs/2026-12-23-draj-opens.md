# Draj before it opens: Pehtucl both ways, the walk in, and the last changes

**Under test**: `claude/draj-opens`, Shattered Lands in DOSBox, the layouts where the mod keeps them (`areas/sl/`). Three games, each
with its own folder and display. Party: `pens-after-arena` raised to levels 8 to 11, the last battle's win set by hand (138=1, 264=0).

## Pehtucl

| Case | Seen |
| --- | --- |
| Killed in the pens, then the war won | Fact 218 is set as the party leaves by the grate (GPL 137 at 463h), not at his death. In Draj he stands there once, with his own face: "You! You killed me, and I remember every moment of it. What do you want now?" 2,000 ceramic, the key, then the guards. The money is back in the party's purse once he dies |
| Never killed | "You got out of here, and you came BACK?!", 1,000 ceramic, the key, the guards |
| "Don't make us kill you again." (only at 2,000) | "You'd do it, too....", and a throw against the speaker's CHA. d20 = 19 against CHA 20: he gives the key. d20 = 9 against CHA 1 (set in memory): "But Tectuktitlay would only raise me again. So go ahead! Guards!" and the fight |
| Spoken to again after he gave in | "What are you waiting for? Take them and GO!" The door's guard: "He just yelled at me to let you through. What did you SAY to him?" With the four gone, on a later visit: "If Tectuktitlay asks where those four went, you killed me again. All right?" |
| Struck without a word | He and his guards fight. Before this change his guards looked on |
| A guard of the pens struck | All four fight, and only once |
| The captives | Down the grate, 5,000 XP. Nobody in the pens on a second visit |

Not tried: "Give us the key, or die.", and a purse with too little in it.
The writing review reworded some of these lines after the plays (his guard has one more, for a cell that is already empty).

## The walk in

On foot, each way: Teaquetzl and the white sands, the fields, the sewers by the big drain (26 and 31, 93), the green pipe
(121, 40) up to the market, the market and the villa, the market and the pyramid at night, the market's grate and the sewers, the
sewers and the old pens. A save made inside the market loaded whole. The fourth messenger met the party at the big drain, was
killed (letter 4 intercepted), and wasn't at the green pipe afterwards.

- **The drain nearest the fields' gate (102-105, 76) is a dead end** unless the party pulled the sewers' lever before (fact 478).
  The serf now names the big pipe.
- **A save made on one of the chapter's maps with an older build** names triggers that are gone: "BAD GPL EXIT" at every click, till
  the party leaves the map. No player has such a save.

## Faults found, and mended on this branch

- "The pens are quiet. Most of the cells stand empty." came under the face of the last person spoken to, on another map.
- Guards killed with Pehtucl stood at their posts on the next visit.
- Maxtlixoco's Jaguar Helm put its Blur on a Jaguar Warrior: the effect went on in the first second, and the map numbered its things
  afresh 1.7 seconds later. On a second visit nobody had it. The Loader now waits 3 seconds and looks again each pass: in the log
  "Blur on Maxtlixoco" once, on both visits.
- The obsidian golem and the jaguar came from Wake of the Ravager's files. The golem is ours now (seen standing, walking and in a
  fight on map 48).

## On Dark Sun Recompiled

Built with DSCLOG 2be18bf9 and DSCLOG2 6a535b2f (before Prismatic Spray came in), no function missing: Teaquetzl's talk, the jump to the pyramid, Maxtlixoco's Blur,
a fight with the golem, and a rest in the pens (`rest-no-call-user`).

**Water**: Teaquetzl's wells (64, 56) and (63, 79); the fields' canals and a stone well at (24, 82); foul channels in the sewers;
a pool round a fountain in the old pens (62-74, 81-93), seen on the map's picture only.
