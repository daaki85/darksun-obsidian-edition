# 2026-12-22: Grey Isles Acts 2 to 4 before they ship

Branch `claude/grey-isles-ship-acts-2-4`: the later maps moved into `areas/sl/`, played on the Loader's
real build from `selling-junk-celgor` (memory edits for every jump: nothing saved). Pictures are on the
pull request.

## The game's own allies and the war band at Draj's last battle (GPL 62)

- Loaded with `gameflags.py 270=1 136=1 n49=1 n189=4096` and `startat.py 0x0A 85 22`. Only the Village
  Hero (Cedrilte's, obj 294) came of the stock allies with those flags.
- **No XP for an ally's death.** The Village Hero, killed once by a guard's bow and once by a templar's spell,
  paid the party nothing; so did both ssurrans, killed by Magic Missile and Ballistic Attack. An earlier
  run's XP came from a Psionic Blast kill (its own path, not tried on a stock ally).
- **The war band at the Village Hero's strength** (`tribe-village.json`'s War band, both actors and
  objects): `foeset.py` read level 9, 46 HP for both ssurrans and the Hero; in the fight (`KEEP_HP=1 HEAL=1
  fightout.sh`) they hit at THAC0 12 for 1d8+4. A Daggoran charmed one, which then attacked Gerakis: the
  game's Charm, not ours.
- **Trap**: `fightloop2.sh` sets every creature not in the party to 1 HP, allies too: use `KEEP_HP=1` to
  watch allies fight.

## The Druid's Grey's Scale

- The chest and helm were stand-in quest items (base 2244). Now armour: the chest from 1033 (scale chest)
  with material 4 (metal), AC 3, +2, power 88 (Resist Fire) and 40,000; the helm from 1021 with material 4,
  AC 1, +2 and 30,000 (`areaitems` gained `material` and `power`).
- Played: the Druid's "It's right here, by his bed." refused with a full pack, then given to Cilla. Its box:
  "Metal Grey's Scale+2", AC BONUS:5, 40000. Worn by Gerakis: AC 6 to 2 (leather off), and `effects.py`
  showed Prot Fire (40) on him with no end. The helm (given by `giveobj2.py 3 4612`): AC BONUS:3, 30000.

## Replayed on the finished maps

- **Dock raid** (36): `n164=3`, the clock at 22:00 (`clockset.py 136800`), start at (60,70). Stepping on
  row 74 brought "Shapes climb out of the silt onto the pier. Ssurrans!" and the raid; after it, row 71
  brought the raider's words. `route.py` refused every target on 36 ("target square not floor: (3, 4)"):
  click the floor on screen instead.
- **Pens alarm** (24): `n164=131` (Pens freed), start at (96,63), walk to row 59: the captain's alarm and the
  house guards' ambush. Some guards could not reach the party ("NO PATH FROM HERE").
- **Act 4's end** (24): `n177=68` (Ruler fallen, True bones), `n164=3`, start at (87,49). The shaman stands
  by the matriarch. "Is it finished?", the husband's death, the shaman's terms ("Open the cages first", the
  young let out), "Then the tribe will walk your sands for you", 10,000 XP (level picks), "Then it's
  settled." and the shield, refused with a full pack. Ironbulwark's give was played on 2026-12-22 before.
- **Art from PR 1337**: the heir restless in his bed (24), the giants' chief on his seat (37).
- **Talking in a crowded room**: the Look click hit a party member and opened USE three times; the
  `pos2.sh` screen y is the 240-row window's, so multiply by 0.83 for `click.py`.

## Water

No new area reached (all known from earlier plays).
