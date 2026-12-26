# 2026-12-21: Grey Isles Act 2, the tribe's village and the matriarch's plea

This play tested branch `claude/grey-isles-act-2-village`. The staged tunnel (22), Merchants' Isle (36), Tsalaxa outpost (24) and tribe's village (16) were copied into `areas/sl/` for the play only. The game ran in DOSBox 0.74 from `selling-junk-celgor`, through the Loader's patched copy.

`startat.py` moved the party. Memory edits:
- The clock was set to day with `clockset.py 180000`.
- Outpost word 164 was set with `gameflags.py` for the two plea runs:
  - 258 is Hired plus Kept the secret.
  - 130 is Hired plus Pens freed.

Nothing was saved. Pictures: the `pr-assets` branch, `pr-village/`.

## Getting there

- **The skimmer pilot** stands on the house's docks at (52, 82).
  - He says: "Need a skimmer? Twenty ceramic to the ssurrans' isle. I don't wait, so you walk back."
  - "Here's twenty." took the money (85 down to 65) and moved the party to the village landing.
- **The first build crashed on arrival** ("The game stopped with an error"). `startat.py village` crashed the same way.
  - The stock map with no people loaded fine.
  - Halving the people found Dirssa, then his talk's `if dead Champion` test. The layout had `"Deaths: Champion"` under `flags`, as well as the automatic counter the builder makes for `dead`.
  - The counter now sits under `counters` (word 173), and the builder refuses a counter name under `flags`.
- **The wade lane.** Walking onto the isle's east edge (126, 57) gives: "You wade out into the shallows, testing the silt with every step." The party lands on 16 at (6, 57). Walking back onto (1, 57) returns it to 36 at (121, 57).
- **The blackwash** is crossed on row 59.
  - Gerakis, a gladiator, made the Strength check: "The silt gives way under you! You claw your way out, gasping."
  - Lane found was set (word 172 bit 0).
  - The failure branch (dragged back to (6, 57)) and the ranger or druid sighting were not played. The leader was a gladiator.

## The village

- **The shaman** at (83, 45) uses Codex's face.
  - Her greeting: "Unscaled, at my fire? The hunters said you came over the silt. Speak."
  - "What's wrong here?" then "We'll get them out." gives "A warding mark guards that door. Our hunters heard the guards say 'salt road' to pass it."
  - Word 164 became 8: Know the word is set, so the glyph door opens for this party once the lock is open.
- **Dirssa** at (64, 41) uses his own face.
  - His greeting: "Unscaled. You stink of the house's isle. Why should I not feed you to the silt?"
  - Then "We came to talk.", "Talk is for the weak. Beat my champion, and I will listen.", "We'll fight him." and "Hunter! The unscaled want to bleed. Gut them!"
- **The fight.** Only the champion fought. The other villagers stayed peaceful.
  - It was played out with `PT_NO_EDIT=1 fightout.sh`. K'ratchek killed him in one round (270 XP).
  - Counter 173 read 1.
  - Dirssa then said: "You beat my best hunter. So be it. I will hear you." Heard was set (word 172 = 2).
  - The Kivssan line was asked, then the house line.
- **A villager** at (69, 55), who has no face: "Unscaled! Keep your hands from your weapons. If you want to talk, go to the shaman's fire."
- **Kivssan's stone** at (43, 24), using Use: "A horned stone stands over a grave. Spears lie at its foot."
  - Its Look name says "Lever", as the tunnel lamps' does. That is the switch donor's name, a known polish item.
- **Water:** none on 16. There's no well, jar or water actor.

## The plea

- **Kept the secret (164 = 258), the matriarch in her room (87, 46).**
  - "Come in, and close the door. My husband must not hear this."
  - Then the son's grey scales, the Druid as his father, and "You know how to keep quiet. Nobody in this house will help me. Find the Druid. Find a cure, before my son burns away."
  - "We'll find him." set Plea heard (164 = 2306).
- **Pens freed (164 = 130).**
  - The daughter appears at the halfling landing (32, 41) on entering 36: "Wait! Mother sent me. If the guards see you, they'll kill you."
  - Four boxes follow. "We'll find him." set Plea heard (164 = 2178).
  - "She nods, and runs off toward the house." She then left the map.
  - The narration box keeps her face, as messages in talk do.

## The leftovers (second session)

Each of these was played from a fresh load of `selling-junk-celgor`. Word 164 was set in memory as each case needs.

- **The shaman's thanks.** With Pens freed set (164 = 130):
  - She says: "Our young came home over the silt. They say unscaled ones opened the cages. Was it you?"
  - "It was us." gave 1,000 XP (Gerakis +1,100 with his prime bonus; Cilla got hers too). K'ratchek and Cermak went up a level.
  - Then: "Then the tribe owes you. You are welcome at my fire." Young home was set (172 = 4).
- **Kept the secret (164 = 258).**
  - The shaman: "Our hunters saw you go into the warehouse and come out alone. Our young are still in there. I have nothing to say to you."
  - Dirssa: "Our hunters saw you go into the house's warehouse. You came out without our young. Go, before I gut you."
- **Failing the blackwash.** Gerakis's Strength was set to 3 in memory (`sheetscore.py 0 str=3`) and Lane found was cleared each time.
  - The first try still passed (a roll of 1 or 2 does). Three more tries failed: "The silt gives way and drags you under! You claw your way back to the shallows, coughing silt."
  - Each failure put the party back at (6, 57).
- **A druid spots it.** The druid bit was added to Gerakis's class flags (`sheetedit.py 0 "flags|=0x130"`). Walking east onto column 8 gave: "The silt to the south is too smooth. A sinkhole! You lead the party around it."
  - Lane found was set. Walking onto the blackwash afterwards did nothing.
- **The pens' guard's key** (slice B's leftover).
  - "Tell us the way in, or else." started the fight, which was played out with `PT_NO_EDIT=1 fightout.sh`.
  - Walking by his body gave: "A key hangs from the dead guard's belt. 'Salt road' is scratched on its tag." (164 = 24)
  - Using the glyph door then gave "You say 'salt road', and the glyph goes dark. The door swings open!" (164 = 632)
- **A thief picks the lock** (slice B's leftover). Know the word only was set (164 = 8, as the shaman gives it), and key 4 made Cilla the leader. She used the door.
  - On a failed roll: "You say 'salt road', and the glyph goes dark. But the door is still locked."
  - The game allows one try per thief level, as with every lock. Later tries say she failed this lock at this level.
  - On a reload, the first roll succeeded: "You pick the lock and say 'salt road'. The glyph goes dark, and the door swings open!" (164 = 632)

## Not played

- The Kivssan and Laussa answers of the shaman. They only open talk lines; no flags are set.
- The pilot refusing a party after the young are freed.
