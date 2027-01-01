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
