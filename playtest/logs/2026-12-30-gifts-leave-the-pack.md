# Gifts that leave the pack

Issue 1998, from Codex's playtest of 3.0.5. Under test: branch `claude/gifts-leave-pack`, both games on Dark Sun Recompiled 0.3.5 at 1920x1080
(built from its release branch). Wake of the Ravager from Codex's two saves by Abelard's cage, Shattered Lands from `selling-junk-celgor`.

**The cause** is the original game's. An item's word at +02h is a pile's number, but a magic item's spell, whose icon its box shows. A script
that takes 1 of an item (5Ch) counts 1 off that word when it is above 1. Abelard's orange went from 128 to 127 and stayed.

| Tried | Before | With the fix |
|---|---|---|
| Wake: "An orange." from Abelard's menu | "Thanks ever so much.", and the orange still in the pack at 127, another icon | The orange gone, the others' grapes, lemon and star fruit untouched. Asked again, he isn't offered it |
| Wake: Codex's save made after the gift (the orange at 127) | Another spell's icon | 128 within seconds of the load, and Aid's icon |
| Shattered Lands: a gift handed over, 1 of it (39h, Chaya's two in GPL 39) | The two items themselves move to the pack | The same. Nothing to mend, nothing changed |
| Shattered Lands: a gift laid down, 1 of it (2Fh), with Chaya's object 1419 | A copy on the floor, and hers still in her pack | Asked for 145, its spell: hers on the floor and none in her pack |

**Not seen in play.** A fruit used straight on Abelard (GPL 304 at 1C15h): his barrier keeps the party off. With the barrier's squares opened
in memory and the leader beside him, a click on him with the orange did nothing, or put it back in the pack, and his words for it never came. The
mended script is checked by its test alone. Helmine's net, Mehtar's fruit and the Warren Chief's helm are the same commands with other numbers, tested the same way.

**The way.** Chaya's gifts: `JUMPS=1` at the start, `startat.py 31 81 81`, then `startat.py 31 81 81 --run 141c100027` (the part of GPL 39 that
gives them). To lay one down: `--run 2f8f0191058b91004a` for 1, `--run 2f009191058b91004a` for 145. A number above 127 is two bytes,
high first, with no mark: `9c10` is not 1C10h, and the jump then does nothing and says nothing.

**The click with an item in hand** (Wake): DS:1440h reads 3 and 103h by turns while the item is held. That is the pointer's blinking, not an answer.

Water: nothing new.
