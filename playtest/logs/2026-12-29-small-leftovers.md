# The small faults left over from the evening playtest, mended and played (2026-12-29)

For 3.0.4 and Recompiled 0.3.4 alpha, branch `claude/small-leftovers` in both repositories. Dark Sun Recompiled at 1920x1080,
both games, from copies of the game folders, never saved after a test edit.

| Fault | What was played | What came |
|---|---|---|
| A member's first page of psionic powers (both games) | The page opened first thing after a start, for a member who isn't the leader | Their own discipline's powers, the right pictures |
| A long description over the talk | Shattered Lands: Look at Ssovan, then TALK | The talk box alone |
| The haunted cell's door (Shattered Lands) | A look at it when open | "The door is already open." |
| Enter the long way round (Shattered Lands, `fountain-user`, a Templar put behind the cell's wall in memory) | Tab, Enter, Enter | First Enter: nobody moves and the log asks. The second: the member sets out |
| THAC0 on the creation screen (Wake) | STR and DEX clicked | One number |
| Letters beside the creation spell window (Wake, Recompiled) | The window opened at three moments | A clean board each time |
| "er" at the inventory's left edge (Wake) | Promere hammer in the pack | Gone |
| The Alliance's stairs (Wake) | A click on the steps; No; again; Yes | Asked once, the party back on the floor at (7,45) after a No, Tyr after a Yes |
| The dark hole and Arslan's note (Wake) | Both scenes | The story's words with no face, Arslan's own words under his |
| Gargal at the Sorrows' gate (Wake) | A look and a word from west, south and east | He answers from each |
| The half-size loading picture (Recompiled) | A build with the old code and a short wait, then the new code | Half size with the old, whole with the new |

**Only tested, not played:** the log's lines for a sale, a lost fight, a chest's trap and Prismatic Sphere; "The monster dissipates.";
Color Spray that reaches nobody; the held member's shot; the keys' names in the pack; Old One-Eye's warning. (His escort's words were
heard with `--run`, but the call that repeats them in the walk wasn't reached.)

**No fault, or the games' own:** the Web spell; the colors as an area opens (the game's own fade, the same in 4:3); one dead body for every creature
of a kind; no word when a wrong key is tried on a lock.

**Learned:**

- Wake keeps the walk map of every area the party has been in inside the save. A mend of the walk map shows only in a game that hasn't been there.
- A step into a box a script watches asks again at every step inside it: after a No, walk the party out of the box.
- A repair that jumps out of a script needs at least three bytes to stand on. With two it writes over the next call.
- `--run` with a talk in it shows the last speaker's face: call the script's own portrait line first, as the story does.
- In this play the END MOVE box didn't open with Space or a click just over the member while Move was left. With the Move spent it opens by itself, and E ends the turn.
