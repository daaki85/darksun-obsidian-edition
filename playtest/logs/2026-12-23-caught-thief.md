# 2026-12-23: a caught thief is attacked, and hides first at night

Under test: branch `claude/caught-thief-fights`, both games in DOSBox. Nothing saved after a memory edit.

| Game, save | What was done | What was seen |
|---|---|---|
| Shattered Lands, `pens-after-scar`, by day | Cilla picks Kurzak's pocket (d100 85, needs 70) | "Kurzak catches Cilla's hand!", then a fight with Kurzak, a templar and the arena guards |
| the same, 05:00 | Cilla hides (45, needs 50), then picks (95) | "From the shadows, Cilla lifts ..."; no fight |
| the same, the Trustee's own talk | Gerakis, made a thief of 1st level, picks (100, needs 30) | "You fail to pick the trustee's pocket. He grabs your hand!", a click, then the fight, the Trustee alone |
| the same, the Tribe's Village (`startat.py 16 67 57`) | Cilla picks a villager's pocket (96, needs 70) | "Ssurran catches Cilla's hand!", the layout's own "Hunters! The unscaled are killing us!", then the fight with all the villagers near |
| Wake of the Ravager, `ravager-after-ambush`, by day | Ar'Anda fails on the Caravan Master (roll forced, `RAV_PICK_ROLL`) | caught, and a fight with him alone |
| the same, 23:00 | hidden, then a pick (rolls forced) | the coins lifted from the shadows; no fight |

- **The Trustee's first build hung the talk.** With 35h run straight after his line, the fight flag (377Eh:19h) was 1 but the
  menu stayed up and the fight never began, with 31h or 15h after it. The game's "press to continue" text (4Fh with string
  variables 2 and 3, `_Script.page`) before the turn of side fixed it.
- **His menu's length changes** with what the party has asked: Down four times shows the last five lines; the pick line is the
  one above Goodbye, or two above.
- The pick needs a clear line of sight to the person. The innkeeper Reyhan in Wake has no character sheet near the party and
  can't be robbed.
- **Not tried in play**: a thief lit by a lamp on the map (the tests cover it), and an autosave straight after a caught pick.
