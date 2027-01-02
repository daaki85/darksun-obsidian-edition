# Make your own area

You can add a map to **Shattered Lands** or **Wake of the Ravager** using
pictures from your own copy of the game. For a first try, you copy a map
and put someone on it who has something to tell the party. In about ten
minutes you're in the game, asking them questions you wrote.

**Keep a separate save outside your new area** before you begin. Leave the
original game files where they are. The editor saves your work in a small
layout file, and the Loader makes a playable copy when you start the game.

## Your first map in ten minutes

You need the mod, with both games installed, and a save of the game your map is
for. Make that save outside a fight and away from your new map. The steps are
for Shattered Lands.

*In Wake of the Ravager*, [back up your saves](SAVES.md#back-up-first) first. The Loader
[converts them](RAVAGER.md#your-sequel-saves-are-converted) even for a test. The
steps are the same, but choose that game's folder in step 1. In step 2 the first map is **Forest**, and the last free number is 91.
In step 3 place **Aravinda**, who is on the first page of **Objects**, on the
path just below the stone doorway, at square 33, 22. The bottom bar shows the
square under the pointer. In step 6 start at 35, 22 and load a Wake save.

1. On Windows, double-click **Area Editor.bat** beside the Loader. The first
   time, it needs the internet for a minute or two to install Pillow, the picture
   library it draws with. On Linux, install Tk and Pillow yourself
   (`sudo apt install python3-tk python3-pil.imagetk` on Debian and Ubuntu). Then run
   `python3 -m dsloader.editor` in the mod's folder. Choose the
   original game folder, and close the **Map numbers** list.
2. Choose **File → New map**. Leave **Silt Sea north** selected and press
   **Choose**, then **Create**. Your copy gets the last free number: 98, or a
   lower one if you have maps of your own already.
3. Click **Objects** above the pictures. Click the **Wind Druid**, then click
   open sand between the tents, as at **1** in the picture.

   ![The map editor: the Wind Druid on bare sand beside a tent, marked 1, and clear sand a few squares away, marked 2](docs/area-editor/first-map-place.png)
4. Press **Scripts**. Its first page is **Placement**. Look for **Wind Druid**
   above **Talk**, because the talk goes to whoever is chosen. If it says **Scenery**
   and there is no **Talk**, you clicked something that stood there. Press **Cancel**,
   choose the druid again and click bare sand. Then press **Talk** and replace the
   sample with this:

   ```
   Line Good, a new face. What do you want?
   Answer 2 Who are you?
   Answer 3 Is it safe here?
   Answer end Goodbye.

   Line I am the druid of this place.
   Answer 3 Is it safe here?
   Answer end Goodbye.

   Line By day it is. Stay by the fire at night.
   Answer 2 Who are you?
   Answer end Goodbye.
   ```

   The lines are numbered from the top. **Answer 2** goes on to the second
   one, and **Answer end** closes the talk. Press **Apply**.
5. Press **Save** and keep the name and the folder it offers.
6. Press **Test from here** and click clear sand a few squares from the druid, as at
   **2** in the picture, so that the party doesn't hide them. Press
   **Start the game**. Load [that save](#try-it-from-any-square) and take one
   step. The party arrives on your map. Right-click open ground twice, and
   the pointer becomes an eye. Point it at the druid. When the druid turns grey,
   click, then press the lips at the lower left of the box.

![The druid of the first map in the game, with both questions and Goodbye to choose from](docs/area-editor/first-map.png)

That's a map with somebody on it. Next, draw [a door](#connect-the-two-maps) so
that the party can walk there in a real game. **Check area** will ask you for one.
Then give the druid [a quest](#bring-the-area-to-life). The rest of this page
has every tool, and you can read it as you need it.

## Choose a free number

1. Open the editor as in [step 1 above](#your-first-map-in-ten-minutes). If **Area
   Editor.bat** can't install Pillow, it shows a command to run yourself.
2. Choose the original game folder, the one with the files that start with
   `RGN`. The editor opens **Map numbers**. You can bring this list back from
   the **File** menu. **Change game**, in the same menu, opens the other game.
3. Look for **Free**. A row marked **Used by** names the layout that has
   that number. **Staged in** marks a work in progress. It reserves the
   number in the editor and stays out of normal play. Click **Open** on that row to carry on editing it. **Not free
   in these files** means the editor found a map or a move there in the
   game's scripts, or could not check the files. Pick another number.
4. Close the list. Choose **File → New map**, click a map in the list to see
   its picture, and press **Choose** for a copy of its land. **Start blank**
   keeps the map's colours and plain ground, and the whole map is open and
   empty. Click a free number and press **Create**.
   A line such as **51 to 98** gives its last number, and you can type any other
   on it. Grey numbers are taken. **Open a game map** instead keeps the original
   number, so your changes appear in the existing area when you play.

![New map: the list of Shattered Lands' maps by name, and a picture of Gedron](docs/area-editor/new-map.png)

The Grey Isles come with the Loader and have twelve layouts. In Shattered
Lands eleven of them use areas 1, 12, 16, 19, 21, 22, 24, 25, 36, 37 and 49, and
the last changes the game's own area 20. The City of Draj has nine more. Four
of them use areas 46, 47, 48 and 50, and five change the game's own areas 11, 38, 40,
41 and 42. That leaves you **17, 23, 32 and 51 to 98**.

![Map numbers in Shattered Lands: eleven used by the Grey Isles' maps and four by the City of Draj's, each with Open, and 17, 23, 32 and 51 to 98 free](docs/area-editor/modal-sl-free.png)

Wake of the Ravager has 23 free numbers: **53, 64, 70 to 73 and 75 to 91**. In
this picture a map called Tyr Gardens uses 53, so 22 are left.

![Wake of the Ravager with 64, 70 to 73 and 75 to 91 still free](docs/area-editor/modal-wotr-free.png)

Number your maps from the top down: 98, 97 and so on in Shattered Lands, 91 and
down in Wake of the Ravager. A later version of the mod may bring maps of its own
from 46 up (70 in Wake), and where two maps want one number, the mod's is played
and yours is left out. Don't renumber a map you have already played: a save keeps
what happened on a map under its number.

## Find your way round

Every tool is in the menus at the top, and the ones you use most have a button
beside them. Rest the pointer on a button to see what it does. While a menu is
open, the bottom bar describes the line under the pointer. A grey line can't be
used yet: **Mirror**, for one, needs a person or a thing chosen on the map.

- **File** makes, opens and saves maps.
- **Edit** has Undo and Redo, and changes the thing you have chosen.
- **View** has the grid, the blocked squares and the zoom.
- **Draw** has the ground, people and scenery, cliffs, walls and shadows.
- **Story** has the doorway, talks, triggers, quest flags and items.
- **Test** looks for mistakes and starts the game on your map.
- **Help** opens this page. **Keys** lists every key, such as Ctrl+S to save.

When a tool waits for you to click or draw on the map, a yellow line above the
map says what to do next. Press Escape to put the tool down. Choosing another
tool, a tile or **What's here** puts it down too.

## Paint and place things

- Choose **1x**, **2x** or **3x**, or hold Ctrl and turn the mouse wheel over
  the place you want to see. To move around, point at the map and use the
  arrow keys, hold Space and drag, drag with the middle button, or use the
  scrollbars.
- In **Ground**, click a tile and drag on the map. Hold Ctrl and drag to
  fill a rectangle. Right-click the map to pick up the tile under the
  pointer. **Art from** lets you borrow a tile.
  An amber **3/12** means tile 12 from area 3. The colours may
  change because the new area has its own palette.
- Switch on **Grid** to see square numbers, eight squares apart. The bottom bar gives the exact
  square under the pointer. Count from the top left, starting at zero.

![A copy of Shattered Lands area 2 on area 17, borrowing ground tiles from area 3, with its door and arrival square](docs/area-editor/sl-ground-1x.png)

- In **Blocking**, paint **0** for open ground, **64** for a solid object
  or **192** to block a square. The key shows the colours. Right-click an
  existing square to copy its setting. Ctrl-drag fills a rectangle here too.
  Leave a clear path to the door. The **Blocking** button above the map shows
  the colours while you work on something else.
- In **Objects**, enter part of a name or a number and press **Find**. Click
  a picture and then click clear ground to place it. Drag a creature or
  object to move it. Select it for **Mirror**, **Edit** or **Delete**.
  **Edit** takes an exact place in pixels and a height. Hold Shift to click
  something that lies under a door marker.
- Use **Undo** or Ctrl+Z if you make a mistake, and **Redo**, Ctrl+Y or
  Ctrl+Shift+Z to put it back. Each stroke, click or window is one step, and
  the editor remembers the last 500. The bottom bar counts them. A new
  change clears what you could redo.
- **Edit → Map name** names your map, in up to 30 characters. In Wake of the
  Ravager it takes 1 to 15, and there is a **Map name** button on the left too. The Journal uses the name for
  talks and quests there.
- In Wake of the Ravager, **Palette** changes one of the map's colours.

![Selecting a Preserver at double size in a copy of Tyr on area 53, Wake of the Ravager](docs/area-editor/wotr-objects-2x.png)

### See how one of the game's own maps works

1. Choose **File → Open a game map** and pick one, or press **View** to look at the map
   at the other end of your door.
2. Switch on **What's here** above the map. Blue boxes are the ways out, with
   the area they lead to. Dashed orange boxes are the other triggers. The
   letters mark foes, people who talk, things a script lets you use and
   things that hold something. A plus is something the area's script brings
   in when the party arrives.
3. Click a mark, a person, a chest or a box. A panel shows who or what it is,
   what it carries, and what its scripts do, step by step.
4. **On arrival** shows what the area does when the party comes in.

While **What's here** is on, clicks only look. Switch it off to paint again.
A pink line in the panel is a step nobody has worked out yet. To see a script
as the game keeps it, use **Read scripts** ([below](#add-to-the-games-own-talks-and-scenes)).

![Laussa on Shattered Lands area 10 with What's here on: her stats, and where she walks when she has nothing to do](docs/area-editor/whats-here.png)

### Draw cliffs and coasts

The games build every cliff from one set of rocks: a light rim along the north,
a tall face along the south and a notched coast between. **Cliffs** lays
that set for you, over your map's own ground.

1. Choose **Draw → Cliffs** and choose a shape:
   - **High ground**: draw round an island or a plateau.
   - **Crag**: draw round a rock that stands on the ground. Nobody
     reaches its top.
   - **Rock face**: draw a line. The high ground is north of it.
   - **Rim**: draw a line. The high ground is south of it.
2. Check the two grounds. **Pick on the map** changes one: click a square of
   the ground you want.
3. Choose the rock's colours and press **Draw**. A map made from Shattered
   Lands' area 5, where these cliffs come from, keeps the colours it has.
4. Drag on the map. For the first two shapes, the outline closes itself when
   you let go. Draw as many as you like and press Escape when you have enough.

The rock blocks the way and the high ground is open to walk on. Draw over the
edge of an island to make it larger: its whole coast is cut afresh, and the
crags on it stay. Draw past the edge of the map and the ground runs off it.
**Undo** takes back one drawing at a time.

High ground shows only where you draw over the low ground you chose. If
nothing changes, pick the low ground again at that spot. A crag, a rock face
or a rim can stand on high ground too. Nobody can cross the rock, and a rim
closes the row of squares just south of your line, so leave a gap where
people should get through.

A map has one high ground, one low ground and one rock for all its cliffs. A
cliff takes about 80 of the 255 tile pictures a map can hold, and the next one
few or none. In Wake of the Ravager the rocks come from Shattered Lands. If a
message asks for that game, press **SL art** in Ground or Objects and choose
its folder.

![Cliffs: the shapes, the two grounds and the rock's colours](docs/area-editor/cliffs.png)

![An island and a coast being drawn round it](docs/area-editor/cliffs-drawing.png)

### Draw rooms, houses and streets

**Walls** lays three more of the games' sets over your ground: the stone
rooms of its dungeons, the broken brick of its ruins, and the houses of a
desert town, the ones the City of Draj is built from.

1. Choose **Draw → Walls** and choose a shape. For a dungeon:
   - **Room**: drag a box for the floor. The walls go up round it.
   - **Passage**: draw a line, straight or with one corner. Its floor is
     three squares wide, and it opens the walls of the rooms it meets.
   - **Solid rock**: drag a box to close it again.

   For brick:
   - **Wall**: draw a line, straight or with one corner.
   - **Four walls**: drag a box.
   - **Breach**: drag a box over part of a brick wall to break it down.

   For a town:
   - **House**: drag a box for the whole house. It has no roof, as in the
     game, so the party sees inside.
   - **Inside wall**: draw a straight line. It runs on to the walls it
     nearly meets.
   - **Doorway**: drag a box over part of a wall to open it.
   - **Floor**: drag a box for a floor or a paved court.
   - **Street**: draw the way it takes. It is three squares of trodden
     earth wide.
2. Choose the colours of the stone and the floor. For brick and for a town,
   choose the ground the walls stand on. New brick walls are **Whole**,
   **Worn** or **Ruined**, and a house's floor is **Paving** or **The map's
   ground**.
3. Press **Draw** and drag on the map. Press Escape when you have enough.

Walls block the way, and their shade falls as it does in the games. Leave
three squares between two rooms, or draw one into the other. A map has
one set of colours for each of the three. In Wake of the
Ravager they all come from Shattered Lands.

![Walls: the shapes for a dungeon, for brick and for a town, with their colours](docs/area-editor/walls.png)

![Two houses with inside walls and doorways, a street and a paved court](docs/area-editor/town-drawn.png)

![Four brick walls with a breach and a wall across, beside three passages and rooms](docs/area-editor/walls-drawn.png)

### Scatter plants and stones

1. Choose **Draw → Scatter** and choose an area. The window shows the small pieces
   that stand loose on its map. **Grey Isles** shows ours.
2. Click the pieces you want, then **Few**, **Some** or **Many**.
3. Press **Draw** and draw round some open ground.

The pieces land in clumps, more of them by walls than out in the open, as
in the games. They stay off walls, doorways and arrival squares. Each is an
object of its own afterwards, to move or delete. A tall cactus comes with its
shadow, a second object, so move the two together. **Undo** takes back a whole
drawing, and drawing again gives another arrangement.

![Scatter: the loose pieces of area 2, two of them chosen](docs/area-editor/scatter.png)

### Add shade to the floor

Choose **Draw → Shadows**. In Shattered Lands, **Auto walls** casts shade from the
squares you blocked with 192, one square long, or two under the tall walls of
areas 28, 29, 42 and 43. Wake of the Ravager shades its own walls in
play. In both games you can add more:

- **Scenery**: click a fixed object to cast its shadow, and again to remove it.
- **Shade**: drag across the floor. **West half** and **North half** taper
  an end.
- **Erase** leaves a gap in the shade. **Restore** takes your brush marks away.

**Preview** shows the map with and without the shade. Shade uses up tile
pictures, so a full map may have no room for it. There is more in
[Floor shadows](art/grey-isles/tiles/README.md#floor-shadows).

### Compare your map with one of the games'

Choose **View → Compare** and choose an area. The two maps stand
side by side, whole or at **Full size**, where dragging one moves both. Below
them are the figures to compare: how much ground is open, how much scenery
there is and how it stands, and how many people. Pick a place of the same
kind as yours, such as a village for a village.

![Compare: a ruin of the Grey Isles beside the ruins on Shattered Lands area 31](docs/area-editor/compare.png)

### Copy a piece of the games' own maps

A house, a ruin or a stretch of cliff from any map can stand on yours.

1. Choose **Draw → Copy a piece** and choose the area. The button with the game's name
   switches to the other game's maps.
2. Drag a box round the piece. **Leave out the ground round it** keeps the house
   and its floor and drops the open ground outside. The dark squares stay
   behind. Click a single square to leave it out or put it back.
3. Press **Take it**. The piece hangs on the pointer. Click your map to set it
   down, and again for another. Press Escape when you have enough.

The piece takes your map's colours. Walls block, doors open and torches stand
where they stood. People, chests and loose items stay behind. Any scenery of
yours that it covers goes, and **Undo** brings it all back. After that every
square and thing in it is yours to paint, move or delete.

The bottom bar counts the new tile pictures. A map can hold 255. Shattered
Lands' stone houses can't go into Wake of the Ravager, which has no place for
their wall pictures. Doors open only in their own game, so a piece from the
other one comes with open doorways.

![Copy a piece: a stone house picked out of Shattered Lands area 3, the ground outside left out](docs/area-editor/copy-a-piece.png)

### Use SSI's unused pictures

Open **Objects → Unused SSI art**. Click a picture and then click the
map. The blue labels show pictures from the other game. Use **Add SL** or
**Add WotR** if the editor hasn't found its folder.

- Shattered Lands supplies **Cold Campfire**, **Lit Campfire** and
  **Magic Circle**. Only the lit fire lights up the ground at night.
  You can walk over all three. Use **Blocking** to keep feet out of the fire.
- Wake of the Ravager supplies the **Giant**. Place him, select him and
  press **Edit** to change his name and fighting skills. Use **Scripts**
  to give him a conversation or make him attack.
- **Dragon** is the Obsidian redraw. It comes with the editor for both
  games. Select it, click a clear spot on the map and use **Edit** to
  set its name and fighting skills.
- To add **Dragon (DSO)**, the original figure, click **Import Dragon** and
  choose `OBJEX.GFF` or the zip from your later *Crimson Sands* client.
  The 1.0 disc lacks the separate combat pictures. Import once for both
  games. Maps made with the original still use it. Anyone opening those
  maps in another copy of the mod needs to import it too.

### Paint the Grey Isles

Choose **Ground → Isles tiles** and a [set](art/grey-isles/tiles/README.md).
The shore and tunnel sets have a [brush](art/grey-isles/tiles/README.md#painting-with-a-brush)
that rounds the edges for you. Right-click a painted square to return to its set. Use **Blocking** for
walls and impassable ground.

Under **Objects → Isles art**, scenery marked **(blocks)** adds a solid
row along its base. Moving or removing the object moves or removes this
row. Where you have painted **Blocking** yourself, your paint counts. **Cleared** adds no
barrier. Use **Lit Brazier**, **Lit Fire Pit** or **Lit Orb** for light at
night. Each also comes unlit.

For a market that closes at night, pick **Spice Stall Timed**, **Silk
Stall Timed** or **Relic Stall Timed**. The shutters close at 18:00 and
open at 06:00 when you play through the Loader. This changes the picture
only. A merchant still needs a script to stop trading.

### Place a Grey Isles creature

1. Choose **Objects**, then **Isles art**. Choose a figure from the list
   for your game. Both games have the same 59
   figures, and you only need the game you are editing.
2. Find **Dirssa** and click on open ground. Leave a clear square to the
   south for his change of shape.
3. Select him and choose **Edit**. Give him a name and set his level, hit
   points, armour class, THAC0 and experience value. The limits are beside
   each box. Two half attacks give one attack per round. For 2d6+3 damage,
   enter 2 dice, 6 sides and a bonus of 3.
4. Leave **Side** at its starting value for a friendly conversation. Choose
   **Apply**. Use **Scripts** to give him something to say. His face appears
   when the party speaks to him.

Under **Talk**, choose **Faces** to override the usual face. It shows
every face with the name of who speaks with it, the faces drawn for the
Grey Isles first. Type part of a name to find one, and click the face you
want. **Never used** marks the ones the game holds but never shows. A
number in the box belongs to the game you are editing, even for a
borrowed speaker.

To spring a trap, try this conversation in the script writer. Replace
`reveal self` with `reveal-ruler self` for the crowned ruler. Both use
the selected disguise's change sequence.

```text
Line Do you still trust me?
Answer end Show your true face!
reveal self
Answer end Farewell.
```

Choose the first reply and switch back to the walk pointer to let time
pass. Dirssa changes into a doppelganger and attacks. The same trick works
with the warrior, female, chief, patriarch, matriarch, daughter, guard
and agent. To change several together, give each a group name such as
**Masks** and use `reveal Masks` in an answer or a map trigger. Put them
near the party and leave room for them to move. Use a flag to make a
walk-in trap fire only once.

### Borrow pictures from the other game

Choose **SL art** or **WotR art** in Ground or
Objects. Choose the other game's folder if asked. The Loader remembers
it. Blue labels mark pictures from the other game. You can use its tiles,
creatures, items and scenery. For a Ravager wall in Shattered Lands, place
the scenery and paint the squares it blocks.

People and creatures look as the mod draws them, with Wake's figures
redrawn. Celgor, Tyr's small feyrs and the thri-kreen's body are in the
lists too.

Things work as they do at home. Torches, candles and braziers light the
ground at night, and Use puts them out. Wells and fountains give a drink. Fire rings
[ask whether to rest or wait](PLAYING-WITH-THE-MOD.md#travel-and-waiting), shutters and wardrobes open, and chests open empty. Doors
work only in their own game. Lifts, levers and other machines need a
switch or a search of your own under **Placement**.

The new map uses its own colours and rules. A visitor leaves their old
quests behind. A borrowed item behaves like its local counterpart, or
like a plain gem if the game has no match.

## Connect the two maps

A map can have several doors. Each leads to one of the game's own maps, to a map
of the Grey Isles or Draj, or to another map of yours once you have saved it. A door is a patch of ground the party walks onto. The arrival square is where
the party stands on the other side. Give the party room to arrive clear of
walls, objects and the door back. One door has both on each map, and you draw
all four. The line above the map tells you which comes next.

1. Press **Doorway**, click the map the door leads to and press **Choose**.
2. Drag a box where the party leaves your map.
3. Click the square where the party arrives when it comes back.
4. The editor shows the other map. Drag a box where the party leaves it.
5. Click the square where the party arrives there. Your map comes back, with
   the door in place.

Escape takes back the last step. The arrow keys and the zoom work meanwhile.
The editor turns down a box or a square where nobody can walk.

![Drawing a door on a copy of Shattered Lands area 2: the box is drawn, and the line above the map asks for the arrival square](docs/area-editor/door.png)

**Locate** finds the cyan door and yellow arrival square, and with several doors
**Next door** goes from one to the next.
Drag either to move it. **View 2** shows the other end on area 2. Adjust
the markers there and use **Back** to return. One layout keeps both ends, so
draw a door between two of your maps on one of them alone.

Press **Doorway** again to see the list of your map's doors. There you can draw
another, or choose one to draw afresh, remove or set by numbers. If a door leads
to a map that is missing or can't be built, the Loader leaves out your map
too.

![A map with three doors: their boxes and arrival squares on the ground, and the list with the map each leads to](docs/area-editor/doors.png)

For a copy of Shattered Lands area 2 with a door to the original,
type `59 57 5 1` in both door boxes: column 59, row 57, five squares wide and
one high. Type `61 60` for both arrivals.

## Bring the area to life

A new area starts without the original story. **Scripts** is where you give it one.
The pages you use most are at its top. **More** shows the rest: **Visits**, **Nightfall**, **Hours**,
**Rest**, **Original scenes** and **Read scripts**.

### Ready-made people

Select a person or a chest, open **Scripts** and press **Ready-made** on **Placement**. Choose what you want,
fill in the boxes and press **Make it**.

| Ready-made | What you get |
|---|---|
| **Wants an item brought back** | a talk, a reward and a quest in the Journal |
| **Wants a group beaten** | the same, for a fight. Place the foes and give them a group name first |
| **Lies in ambush** | a group nobody sees until the party walks into the box you draw |
| **Shopkeeper** | a greeting before the shop. Choose the goods afterwards |
| **Answers two questions** | a talk with two questions and a goodbye |
| **Locked chest** | a lock for a thief or for a new key. Hide the key somewhere the party can find it |

The boxes start with words to replace. What it makes is the same as if you had written it yourself, so you can change any of it on
its page.

![Ready-made: a person who wants an item brought back, with the reward and the words in boxes](docs/area-editor/ready-made.png)

### Write a quest yourself

To try a short quest, put a creature beside the entrance. Leave the arrival square clear.

1. Select the creature in **Objects** and press **Scripts**.
2. On **Placement**, choose **Talk**. Replace the sample with the following
   lines. Keep each instruction on its own line. When you leave the page, the editor asks whether to make
   **The watch**, a flag your map doesn't have yet. Press **Yes**.

```
Line Raiders approach. Will you guard the north passage?
Answer 2 I will take the watch.
set The watch
Answer end No. Farewell.
Line Good. Take a weapon from the chest and walk north.
```

The first answer sets the flag and leads to the second **Line**. The other
answer ends the conversation. A flag remembers that something has happened, and your saves keep it.

**Add**, above the box, writes an instruction for you. Put the cursor on the line it belongs to, press **Add**, choose what should happen,
such as **Give an item**, and fill in the boxes. **Square on the map** lets you click the square of a line such as `walk` or `move`.
Over the box you see the names of the numbers in the line the cursor is on.

![Add: the list of what a script can do, and the boxes for the item to give](docs/area-editor/add-step.png)

This window has an **Undo** and a **Redo** of its own, on the same keys. While
you type in a box, the keys take back your typing first. Once you press
**Apply**, the map's **Undo** takes back the whole visit.

![Writing the druid's conversation in Shattered Lands, under Placement and Talk](docs/area-editor/talk.png)

3. Press **Apply**. Choose **Story → New trigger** and drag a box over a
   walkable stretch of the path. Its page opens. **Cancel** there leaves the
   trigger off the map. Replace the greeting with these three instructions.

```
if The watch
message You kept your word. The passage is safe.
clear The watch
```

4. Press **Apply**. Drag the orange rectangle if you want it elsewhere. The
   message appears only if you took the watch. Clearing the flag
   keeps the message from repeating on your next step through.
   A trigger works in a fight too, when somebody walks into it. One that
   asks a question or rests waits until the fight is over.

![A new trigger in Wake of the Ravager: its place on the street (column, row, width and height) and its three lines](docs/area-editor/trigger.png)

5. Place a chest, select it and open **Scripts** again. Press **Choose loot**,
   find the weapon by name and press **Add item**, then **Apply**.
6. For a fight, select a creature, choose **Attack on sight** and enter a
   group name. Repeat for a second creature with the same group name. Leave
   more than five squares between the guards and the entrance so you have
   time to speak to the quest giver. Choose **Peaceful** for bystanders.
   A creature's page also has **When attacked** and **When killed**, so a
   bystander can call the neighbours to arms. **Catching a thief** is for a
   failed pick of its pockets: the fight starts by itself, so it only needs
   the words, and a `fight` for the neighbours. Left empty, **When attacked**
   runs. **First sight** lets a guard
   call out as the party comes near. Its **Squares away** is 5 unless you
   change it, up to 20. A creature that attacks on sight doesn't have it.

In play, use the eye on the speaker and press the first button to talk.
Use the eye on the chest and press its third button to open it.

### Add to the game's own talks and scenes

Your story can reach into the original game: a new question for someone who
was always there, or friends of yours in one of its battles. In Wake of the
Ravager a question can be 48 characters long at most.

1. Open **Scripts** and press **Read scripts**. Pick a person or a script on
   the left. Each step is one row on the right.
2. For a question, click an answer the player is offered and press **Add a
   question here**. Yours is listed just above it. Write the question and the
   reply, then what it needs and does in the box, such as `if The watch` or
   `set Told`. Tick **Ends the talk** if nothing more is said.
3. For a scene, click the step yours should come before and press **Add before
   this step**. `spawn Raiders at 87 20, 88 21` brings in a group from your
   area on the map the party is on, one square for each creature, to fight on
   the party's side. The group must be figures from **Isles art**. Add `as foe`
   for enemies. `send Raiders to 10 85 22`
   moves them to column 85, row 22 of area 10. Tick **The original scene stops
   here** to replace the rest.
4. **Original scenes** lists what you added. **Remove** gives the game its own
   words back.

### Choose who is there, and when

These pages of **Scripts** decide who is on a map:

| Page | What it is for |
|---|---|
| **Visits** | a group of yours that may be there as the party arrives |
| **Nightfall** | a party still on the map when night falls or day breaks |
| **Hours** | when the game's own people are there, and where |
| **This map** | the sky, the clock flags and the other maps this one needs |

**Visits.** Give the people a group name on **Placement** first. Then press
**New** and set the chance. The editor makes the flag that each visit needs. A group can come in three ways:

- **On every visit.** **Only when** takes tests, such as `if hour 18 6` or
  `unless Told`.
- **Once in the game.** The group must be **Isles art** figures set to **Attack
  on sight**. It needs a second flag in **Once: flag set when seen**, which you make in **Quest flags**, and takes
  no tests.
- **As a pack that wanders**, in Shattered Lands. It must be set to **Attack on
  sight** and come on every visit. Beside **A pack: its places**, press **On the map** and click six to
  eight squares of open ground. The game picks one at each
  visit, and the whole group stands there close together. It sees the party from
  far off and runs at it, like the game's random encounters. Keep
  most of the places more than 18 squares from where the party arrives.

**Nightfall.** The people of **Visits** come and go only as the party arrives. To
change them over while the party is there, press **On the map** and draw lanes across the paths. At the party's next step on one, out of a fight, the night's people
come and the day's leave.

- It works for groups that come on every visit and have a test, such as
  `if hour 18 6`.
- The editor makes a flag for it. Use that flag for nothing else.
- Keep the lanes off your triggers, and 12 squares across or 9 down from those
  people, so nobody appears in front of the party. **Check area** warns about
  both.
- The lanes show on the map in blue, and you can drag them.

**Hours.** This sends some of the game's own people off the map outside their
hours, or to another square of it. Choose the map and the person by name. Everyone of the same kind goes together, and the change shows
the next time the party comes to the map. For a group, pick a counter too. Those
the party has killed then stay dead when the others return.

**This map.** On a map you added, say whether the sky is open or roofed, and which
flags follow the night: **Set at night** and **Set on moonless nights**. The
page also says where other maps send the party and which map files yours needs.
**Use its flag** lets your scripts read and change a flag another map keeps.

![The Nightfall page: the group that comes and goes, its flag, the hours of the night and two lanes](docs/area-editor/nightfall.png)

### Give someone a torch or a lantern

Choose **Story → Person or thing** with a person selected and pick **Torch** or
**Lantern** beside **Carries a light**. The light goes where they go. It
shines from 18:00 to 06:00, and by day too where there is a roof. Set the
map's sky to **open** on **This map**, or it counts as roofed.

A friend keeps the light. A foe who dies in a fight leaves a real torch or
lantern to pick up. [**Day and night**](PLAYING-WITH-THE-MOD.md#day-and-night)
has to be on in the Loader. **Check area** warns you about a creature with
no hands for a light.

![Two pages of Area scripts: on Placement, the druid carries a torch, shown at night and under a roof; on This map, the sky is open, the flag Night is set at night, and the song is the copied map's](docs/area-editor/lights.png)

### Choose the music

Choose **Story → This map**. The list names the game's own maps that play
each song.

- **Shattered Lands** has one **Song** for a map. Most songs grow wilder in
  the map's fights. Your map starts with the song the
  game keeps for its number. The copied map's song is next in the list.
- **Wake of the Ravager** plays tracks from its CD. **On the map** plays
  once each time the party arrives, as on the game's own maps. **In fights**
  plays over and over while a fight lasts. **Hear it** opens the track in
  your computer's own player. Some tracks are on none of the game's maps.

Leave **The game's choice** to keep what the game does by itself. The three
mines (areas 56 to 58) share one entry in the game's list, so change the
music on area 56. The other two follow it.

### Put a quest in the Journal

The Loader's **Journal** tab lists quests as the party finds and finishes
them. Choose **Story → Quests** to add your own.

1. Set flags in your scripts as things happen, such as `set Asked`, `set Ring found`
   and `set Ring back`. The editor offers to make each new one.
2. On **Quests**, choose **New** and give the quest a **Name**. **Place** is
   shown beside it. Leave it empty for the map's own name.
3. **While open, the Journal says** tells what the party was asked, and no
   more than they know. **Once finished, it says** tells how it ended.
4. **Open once any of these is set** takes `Asked`. **Finished once any of
   these is set** takes `Ring back`. Put commas between several.
5. **Steps to count** is for progress. With `Ring found, Hides 3` the
   Journal says "Done so far: 1 of 2" once one of them holds. `Hides 3`
   means the counter Hides is at 3 or more. With one step the Journal shows no count. If you also have a flag called
   `Hides 3`, that name means the flag, and `Hides >= 3` means the counter.

A quest with nothing to open it stays hidden until it is finished. The
Journal also heads what was said on your map with the map's name.

## Make an item

1. Open **Scripts**, then **Items**, and press **New**.
2. Give the item a short lowercase **script key**, such as `grey`, and a name. Your
   scripts call it `@grey`. Don't change the key later: the layout and your
   saves know the item by it.
3. Fill in **base item**, the game's item that yours is a copy of. Start from
   one of the same kind. **Find base** searches the game's items by name or
   number.
4. Choose the **picture**, which the packs and the shops show, and the **worn
   look**, which a figure wears as it walks and fights. **Find picture** also
   searches the other game's items, if you have it, and the mod's. A picture such as **sl/1033**
   is the other game's: only the icon is borrowed, and the rules stay local.
   **Find picture** leaves out pictures over 24 pixels wide or tall, which come out garbled in an
   item's place. Keep to that size when you type a number.
5. Write over the rules you want to change, from the table below. A rule left
   blank stays as it is in the stock item, and the label of each box shows its limits.
6. Press **Keep item**, then **Apply**, and save the map. The editor asks before
   it clears boxes you haven't kept.

| Box | What it is |
|---|---|
| value | what it is worth, in ceramic pieces |
| bonus | the item's plus |
| dice, sides, damage | a weapon's damage: how many dice, how many sides they have, and what is added to the roll |
| ac | the points of armour class it gives, without its bonus |
| slot | where it is worn |
| used by | the classes that can use it. Tick each one |
| material | what it is made of |
| weight | what it weighs |
| power | the spell a worn item puts on its wearer, or the score it raises |
| charges | how many uses it has, or how much a power raises a score (below) |
| shine | the color a magic item shines in: fire, green, violet, blue, gold, red or silver, or no shine |
| shine moves | how the shine moves on Dark Sun Recompiled (below) |

Where you choose by name, the first row shows what the stock item has. In Shattered Lands a power can raise a score
instead of casting a spell. Charges of 1 to 15 are then added to
the score, and 16 to 31 make it at least that.

An item with a bonus above 0 or a power is magic, and its picture shines in the game like any other magic item's. Left
alone, the shine has the picture's color. **No shine** is for an item whose magic should stay a secret until somebody looks at it.
On Dark Sun Recompiled, **Running glint** sends a light along the item, and **Color's movement** lets fire flicker, blue ripple, violet swell and
fade, and green spark, as on the mod's named items. Gold sparks, red swells and silver ripples. Left alone, a weapon or armor has
the glint, and a ring, gem or potion twinkles. DOSBox has the games' simple shimmer in four colors: it shows gold and red as fire, and silver as blue.

The Druid's Grey's Scale on the Grey Isles has stock item 1033, material metal, ac 3,
bonus 2, the power Resist Fire and **grey-scale** for both picture and worn look. In Wake of
the Ravager start a chest piece like it from 813.

Three boxes need a choice:

- **Quest** keeps the item from being sold with S or Sell, and from being
  stacked. Keep quest items out of shop stock.
- **Edit stock** changes the game's own item, wherever the party finds one. Leave
  it off to make a separate item.
- **Mod's kind**, in Shattered Lands, makes the item one of the mod's kinds: a
  javelin, a short sword, a Bone Helm, a Cloak of Protection, a magic robe or a
  sword like Moonlight, which grows stronger at night. The kind brings its own
  rules, so leave the worn look, **edit stock**, **quest** and the rules from
  weight to ac alone. The
  [development page](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-AREAS.md#the-loaders-own-item-types)
  lists the kinds.

A save finds your items by numbers that the Loader gives them, kept in a file beside
your saves (`sl-area-numbers.json` or `wotr-area-numbers.json`). Keep the layout
installed while you use a save that has its items. Versions before 3.0.0 had no
such file, so take `dos/sl-area-items.json` or `dos/wotr-area-items.json` along
when you [update](SAVES.md#updating) from one.

### Use an item the mod or another map has

The item lists show every item with its picture and where it is from:

| Beside the name | What it is |
|---|---|
| a number | one of the game's own items |
| **sl/** or **wotr/** and a number | one of the other game's, if you have it |
| **mod** | an item the mod makes, such as Headsman or the Hooded Lantern |
| a map's name | an item another map defines, such as the Halfling Cure on the Cliff |
| **@** and a key | an item of this map's own |

Type part of a name to narrow the list, or type **mod** to see the mod's.

- An item of another map is copied into yours when you add it, under **Items**,
  where you can change it.
- In a talk the mod's items go by name: `give mod/Headsman +2, metal`. They need
  **New items** on the Loader's Options tab. While it is off, the party finds a
  plain item of the same kind instead.
- A few items share a picture, and the game tells them apart by it. `if has` then
  answers for either of them.

### Chests, shops and what a foe carries

Select the chest or the person, open **Scripts**, and choose:

- **Choose loot** for a chest. A crate, a jar, a cupboard, a shelf, a heap of junk
  or a skeleton can hold things too.
- **Merchant** for a shop. Add what it sells. Select a row and press **Set
  price** to change that item's value in ceramic, or 0 for its usual value. The
  game applies its normal trading rules to this amount.
- **Attack on sight** for a foe. What you add is left behind when it dies.
  A peaceful or talking creature can carry loot as well, once a fight or an
  ambush names its group or its own talk says `fight self`.

**Add item** adds the item you chose in the list, and **Remove item** takes one
out.

The shop opens as soon as the party speaks to the merchant. If the merchant has
something to say first, press **Talk before the shop** and write the talk, with
`shop` on the line below the words or the answer that opens it. **Put in an example** writes a short
one to start from. Leave the box empty and the shop opens at once again.
**Face** is the merchant's portrait.

### Something to find

For a cache, choose **Search once** on scenery. A search that succeeds runs the
instructions below it, and only once. Two searches at the same spot are
counted apart. For example, with an item keyed `cure`:

```
if skill open locks
message Under the false bottom you find a small vial.
give @cure
```

The boxes under the script are for a search that can fail:

- **While locked, say** is for a lock that a key or a thief opens. Put the key
  in the script above it, as `if has @key`.
- **XP for the thief** goes to the one who picks the lock, and to a thief who
  disarms the trap if you tick **Trapped**.
- **XP for using the key** goes to each of the party.
- **With nothing to find, say** shows when the tests above fail, and after the
  find.

In a script, `give @key` gives an item, `if has @key` tests for it and `take @key`
takes it away. To ask for more than one, write `if count @key >= 2`, or
`if quantity 1011 >= 2` for one of the game's own items. Without the @, `count` reads a
quest counter. **Check area** warns about items nobody uses and quest
items that no script tests for.

For a sound, press **Add** and choose **Play a sound**. The list tells you where the game plays each one, and **Play** lets you hear it.

### Locks, doors and switches

Two instructions can work a door from afar: `open 62 47` and `close 62 47`. **Square on the map** lets you click the door. Keep each such door on a square of its own.

- **A locked chest.** **Choose loot** also offers **Lock**. Leave it blank,
  choose **skill open locks** or write a test such as `has @key`.
  **Trapped** gives whoever opens it a chance to disarm the trap. Using such a
  chest opens it once, says what was inside and hands it over.
- **A door or a gate.** Select one of the game's own and choose **Door**. Write a
  test for who can open it, such as `if flag Gate`, or leave it empty. Using the door a
  second time closes it. Try 2191 in Shattered Lands or 2429 in Wake. Leave
  room for the door to swing and for the last of the party to clear it.
- **A double gate.** Put the odd number on the left, and give both halves the
  same test and instructions. In Shattered Lands use 2191 and 2192, 48 pixels apart.
  In Wake use 2485 and 2486, 29 pixels apart. Keep both at the same height. `open` and
  `close` work from either half's square.
- **A lever.** Select the scenery and choose **Switch**. It works each time it is used. Write `set Gate` to set a
  flag, `open 62 47` to open a door, or `remove 62 47` to take one piece of scenery
  that has a script off the map.
- **A glyph door, bars or a seal.** Place the closed picture of a **Glyph
  Door**, **Hold Bars** or **Crawl Seal** from **Isles art**. Leave one square
  on either side for the posts, and don't mirror it. Then choose **Door**.
  Aim switches at the square you placed it on. The way through the glyph door is one
  square north of that point, and through the other two it is at that point.

### Water, healers and camps

- **Water**, on scenery, lets the party drink from it. The games' own wells and
  fountains do that already. Wake's fountains take their colours from the floor
  of your map.
- **Healer**, on a creature, puts a short talk in the box. To change the price, change it
  both in the words and in `heal 25`, which takes the money and heals, if the party
  can pay. It heals by the game's full rest. So in Shattered Lands a
  fifth-level priest in the party can cure a disease by it, and poison can kill
  somebody before it ends.
- **Safe camp** and **Exposed camp**, on scenery, are places to rest. At an exposed
  camp a group may attack. Fire pits and campfires keep their picture, and another safe camp becomes a fire
  ring. Looking at a ring asks whether to rest or wait. The other camps give
  the eight hours at once.

The **Rest** page of Scripts has the map's rules:

- Turn off **Allow resting** to close the ordinary camps. The party can still
  rest at a **Safe camp**.
- For a chance of an attack, place the foes and give them a group name. Choose that
  **Group** and a **Chance %**. At 100 the group attacks every time, until it is
  defeated. Make the group **Peaceful** if it should wait until the party camps.
- `rest` in a trigger or a talk runs the same risk as an exposed camp.

A way to or from your map takes no **Travel time**. Your map has no place on the game's [world
map](PLAYING-WITH-THE-MOD.md#the-world-map): the bar there gives its name, and no trip starts from it.

### Change a creature's sheet

Select the creature, open **Scripts** and press **Sheet** to change this one's scores,
fighting, magic and gear. Every other creature of its kind stays as it was. Press **Keep
changes** when you have finished. When you copy a creature, leave the numbers you don't know alone.

**Character** has its name, race, sex, alignment, side and scores, and its classes with their levels and kits. Dark Sun uses a single STR score, and at 18 it adds 4 to
damage.

**Fighting** has its hit points, armour class, THAC0 and saves. **Fill in THAC0 and saves** writes the ones that go with its classes and levels.
Below are its attacks without a weapon, and the damage they come to.

**Magic** has:

- **Spells** and **Psionic powers**: what it can choose from in a fight. The game decides what it casts. The lists are those the
  game's creatures of the same classes have, so choose the classes first. Give a psionicist enough **Psionic points**.
- **Protected from**: what does no damage to it, or half. In Shattered Lands this also gives it one of the game's sets of attacks.
- **Spells of its own**: see below.

**Gear** is what it holds and wears. **Find** beside each place lists the items that go there. A foe drops its gear after a fight. On a friend
it is only for show. For a two-handed weapon leave the opposite hand empty. The
figure takes the matching outfit of the party's, so look at it in the game,
above all on a creature with an unusual build. In Wake the outfits need your
Shattered Lands folder.

**More** has the usual scores, the most hit points and the other numbers the game keeps. They follow the first tabs, so you can leave them alone.

![The sheet's Fighting tab, with the THAC0 and saves of a class and a level filled in](docs/area-editor/sheet.png)

### Give a creature spells of its own

**Spells of its own**, on the sheet's **Magic** page, lets you pick its spells one
by one: up to 7 in Shattered Lands and 15 in Wake. The list holds the
game's own spells and the mod's, such as Spook, Whirlwind, Blade Barrier and
Harm. The line under it says how the creature uses the one you select.

* The creature needs INT 10 and a wizard or priest class. The window says
  the highest level it can cast. **Check area** warns about a spell it
  can't.
* Its casts run out. In Shattered Lands it has as many of each level as its
  class and level allow. In Wake it casts each spell twice at most, so give
  it several. A creature wounded before the fight has fewer.
* It picks a spell at random and prefers the strong ones. It won't throw a
  fireball at a crowd of its own friends.
* It heals itself at half its hit points or less. It uses a touch spell on
  a foe standing next to it.
* A spell from the other book is cast at the creature's own level: a wizard
  can have Heal.

## Give the watch three blades

Open **Talk** and try this conversation in Shattered
Lands. In Wake of the Ravager, replace both occurrences of `1011` with
`615`. Both numbers name a gythka. For another item, use **Add**. `Blades` is a counter, which starts at zero, and `Open`
is a flag. The editor asks whether to make them when you leave the page.

```
Line Thanks for opening the gate!
if Open

Line Can you arm three guards?
Answer 2 Here is a blade.
if has 1011
if count Blades < 3
take 1011
add Blades 1
Answer 3 Let me try the gate.
if count Blades >= 3
Answer end I'll come back.

Line You lift the gate.
if check STR 15 +2
set Open
```

The first greeting is for the party that opened the gate. Everyone else
starts at line 2. The two tests below the first answer must both pass.
Handing over a blade takes it from the party and brings the menu back.
After three blades the guard offers the gate. The speaker needs at least
15 Strength. Then a roll of 1 to 20 must come up at or below their
Strength plus two. If they fail, talk again to try again.

The list beside the text shows each line and where its answers go.
Click a line to edit it. You can write up to 128 lines with up to eight
answers each. For a message after a fight, put `if dead Raiders` above
the message on a trigger. Give every enemy in that fight the group
name `Raiders`. The editor adds a counter for their deaths.

### Try the talk

Press **Try the talk** to click through the conversation as it stands in the
box, without starting the game. The speaker's words are at the top and the
replies below them, five at a time with the rest under MORE. What the talk
does along the way is in grey.

**Story and party** lists every flag, counter and item the talk asks about.
Tick a flag or type a number, and the replies follow at once. To see the gate in
the talk above, set **Blades** to 2 and the gythkas to 1, then hand over the last
blade. A dice roll, a class or a death has a tick of its own, so you can see
both ways it can go. Flags you ticked in **Test from here** start ticked.

- **Back** returns to the reply before.
- **Talk again** speaks to them a second time, with what has changed so far.
- **Start over** puts everything back as it was at the start.
- **Edit this line** goes back to the box, at the line that shows.

Nothing you do here changes your map. A fight, a walk or a move to another map is only
named, so play those with [Test from here](#try-it-from-any-square).

![Try the talk: handing over the third blade, with the story and the party's items on the right](docs/area-editor/try-the-talk.png)

### Every instruction

These go under a line, an answer or a trigger, one to a row, as those in the
examples above do. **Add** writes most of them for you.

| Write | What it does |
| --- | --- |
| `money 10`, `xp 50` | Gives the party ceramic pieces or experience. |
| `if purse 100`, `pay 100` | Tests for the money, then takes it. |
| `give 1011`, `take 1011` | Gives an item to the character talking, or takes one from the party. |
| `fight self`, `fight Raiders` | Starts a fight with the speaker or a group. |
| `leave`, `leave Raiders` | Takes the speaker or a group off the map. |
| `walk 53 50` | Sends the speaker to column 53, row 50. They set off once the eye is put away. |
| `move 2 61 60` | Takes the party to area 2, column 61, row 60. |
| `say Who goes there?` | The creature speaks without a talk. Use it on **First sight**, **When attacked**, **Catching a thief** and **When killed**, and after the `else` of an `offer`. |
| `talk` | Opens the creature's talk, as the last row of **First sight**. |
| `shop` | Opens the merchant's shop. Only in the talk of a **Merchant**, under **Talk before the shop**. |
| `sound 72` | Plays one of the game's sounds, 1 to 255. |
| `add Blades 1`, `sub Blades 1`, `setcount Blades 0` | Changes a counter. |
| `block 96 66`, `unblock 96 66` | Shuts or opens a square. |
| `toggle 108 23` | Shows the other picture of a glyph door, bars or seal. |
| `rest 2` | Rests two hours. Without a number it rests eight. |
| `if class Ranger`, `if race Elf` | Tests the character talking. On a trigger it tests the leader. |
| `if member Ranger` | True when anyone in the party has that class. |
| `if skill open locks` | Rolls the skill of the character talking or searching. |
| `if chance 25` | True a quarter of the time. |
| `if hour 6 18` | True from 06:00 until 18:00, for opening hours. `if hour 18 6` is the night. |
| `if festival any`, `if festival Dessalia` | True on every festival day of the Merchants' Calendar, or on the days of that one. The others are Highest Sun, Lowest Sun, Assalia and Zenalia. The Loader's combat log must be on. |
| `if gone Raiders` | True when none of the group is on the map. |
| `if here 29` | True when one of the game's own people, by object number, is alive on this map (29 is Kurzak). |
| `if letter 3` | Shattered Lands: true when the party stopped the messengers' letter 1, 2, 3 or 4. |
| `if has brought 30063` | Wake of the Ravager: true when the party carries the item that was 30063 in Shattered Lands. See [what the party brings](#what-the-party-brings-into-wake). |
| `if past won the last battle` | Wake of the Ravager: true when the party did that in Shattered Lands. |

Every test also works with `unless`. To do some rows only when a test holds,
put them between `when` and `end`:

```
when if The watch
  message The guards wave you through.
else
  message The guards bar your way.
end
```

`when ask Do you climb down?` puts a yes-or-no question to the player. After a
No, a trigger asks again once the party has left it and come back. Keep
`give` and `take` outside these blocks.

A line can have a name: `Line @thanks You did it!`. An answer can then lead
to `@thanks` instead of a number, and still finds it when you add lines
above.

In a talk, a trade goes into an `offer`. It gives up to four items, and only if
they all fit in the pack does it go on to the rows below it. If they don't fit,
the party gets none of them and the rows after `else` run:

```
offer 1500, 1500
  take 30061
  set Count helped
else
  say You cannot carry them? Then make room.
end
```

The
[development page](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-AREAS.md#writing-lines-replies-and-actions)
has the rarer ones.

### What the party brings into Wake

A party [taken across](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) keeps its items and remembers what it did. A map
for Wake of the Ravager can ask for both.

**An item** goes by its number in Shattered Lands, after the word `brought`: `if has brought 30063`, `if quantity brought 1012 >= 2`,
`take brought 30063`. The number it has in Wake is another one, and the editor finds it. An item of your own made for a
Shattered Lands map goes by the map's number and the item's name in **Items**: `if has brought 60/letter`. That works on the computer that has
both maps. One of the game's own items that a map changed with **Edit stock** goes the same way, `if has brought 60/blade`: its
number finds only the plain one, and **Check area** warns you. A scroll with a spell can't be asked for, since it becomes Wake's own scroll of that spell. Neither can `give`: give
an item [from the other game](#use-an-item-the-mod-or-another-map-has) instead.

**A deed** goes after `past`: `if past won the last battle`. It is false for a party that didn't do it, and for one made in
Wake or taken across before 3.0.0. So write the line for a party you know nothing about too. The deeds are:

- `escaped the slave pens`
- `won the last battle`
- `led Teaquetzl`
- `killed the Wyvern Master`
- `destroyed Tara`
- `destroyed Balkazar`
- `saved the chief's daughter`
- `Semyon joined the Alliance`
- `Kalinin joined the villages`
- `freed the hot springs`
- `freed the buried temple`
- `made peace in Darkhold`
- `stopped Pehtucl's first letter`
- `stopped Kalkin's first letter`
- `stopped Kalkin's second letter`
- `stopped Pehtucl's last letter`
- `met Kalkin`
- `helped Kalkin`
- `killed Kalkin`
- `gave Izel Kalkin's letter`
- `gave Pehtucl Kalkin's letter`
- `spared Kurzak`
- `stopped the basin`
- `freed the pyramid's captives`
- `freed the pen by the gate`
- `freed the last slaves in the pens`
- `fed the hungry in Draj`
- `met the queen of Draj`
- `betrayed the queen of Draj`
- `Tectuktitlay spoke`
- `fought House Tsalaxa in Draj`
- `met Ylakez`
- `Ylakez died`
- `heard news of Raam`
- `found Toma`
- `Toma died`
- `Toma was cured`
- `worked for House Tsalaxa`
- `fought House Tsalaxa on the Isles`
- `freed the young ssurrans`
- `drove off the raiders`
- `unmasked the patriarch`
- `unmasked Dirssa`
- `killed the shapechangers' ruler`
- `cured the heir`
- `the Druid died`
- `made the pact`

### Check your work

Press **Check area** before you play. It lists what it found, such as a blocked path, a
missing item, a reply nobody can reach or a reward you promised and never give.
Click a line to go to its square or open its script. Rest the pointer on a long one to
read all of it. Most are hints, and a warning about a reward won't stop you
saving.

**Quest flags** lists your flags and counters, and how many more there is room for. Leave the ones marked **Whole number** in place, so your saves
remember the right choices. If a flag is meant to be never set, select it there and press
**Suppress never-set warning**. This changes nothing in the game.

The list also shows how full the map is. Point at a line to see what it
counts. A map can have 255 different ground tiles, and the game can show 240 of them during
one visit. On a map with more, the Loader makes the ones that look most alike the same.

A map you started blank is also held against the maps the game came
with. **Check area** warns when yours does what they hardly ever do:

- It has much less scenery than they have.
- A wide strip along an edge has nothing in it.
- One half mirrors the other.
- The same shapes of room or cliff come back again and again.
- The scenery is spread evenly. In the games it stands in clumps, by walls
  and cliffs.
- A plant or a stone hides part of a wall.
- A shadow lies alone, or a cactus or pillar stands without its own. The games
  often draw the two as separate objects. The warning names the one that is
  missing and where it goes.
- A piece is mirrored that the game never mirrors. Its light and shadow then
  fall on the wrong side.
- Four or more people, creatures or beds stand in even rows.

It looks at how each talk runs, too:

- **Too many replies.** The box holds five, and the rest wait under MORE. Only
  replies that can show at the same time count. A sixth that just ends the talk
  is fine.
- **Only one reply.** The player has nothing to choose. Offer another, or let one
  line say it all. In a short scene you may want it that way.
- **A question that closes the others.** The player asks one thing, and two or
  more other questions can't be asked any more in that talk. In the games, most
  answers lead back to the list. Put the other questions under the answer again,
  as the druid does in [your first map](#your-first-map-in-ten-minutes).

Each of these is named once for a talk, at the line where it's worst.

**Check area** also looks for scenes the party can miss. A trigger drawn across a
street, a stair or a doorway should catch everyone who passes. **Check
area** walks the map from each arrival and warns when there is a way round
the trigger or past its end, and names a square on that way. Make the
trigger longer, or block the gap. If the scene may be missed, write
`missable` on a line of its own in the trigger's instructions. The check
also names a gate that opens only from its far side.

**Check all maps**, in the same window, looks at every area of the game
together. It names areas the game would start without, moves that put the
party inside a wall or on a map that isn't there, and flags that one area
waits for and none sets, or that one sets and none tests. A file it can't read
is named, and the other maps are checked without it.

### How much story there is room for

A save has a few numbers to spare for the flags and counters of all maps. One
number holds 16 flags, or one counter. Beside the maps that come with the mod,
all your own maps together have:

- **Shattered Lands:** 17 numbers, room for 272 flags or 17 counters.
- **Wake of the Ravager:** 29 numbers, room for 464 flags or 28 counters. The
  last counter takes two.

The bar at the top of **Scripts** shows how full they are. Grey is what other
maps use, gold is this one, and the dark end is free. The line turns amber when
less than a tenth is left. The hour of the night (**Set at night** on **This
map**) takes none.

Two maps never share a number by themselves, even if their flags have the same
name. To use another map's flag, press **Use its flag** on **This map**.

## Try it from any square

Press **Test from here** and click the square where the party should start.
You don't have to save the map first.

1. Set the hour, and tick the story flags that should already be set. Every
   other flag of the map starts off, and its foes and visits start fresh.
2. Press **Start the game**. It opens as the Loader opens it, with every map
   in place, those still being made too.
3. Load any save and take one step. The party arrives on your square.
4. To start over, load the save again and take a step. A save you made during the
   test puts the party back where you saved, so you can go on from there. After you change the
   map or a flag, close the game and press **Test from here** again.

When the game closes, your own saves come back as they were when it started.
In Wake, that is after the Loader has [made room in them](RAVAGER.md#your-sequel-saves-are-converted),
as it does at every start. Saves you made
in the test move to `area-test-saves/made-in-test`, beside the Loader; delete
them there when you like. Quick saves and autosaves are off meanwhile. If the
computer or the Loader stops in the middle of a test, open the Loader again:
it puts your own saves back and tells you so.

![Test from here on the Far Sands: the start square, the hour and the story flags](docs/area-editor/test-from-here.png)

## Save, play and share

1. Press **Save**. Keep the suggested folder beside the Loader, `areas/sl`
   or `areas/wotr`. Use **Save as** and a different folder for work you want
   to set aside, and **File → Open my map** to go back to it.
2. Start your game through [the Loader](LOADER.md). If **Started without**
   names your layout, open that file, fix the problem it lists, save it and
   restart.
3. Walk onto the door in the neighbouring area. If you loaded an older save
   made in that area, **leave it and come back** first. The save remembers
   the doors that were there when you saved.
4. Try the return trip. You can add people, doors and scripts later: a save
   made inside still finds the ones it knew. Keep the layout installed while
   you use such a save, and hide someone with a flag instead of deleting them.
   To delete an area, get the party out, save in a separate slot, then delete
   the layout's `.json` file. Its number is free again.
5. To share an area, send the layout's `.json` file. It contains your choices
   and no game files. Your friend needs the mod and both games, as you do.
   They check **Map numbers** first, then put the file in the matching folder
   and start the Loader.

### When you update the mod

Before you update, load any game that was saved on one of your maps, leave the map and
save again. If the new release uses that map's number, the save would otherwise go on
in the release's map.

1. Copy your `.json` files into the new Loader's folder
   ([how to update](SAVES.md#updating)).
2. Open each one with **File → Open my map** before you play. If the new release uses its
   number or its quest flags, the editor offers free ones. Press **Yes**, then
   **Save**. Until you do, the Loader leaves your map out.
3. If another map of yours leads to one whose number changed, make its door lead to the
   new number.

The map's items stay what they are in your saves. A flag that gets another number is
forgotten by them. Maps from 2.21.7 that together have 17 numbers or fewer keep
all their flags.

### If the editor closes before you saved

If the editor or the computer crashed, open the editor again on the same
game. It offers to bring back the changes you hadn't saved. Press **Yes**, then
**Save**. Changes in an open Scripts window are kept only once you press
**Apply** there.
