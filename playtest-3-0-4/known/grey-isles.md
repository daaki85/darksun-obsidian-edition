# The Grey Isles, second round: 28 December 2026, 3:25 to 8:25 PM

Played on Obsidian Edition 3.0.2 and Recompiled 0.3.2, wide view; from about 5 PM on the mended Recompiled (620c6e3), which has not stopped since.

- **First party** (Khamarr, Alura, Finster, Zertus, levels 7 to 10): the ruins, the maze, the ruler, the ending, the way back and the pact. Their weapons were raised to +2 for the first round. No foe was weakened and no hit points were raised.
- **Second party** (levels 9 and 10, a test copy): the raid on the pier, the pay, the hush money, the captain's guards, and the leaders struck before their talk. A test tool took it from place to place and set the hour. For the "killed outright" cases below, a test tool also set the foes to 1 hit point.

Pictures and saves are in `grey-isles/`.

## Finds, worst first

### 1. The game closes when a two-handed weapon is picked up with a one-handed one in hand (Recompiled 0.3.2; mended)

- **What the player sees**: in the inventory, a click on a two-handed weapon closes the game at once. All play since the last save is lost. It happens every time.
- **When**: the member has a one-handed weapon in the main hand and picks up a two-handed one. Seen with a Stone Lotulis +1 and with an obsidian Great Sword, a club in hand both times. A shield, a club, or a great sword beside another great sword are fine.
- **Again**: load `crash-save-SAVQ07.SAV` as SAVQ07, open the inventory, click the lotulis in Khamarr's pack (left column, last row).
- **A way round it**: empty the main hand first.
- **The original**: no; not in DOSBox either, and 0.3.1's lists don't hold the entry that causes it.
- **Mended**: Recompiled branch `claude/helper-return-twice` (620c6e3), with a test. A first try (7a0ccab) stopped the party from resting, so use only 620c6e3. Both cases played on it: the weapon is picked up and the right slots light up (`two-handed-mended.png`).

### 2. The ruler, struck before his talk, dies as an old man (3.0.2; mended on a branch)

- **What the player sees**: attack the ruler of the Fear Maze instead of talking, and he dies in a blow or two with 15 hit points and 65 XP. His court of six stands still, and there is no last fight. The false patriarch does the same, and his Lantern of Continual Darkness is lost. The false Dirssa was built the same way; that one was read, not played, before the mend.
- **Again**: walk up to any of the three, choose the attack pointer and click him.
- **A fourth one**: the false prisoner in the maze's cell, told "Not yet. Goodbye." and then struck, died as an old man too (15 hit points, 65 XP). Now "He laughs, and his face runs like wet clay. Then the cell is empty." On the same branch.
- **Picture**: `ruler-dead-court-still.png` (before), `patriarch-struck.png` (after).
- **The original**: these maps are the mod's own.
- **Mended**: mod branch `claude/disguises-struck` (c019e8354). The first blow brings out the true form and his guards. Played with a miss, a wound, a killing blow, the power Domination, a caught thief and a save made in 3.0.2. For the release after 3.0.3. The coordinator chose this for the patriarch and Dirssa; it is easy to change.

### 3. A full pack keeps the healer's fruit after "You put everything back" (3.0.2; mended)

- **What the player sees**: at the healer's bones in the Fear Maze, with a pack too full, the text says everything was put back. One fruit stays in the pack, holding another spell, and more can be taken this way for every cell freed.
- **Mended**: mod branch `claude/full-pack-puts-back` (4f56c6f3c). No other search in the maps has this fault.

### 4. A full pack is refused without saying whose (small, mended after the playtest on `claude/isles-last-finds`, ee3037a8c)

At the ember vent in the Curse Ruins: "You can't carry any more! You put everything back." Only the leader's pack was full; three others were empty. Picture: `ember.png`.

### 5. Four lines that say something untrue (small, mended)

Mod branch `claude/isles-small-texts` (1bf0c4819), each new line seen in the game:

- The house agent still offers "Looking for work?" to a party hired, done and paid. He now has a line for each.
- "The matriarch steps up" at the unmasking, but she stays in her bedroom. She now calls down the passage.
- "The tribe gathers around the chief's seat", but nobody moves. Picture: `dirssa-gather.png`. The tribe now turns towards the seat.
- The heir, just handed to the Druid, speaks as if days had passed. His two lines now fit both times.

### 6. The signet ring's box comes back all through the patriarch's fight (small, mended)

- **What the player sees**: with the matriarch dead, "The patriarch's signet ring lies on the floor of the hall." comes up as soon as he unmasks, then "You can't carry any more!", and both again at the next steps. Four times in two rounds. The ring can't be taken until the fight is over.
- **Mended**: branch `claude/isles-small-texts` (1bf0c4819). The ring lies there once he is dead. Played: no box in the fight, and the ring one step after it.

### 7. The tribe says nothing about its killed shaman (small, mended after the playtest on `claude/isles-last-finds`, ee3037a8c)

Kill the shaman at her fire and walk to the chief: Dirssa greets the party as if nothing had happened, and no one in the village has a line for it. The house does better: the matriarch, the daughter and the patriarch each speak of a killed child or wife. It needs a few new lines. Dirssa's greeting was seen in the game; that the others have no line was read in the talk file.

### 8. Four very small things, all mended on the same branch

- The dead man "in a rich black robe sewn with yellow eyes" in the Fear Maze is drawn as bare bones. Picture: `bones-robe.png`.
- Each arrival at Merchants' Isle logs "Prot Fire on Relic Trader: +3 on saves against fire spells". It is a bystander's, not the party's.
- In a fight by the skimmer at the Curse Ruins, the old pilot still talks and sails. The fight comes along, and the ride stands still until the turns are ended (two rounds without a foe).
- The ember vent's look box is titled "Hole", though a fire burns in it.

## Played and good

The Curse Ruins to the black door; the whole Fear Maze with its false faces, the five doppelgangers and the three prisoners; the ruler in 5 rounds by talk; the Druid's helm; the Watcher's brother; Toma's cure; Hadra's pay; the pact; the talks after the ending; the Relic Trader's shop; three night fights; the raid (six raiders); the patriarch's 500; the champion's fight; the hush money, the hatchlings freed anyway and the captain's guards (five, 4 rounds); the old pilot killed at the ruins, and home by his chart; the Relic Trader, the Druid, the matriarch, the daughter and the heir killed, each by a party that just walked up; the family's words fit each death.

## The judge in the tomb: three lost fights

He is an optional boss with eight guards. All on Computer Control, no foe weakened. Giving the staff back works (ten blows each).

| Party | Result |
| --- | --- |
| Second party, wounded by the ten blows | lost in round 2 |
| Second party, rested | lost in round 5, three guards down |
| First party, near full health, +2 weapons | lost in round 6, three guards down |

An earlier test won three of three at level 9, so this is not called a fault. A player who gives orders by hand may do better.

## Not played

DOSBox, and a spell that kills a disguise. The Recompiled mend's whole test suite passed in the 0.3.3 release's checks.
