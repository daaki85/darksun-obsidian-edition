# Wake of the Ravager with no Shattered Lands on the computer (2026-12-26)

Dark Sun Recompiled (its `main` at c8944e6, built with the mod for the sequel), 1920x1080, the Loader's own `play --ravager`
with no `game_dir` in settings.json and none for the Loader to find; a clean GOG copy of the sequel.

**Before** (the Loader of 7d4440c4f):

| What | Seen |
|---|---|
| A new game's opening ambush | The combat log's panel empty: no header, no lines. The dice log itself wrote all of it |
| Ar'Anda's inventory | "+1 Shadowseeker" in the weapon lines, the right hand's box empty |

**Causes.** `dicelog._game_font` read the font from Shattered Lands' folder only. The items the Loader gives in the game itself
(Shadowseeker; a new warrior's +1 weapon where the sequel has none; a fire cleric's obsidian mace) show objects that
`ravgear.from_files` makes, which needs Shattered Lands' files.

**With the fix:**

| What | Result |
|---|---|
| The opening ambush | PASS: the header, the buttons and the lines |
| Alt held out of a fight | PASS: Scroll, Sandals and Body over their rings |
| Shadowseeker in Ar'Anda's hand | PASS: the mod's own drawing, "Metal Shadowseeker" under the pointer |
| The seven others (`ravsetitem.py`, into two backpacks) | PASS: each has a picture. The great axe reaches past its box as the sequel's own does |
| The Journal after the opening talk, "Draxan" learned before | PASS: "Bakula" |
| An entry written as "Draxan" by the earlier Loader | PASS: headed "Bakula" now |

**Who she is.** The sequel's script 146 is the opening talk, the only one to show portrait 54. Arslan's (131) says "with Bakula when
she was killed" and "what you were talking to Bakula about at the gate", and the note of script 26 is written to "Bakula". Earlier logs
call her Kael, a name found nowhere in the game's files. Acar's servant (Bohumir) speaks under portrait 20.

**Still for players with both games** (by design, their pictures are Shattered Lands'): the mod's other new items in the sequel's
shops and on its people (torches and lanterns among them), the class outfits, the Spellarcher's spell arrows, Shattered Lands' stone on the screens, and the
letters a party brings along.

Not played: a new warrior made without Shattered Lands (its weapon's picture was looked at in a backpack instead), DOSBox.
