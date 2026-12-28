# A click on a name (2026-12-27)

The user: "Hayneedle landed behind a gladiator and can't be looted. We need a way to interact with objects behind NPCs", with a picture of
Merzol's pen on Dark Sun Recompiled 0.3.0, the names and rings up.

**The game before.** What is under the pointer comes from one routine (SL's file 25B52h, the sequel's 29DBDh): the frontmost thing with a picture
pixel there. The lighting up, the pointer's shape and the click all ask it. An item wholly behind somebody has no pixel left, so nothing reaches it
till they move, and a gladiator in Merzol's pen stands still.

**The change.** While Alt is held the pointer on a name is on that name's thing
([how](../../obsidian-edition/DEVELOPMENT-SCREENS.md#showing-what-can-be-used-alt)).

| Case | Seen |
|---|---|
| Shattered Lands, DOSBox (`pens-after-arena`, the party put in Merzol's pen), the haystack half behind the half-giant, the eye on its name | Its box opened; Merzol warned the party and the sneaking rolls ran, as with a click on the hay |
| The hay searched unseen: Hayneedle and the sack dropped at the searcher's feet, behind the party | Nothing of either to click; Hayneedle by its name went on the pointer |
| An item five squares off, by its name and by its picture | Taken both ways: the same reach |
| Shattered Lands, Recompiled, wide 1920x1080, the same search | Hayneedle on the pointer; the sack by its name, `YOU FIND 100$` |
| The same with a pretend controller: LT held, the left stick, A on "A haystack" | The haystack's box |
| Wake of the Ravager, DOSBox (`ravager-fayina`): a door behind the leader, the eye on its name; Fayina by hers | The door shut; her box opened. The door farther off kept its red eye |
| Wake of the Ravager, Recompiled, wide (`ravager-fayina-key`): the storeroom key dropped (DROP), it fell behind the wall | The key on the pointer by its name |
| Shattered Lands, Recompiled, wide, the attack pointer on a gladiator's name | He was attacked, and a fight began |
| Recompiled, a fight to its end (`fountain-user`) and a rest (`rest-no-call-user`), and in the sequel (the Cloud's air drakes, the party beaten; the ring in the Roost) | No missing function |

Not tried: a real controller, Windows.

## Learned

- **A name's bit** is off while its slot is rewritten, so a click never takes one name for another. A name shows red (the red eye) until the
  pointer moves: the game works out the pointer's shape only then.
- **The window system took the click.** Recompiled let Alt and a drag on the picture move its window, and the window system swallows every
  Alt and click then. With the mod only the title bar moves it. A container has no window manager to show it; `tests/titlebar.c` does.
- **`teleport.py` can leave the wide picture small and grey**, the game's own view alone in the middle. A step with an arrow key brings the wide map back.
- **`DS_PAD_PLAY` runs from the program's start**, so do the set-up first (a load takes about 65 s) and give the steps times past it.
- **An item dropped in Wake falls at the member who drops it**, not the leader: behind a wall, if that member stands there.
- **A click script of your own beside `env.sh`** needs `PT` set again after sourcing it (it works it out from the script's own folder), or no dice log starts.
