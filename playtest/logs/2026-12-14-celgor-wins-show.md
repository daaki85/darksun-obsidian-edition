# 2026-12-14: what happens when Celgor wins the opening show

**Under test:** Daaki's question, "what if Celgor wins?" (the arena's opening show: the Defiler against the
Rampager). Build: obsidian-edition at 9049713, DOSBox 0.74-3, a new game (`start.sh`, autosave and quick save off).

**The script:** GPL 2 at 2524h (the Loader's copy is the game's own there: bytes 2524h-263Fh unchanged) prints
"This day the mage Celgor will battle...", runs the show as an arena bout (22h action 14), then calls the
gladiators ("Step forward") whatever came of it. Nothing tests who won, and no later script names Celgor or the
show (every script's strings searched for "Celgor" and "rampager").

**Forcing the win** (memory only, no save): `/tmp/celgor/pin.py`-style loop from "Watch and enjoy" on, holding
the Rampager at 1 HP and the Defiler at 150 by name (an edit before the bout's Round 1 is lost: the bout makes
its creatures afresh). Celgor killed it with his Bone Dagger; the sligs set to 1 HP to end the bout. Then
"Gladiators: Step forward", the walk in, the Announcer's lines and the first horde, exactly as after his death.

**Where Celgor goes:** as the bout ends a living Celgor leaves the map at once: his creature record (6) keeps his
HP but its object is 0, and no map thing has him; the first horde then takes his slot. No body, so no Bone
Dagger (nor the mod's torch). Unforced, two new games: the Rampager won in 1 and 2 rounds; one game with only
the Rampager at 1 HP (written late): the Rampager's fear kept the Defiler from attacking for 15 rounds and the
Rampager still won.

**Water:** none new (the arena).

**Ravager:** no show fight in its opening; nothing to compare.
