# 24 December 2026 · The view after a fight, the walk arrow in the computer's turns, a new level's hit points

**Under test**: the branch `claude/after-fight-view` against the build before it, both games in DOSBox 0.74 with the Loader's start.
Memory edits in every run, so nothing was saved from them.

## Shattered Lands (`fountain-user`, the ambush)

- **Before**: the view dragged east in a party turn (camera 728 to 1728), the foes killed in memory, G to end the turn. The fight was over and
  the view stayed at 1728, the leader at 888: nobody on the screen. The 5 key didn't bring it back.
- **After**: the same, and the view is on the leader as the fight ends (camera 728).
- **Computer Control before**: set for all four in memory (the creature's +21h bit 20h), then a right-click to the sword, then to the eye:
  Jenna's turn stood still 12 seconds with each. **After**: fourteen right-clicks in a row, and the arrow was back each time; the
  party fought on and won.

## Wake of the Ravager (a new game, the Draxans in the street)

- **Hit points before**: Ar'Anda made a fighter 9/preserver 10 at 374,900 XP. At 11th level CHOOSE A SPELL showed 82 as the most; once the
  weapon was picked it was 80. **After**: 80 from the start.
- **The view**: dragged away before the last kill it came back by itself in both builds, as the next turn or the script's message brings it.
- **Computer Control before**: the sword up in Thy'rokh's turn, 12 seconds and nothing done. **After**: the arrow back at once, the
  turn played.

## Lessons

- A right-click soon after Computer Control goes on may not stop the turn under way; click again in a later turn to see it wait.
- Foes at 1 HP end the street fight in seconds: `ravlevel.py foes 400` for a test of turns.
- Never press Escape in a loop to shut a menu in a fight: with nothing open it asks EXIT GAME?, and the next key answers it.
- **PSP**: the first XP award after creation raises the PSP of a member without the psionicist class by 4 a level, once: the game's own way.
