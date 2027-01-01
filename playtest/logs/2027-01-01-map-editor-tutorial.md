# The map editor tutorial (2027-01-01)

Daaki asked for a video tutorial of the map editor: how a map is made, quest scripting, people, fights, stats, items,
class and powers, and treasure. Filmed on `obsidian-edition` 3cc53c75e and Recompiled's `main`. No game was saved. The
film is in the project's files (`trailer/map-editor-tutorial/`), its tools in [trailer/map_editor](../trailer/map_editor/README.md).

## The map

The Dry Well, area 62h, a copy of Silt Sea south: a villager by a well asks for the chain raiders took, a trigger warns
of their camp, Hadrak (a defiler and psionicist, 42 hit points) and two men fight, and a chest holds a sword made on the
Items page. It was made twice more or less the same way: once fast, to try each step, and once filmed.

## Played on Recompiled

| Step | Seen |
| --- | --- |
| Talk to the villager | The lines, face and answers as written; agreeing sets Asked |
| Walk west | The trigger's message, once |
| The fight (`KEEP_HP=1 sh fightout.sh 30`) | Hadrak casts Magic Missile; his When killed message shows; won in two rounds, three times of three |
| Hadrak's body, the chest | Staff, dagger and the chain; Dustfang +2 (1D8+2/1D12+2) and two gems |
| Back to the villager | "Here is your chain." appears only with the chain in the pack; 500 XP shared, the chain taken, the quest's flag set |

Staged: the party was put on the map with `startat.py`, its hit points filled before the fight, the hour set to noon.

## Found

- **The character sheet's tabs could not be read**: white words on Tk's pale gray. They wear the editor's colors now.
- **Find picture offers pictures too big for an item slot.** Wake's Chains (1017) is a 63x43 piece of scenery, and in the
  loot window only its corner shows, as noise. Pick one of about 16x16. It is fixed in the same pull request: the list leaves out any over 24 pixels.
- **Escape on an item's card in the loot window closes the window too**, so T after it takes nothing.
- **Driving Tk for a film**: run the editor in the process that films it and step a generator with `after`; move the real
  pointer with xdotool. Two films on one display lose clicks, so a second display is for the fast tries.
- **No message boxes on film**: press Merchant or Healer a second time to take it off before leaving the page.
- **A saved layout's quest numbers clash with a second copy of the same map** in `areas/sl`: remove the old one first.

## Filmed again the same day, on the simpler editor (pull request 2050)

Nine chapters and Wake's scene show the Scripts window, which that pull request changed. They were filmed again: Find base in place of item
numbers, the sheet in plain words with its button for THAC0 and saves, **Add** for a script's step, the question that makes a new flag, a trigger
drawn with **On the map**, and **Ready-made**. The new map, the land, the door and the shots from the game are the first film's: the map is the same.

- The editor's question about a new flag is Tk's box, which no widget list of Python's holds: `clips.py yes()` finds it by its Tk name
  (`.__tk__messagebox` under the Scripts window) and clicks it with the real pointer. Press Apply with xdotool, never `invoke()`: the box
  would hold the film's own steps.
- A list that shows names gives back numbers (`areaeditnames.Pick`): ask Tk (`c.tk.call(c, 'get')`) for the words that show.

## Filmed a third time, for 3.0.8: the blank map and the pace

Every editor chapter was filmed again on the release's editor, and the game's shots were put together again, because the user asked how fast or
slow some sections were. New map now shows **Start blank** too.

- **Slower**: a caption stays 2 seconds and 0.056 more for each letter (it was 1.3 and 0.045), and the film waits longer after a press. In the
  game's shots the talk, the messages, the loot and the reward stay 1 to 2.5 seconds longer.
- **Faster**: what repeats runs 1.5 to 5 times as fast after it was shown once: drawing the scattered plants, deleting the other lizard men,
  the second raider, the spells after the first, the later loot, the sword's fields, finding the people in More to try.
- **`pace.py`** lists each caption's letters a second. 14 is the most that reads easily.
- **Look at every chapter on a sheet of stills.** Two held a closed menu's dark box or an empty Scripts page for over a second while a window
  was being made: `CUTS` in `compose.py` takes such stretches out.

## The New map chapter again: a blank map built and walked on

The user's word on the third film: the New map section is slow and hangs on still pictures, and the film doesn't show the blank map. It was right:
of 12:09, nothing moved for 5:46 in all, in stretches of 2 to 7 seconds.

- **New map now starts with a blank map**: Start blank, the empty ground, a box of silt painted with Ctrl, an island drawn with Cliffs, a camp
  copied from the Silt Sea's north, plants, two people, and the party walking there in the game. The copied shore the quest uses comes after it.
- **`compose.py` takes the waits out by itself** (`tighten`): it finds where a take stands still and cuts that down while the caption still has
  0.8 seconds and a fifteenth more for each letter. The title moves now, with the party walking behind it.

Found on the way, both in Draw, Cliffs on a blank map started from a Silt Sea map:

- The foot of each cliff shows slivers of silt on the plain ground, because those rock pictures have silt painted into them.
- With silt painted first, High ground says it is drawn, and nothing shows until the silt is picked as the low ground.

Both are mended for 3.0.8 in pull request 2062: the plain ground shows at the cliff's foot, and the editor asks for the low ground.
