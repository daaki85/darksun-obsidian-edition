# 2026-12-22: the Lanterns of Continual Light and Continual Darkness

Under test: branch `claude/continual-lanterns`, both games in DOSBox 0.74 with the Loader's patched games. Saves
`grate-user` (Shattered Lands) and `ravager-roost` (the sequel), nothing saved by hand after an edit.

**Worn in Shattered Lands** (outpost, area 24): the dark at 01:00, continual light at 01:01, both at once (they cancel where
they meet), the dark at 12:00 ([img](img/2026-12-22-continual-lanterns/dark-light-both-day.png), left to right, top to
bottom). In the inventory the lantern sits in its own square and its box says 2,500
([img](img/2026-12-22-continual-lanterns/inventory.png)).

**The false patriarch** (from area 22 by day: `gameflags.py n165=0 n178=256 n163=0`, `startat.py 24 63 54`, the eye on him
at 162,85, his box's lips at 183,119, "Ask him, lady."). The dark falls as he changes, before anyone's first blow
([img](img/2026-12-22-continual-lanterns/patriarch.png)). Every blow in it says "-4 in magical darkness, +4 target in magical
darkness". It ended when he died, and his body gave the lantern. First tried, nothing went dark: his lantern stayed in his
pack (`people.py` didn't know the lantern square).

**The lamp keeper's box** (area 22, `startat.py 22 13 39`, the eye on it, its third button): trap disarmed, the message
([img](img/2026-12-22-continual-lanterns/keepers-box.png)), and the lantern in the pack.

**The sequel.** Both lanterns worn at night in the Roost. The Crypt's Urik dead (thing 230, by `startat.py --rav 0x43 90 17`)
gave Lantern/Light. Solurnis isn't on El's temple's map until a script places him: `startat.py --rav 0x37 44 44`, then
the same with `--run 259101b48f018f2c8f2c8f068f00`, and a step or two.

| Found | Cause | Now |
|---|---|---|
| Solurnis in plain light | the Loader doesn't dress the sequel's people: his lantern stayed packed | a foe there that carries one sheds it ([img](img/2026-12-22-continual-lanterns/solurnis.png)) |
| 5 of 120 grabs were stripes ([img](img/2026-12-22-continual-lanterns/stripes.png)) | the night pass kept the VGA's 256-colour bit off while it drew; the dark makes the pass longer | 0 of 160 (and 0 of 100 in Shattered Lands) |

The fight with him (sword pointer, a click on him): Thy'rokh's three blows each had both darkness parts, and Tab's chance
said the same number the blow needed (12+). He died in round 1.

**Water**: the lamp keeper's tunnel (22) has jars at (99,60), as its layout says; none seen in El's temple round (44,44).

## On Dark Sun Recompiled (its PR 327, the same helpers)

| Played | Seen |
|---|---|
| Shattered Lands, `grate-user`, the wide view, 01:39 and noon | the dark round its wearer; continual light beside it cancels it where they meet |
| the outpost by day, the sword on the patriarch | "THAC0 17, -4 in magical darkness, +4 target in magical darkness = 17" |
| `rest-no-call-user`, the ring | rested 8 hours, the dark still there |
| Wake, `ravager-after-ambush`, a Draxan beside (90,12) | both darkness parts in each blow |
| Wake, `ravager-roost`, Reyhan's room | rested 8 hours, the dark still there |

No "no function" in any log. The lanterns were given in memory (`giveobj.py`; in the sequel an item's object made -22760,
slot 55), nothing saved.
