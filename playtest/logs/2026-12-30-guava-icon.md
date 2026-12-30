# The guava with Dust Cloud's icon

Daaki's report: one guava of several didn't look like poison. Under test: branch `claude/guava-poison-icon`, Shattered Lands, DOSBox at
320x240 and Dark Sun Recompiled at 1920x1080 (built with the branch), on Daaki's own saves from the slave pens.

**The cause** is the game's own. An item keeps its spell twice: the word at +02h is the icon in its box, the byte at +0Fh what it does. When a
script gives four of something from a person's pack (39h, DSUN.EXE 6B143h), the game takes 4 off the word at +02h, as off a stack's count
(6B2FFh). Pehtucl's guava went from 120 (Poison) to 116 (Dust Cloud), or to 4 (Chill Touch) when the pack was full.

| Tried | The game's script | With the fix |
|---|---|---|
| The deal, room in the talker's pack | Four good ones given, one of his own at 116 (Daaki's save) | Four given and his own four, all 120 |
| The deal, the talker's pack full | One guava on the floor, at 4 | One on the floor and his own four, all 120 |
| Daaki's save with the one at 116, DOSBox | Dust Cloud's icon | Poison's icon |
| The same save, Recompiled's wide view | Dust Cloud's icon (Daaki's picture) | Poison's icon, "Eating it: Poison" |

The two deals were played with the dice log stopped, so that its mend of saved items couldn't hide what the script did. No guava was eaten.

**The way.** `teleport.py 264 1432 100 1312`, `walkto.py 200 1432`, the eye on Pehtucl, the lips, "I accept the proposition." (60,167). A click on
him with the walk arrow made him hostile. Room in the pack: the link of an item record in the talker's list set to 9999 (never save after).

Water: nothing new, the slave pens are in [the route](../ROUTE.md#water-for-resting-an-idea-for-later).
