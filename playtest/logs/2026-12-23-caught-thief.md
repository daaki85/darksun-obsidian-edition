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

## Their own answer to a thief (branch `claude/thief-caught-reactions`, later the same day)

An area layout's `caught` actions, told from a blow by the game's saved number 196 (`pickpocket.CAUGHT_NUMBER`).

| Game, save | What was done | What was seen |
|---|---|---|
| Shattered Lands, `pens-after-scar`, the Tribe's Village (`startat.py 16 67 57`) | Cilla fails on a villager (roll forced) | 196 reads 1 with the window up, then "Your hand is in my pouch, unscaled! Thieves!", 196 reads 0, and the villagers near all join the fight |
| the same, Far Sands (`startat.py far-sands 29 33`) | Cilla fails on Garr, who has no `attacked` | "The silt runners are faster than you, thief!" with his face, then a fight begins, but without him: round 1 lists only the party (a fault, below) |
| Wake of the Ravager, `ravager-after-ambush`, Notaku | Ar'Anda fails (`RAV_PICK_ROLL=100`) | 196 reads 1 with the window up, 0 once round 1 begins |

- **The mark stayed on after the fight began** in the first build, for a person whose script doesn't clear it: the clearing sat
  in `_initiative_due`, and a roll that comes right after the initiative prints the round from `describe` instead. It is in
  `initiative_lines` now, which both use.
- No map of Wake's has a person with `caught` yet: there the mark was played, and the script only built (`test_areas.py`).
- The Loader's log and a second one on the same game both keep the panel: stop the old one before starting another.

## A person with no friends and no fight of their own (branch `claude/caught-lines-second-read`)

**The fault**, found by reading: Shattered Lands' `CAUGHT_FAR` took 360h, which DSUN.EXE's own code loads at 7556Dh, for the
things table's segment. It is the overlay manager's number for it (377Eh:19h is 2B8h there, for one); the segment is 3972h
(`THINGS_SEG`). So the side was written into a stranger's record or none, and the robbed fought only if their script turned
them. Garr's doesn't. The test wrote its thing at the same wrong place, so it passed. `THINGS_SEG` now, in both.

| Game, save | What was done | What was seen |
|---|---|---|
| Shattered Lands, `pens-after-scar`, Garr (`startat.py far-sands 29 33`) | Cilla fails (roll forced) | his words, "Round 1: K'ratchek 30, Cermak 28, Cilla 26, Garr 24, Gerakis 21"; on his turn he walks up and attacks K'ratchek |
| Wake of the Ravager, `ravager-after-ambush`, Notaku | Ar'Anda fails (`RAV_PICK_ROLL=100`) | his side (creature +15h, `ravcreatures.py` before and after) goes from 6 to 7, a foe's, nobody else's changes, and he is in round 1 |

- `CAUGHT_T`'s addresses in the sequel (18C9h, 3C10h, 0695h) are real segments: each routine's first bytes are there in the file.
- **Read round 1's list**: a fight that begins proves nothing about who is in it.
