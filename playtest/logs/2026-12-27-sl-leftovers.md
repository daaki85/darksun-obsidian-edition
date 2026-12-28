# The playtests' leftover finds (2026-12-27)

For the release after 3.0.1. DOSBox, and Dark Sun Recompiled at 1920x1080 where "wide" is said. Memory edits where named; nothing saved after one.

- **Webs and Strength.** SL (DOSBox) and Wake (wide, the robbers' fight of `ravager-after-ambush`, everybody at 300 hit points): Gerakis (STR 24) and two Thugs
  (22) were free after 3 rounds, a Pedestrian and two Thieves (15) after 5, Thy'rokh (set to 10) stayed stuck to the end. After the fight
  everybody was free and the party walked through the web both ways. The first Wake build freed only some: its code read the fight's list a byte early.
- **Only a charmed member left.** Both games: "YOUR PARTY HAS BEEN DEFEATED" while a foe lives; a fight won with one charmed stays won.
- **The arena's gate with a foe alive out of sight** (SL, wide): a step on it says why it stays shut, and the play goes on.
- **Things made for the party** (SL): leader's pack full, the statue piece and both bottles of wine went to the next member; all four full, the
  statue piece stayed on the ground with its message. The trial sword wasn't played.
- **The slavers' guard** (SL, area 14h). Standing still, the alarm came at 3.7 s with the game's 10 squares; at 25 it came after 7.5 s in DOSBox and
  6.0 wide. A party that follows reaches the pen. The second walk (pen to leader) is 23 squares long: at 25 the leader's scene began with the
  party still in the pen, so it is 18 there, and the alarm came after 4.1 s.
- **Enemies' own psionic powers** (`foepower.py`, wide). SL's fountain ambush: Superior Invisibility and Inertial Barrier went to the guards who used
  them, Psychic Crush to the party. Wake's robbers: Enhanced Strength and Energy Control on themselves, Psychic Crush on the party.
- **Computer Control standing still**: seen for one turn, 16 squares from the last foe round a rock; the next turn it walked. Cause not found, left.
- Not played: the Blue Slaad's disease and the Babau's touch (the game's own again), webs in SL wide.

Learned:

- **`startat --run` into the middle of an IF** ends in "BAD GPL EXIT" with the game's own script too.
- **`session.py stop` says nothing when it stops nothing**: look whether the pid is gone before the other game's tools run.
- **On the wide map the view stays still while the party walks.** A click worked out from the camera of a moment ago lands far off: read it again.
- **The pens' gate talk** (area 14h): from the pen, walk to 280,296, then 216,280 and 216,296. Coming straight down stops at "NO PATH" with no talk.
