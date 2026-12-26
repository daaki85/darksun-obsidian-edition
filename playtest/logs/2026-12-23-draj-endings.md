# Draj: the endings, the robes and the obelisk

2026-12-23, Shattered Lands in DOSBox from `pens-after-arena`, Draj's layouts
([now in `areas/sl/`](../../obsidian-edition/areas/sl/DRAJ.md), then in a folder of their own) copied into `areas/sl/`
for the play. The win and the state of the city were faked in memory (`gameflags.py 138=1 264=0` and the numbers of
[the layouts' table](../../obsidian-edition/areas/sl/DRAJ.md#saved-numbers), autosave off, nothing saved), and the places
reached by `startat.py`. The fights at the grate were started, not fought out.

| What | Seen |
| --- | --- |
| Obelisk, no gem | Look names it. Use: "There is a hole in the obelisk." |
| Gem's chest, templars' post | By day Izel warns the party off. By night the gem is in it. |
| Obelisk, gem in | Its picture changes and stays so after a second Use and after coming back. |
| Llod's Rod | "I sense 1 active obelisk", the reply "Market of Draj.", "already in the market of Draj", and both ways: the pyramid to Teaquetzl to the market, set down beside the obelisk. |
| Cuetzal, at night | "Can you get us past the gate guards?" brings the robes. |
| Robes | The avenue's guards and the night watch beg pardon, the temple gate opens by day, the hall's priest asks who sent them, the Jaguar Warriors take the party for templars. |
| Potter, by day | What the stone is, who took its gem and where. |
| Grate, house robbed | "Ydris knew you'd come this way! Get them!": two half-giants and two house guards. |
| Grate, grain opened | The people of the market stand in the guards' way, then the grate asks. |
| Grate, neither | "The king wants their hearts!": three guards with bows and two Jaguar Warriors. |
| Teaquetzl | The serf goes home, the pages of what became of the city come in order, and the pen's, the garden's and the Alliance's people stand there on the next visit. |
| Pyramid, bowl carried down | The rooms behind the kitchen are empty. |

Found and fixed on the way:

- **Ydris's men never came**, though their line showed: 13 kinds of people were on the map by day, and the game has 12
  character sheets besides the party's. The townsfolk now share one (`"like"`).
- **The talk log's names**: Chimali was "Old One-Eye", the Moon Priest "The Wyvern Master", from their faces.
- **Replies stood four spaces in** instead of two, on every new map (PR 1391).
- **No award was told**: each now has its message, which plays the fanfare.

No water, jug or waterskin on the way but the market's roofed well.
