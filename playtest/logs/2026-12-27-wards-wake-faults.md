# ElWardoLoco's findings in Wake, played (2026-12-27)

The patches of `claude/wards-wake-faults`, from the Preserver Engine's lists of Wake's faults: names and places are ElWardoLoco's, read from
the code. DOSBox with the Loader's copy, a fresh folder each time; the ambush in Tyr with Ar'Anda at level 18 (test edits, never kept).

| What | Seen |
|---|---|
| Power Word, Stun (`word_stun_*`) | 4d4 = 6 rounds: an ending 360 s on, and it ended then |
| Protection from Evil 10' Radius (`evil_radius_side`) | Gerakis's reached Terrannus, Thy'rokh and Gerakis in the round |
| The gravest condition (`condition_weights`) | Slowed and Poisoned together: "Poisoned" |
| Anti-Magic Shell (`shell_stands`) | before: added and gone within 4 ms, by its own sweep. After: it stands, the other spells end, Cure Light Wounds does nothing, she can't cast |
| ... its icon on EFFECTS (`effects_click_*`) | one click and it is gone |
| The hit point bar at -3 of 70 | before: full. After: empty |
| Breaking free (`bend_bars`) | Spider Strand on two Draxans. STR 11 (2%): held in rounds 4 and 5. STR 25 (99%): free at its next turn |
| The quiet tunes (`quiet_tunes`) | Tyr's track 17 ended, then track 33 began by itself (`RAV_CD_MUSIC=1 RAV_SOUND=1`) |
| A save made in a web (`area_pairs`) | `SAVE` 26 is `04000400`. Cut back to the plain game's two bytes: loaded with nobody in the web, and after its end Thy'rokh and Gerakis kept effect 66 wherever they walked. With the four bytes: gone as they walked off |

Not played, only run in unicorn or read: the lost fight's picture, the track of a badly hurt party's fight, two CD drives, the last
switch under the help page, the joined texts, the synthesizer's record, a save that can't be opened.

## On Dark Sun Recompiled

Its `claude/next-patch` (10a5640) built with this branch's mod, both games; test edits in throwaway folders.

| What | Seen |
|---|---|
| Wake: the save inside a web | loads with 3 effects and 3 pairs; the web made to end, the party walked off, and both webbed members are clear |
| Wake: the quiet tunes | the street's tune (track 13) ran out, then tracks 25 and 30 played, both from the unused rows |
| Wake: Anti-Magic Shell | cast from USE on the street, it stands; its icon is on EFFECTS, and one click there ends it |
| Wake: a Caravan Master at -3 hit points | the bar is empty but for its first line |
| Shattered Lands: Legcrusher at -3 of 50 | the same |
| Shattered Lands: the pairs' count, set to 2, saved with F1, set to 0, loaded with F2 | 2 again (a count set by hand; no web was cast there) |

Not played on either: item needs over 255, the tune at step 8, two CD drives, the help switch, the joined text cut, the
synthesizer, a save that can't be read. Their bytes are in the tests, against the real files.

## Learned

- An overlay's `cmp` may be one of `ravspells.CMP_SITES`: a patch over it gives "ns_cmp_... differs" from the dice log, not from the Loader's start.
- `ravclick.py`'s y is the pointer's tip as the game counts it: the USE screen's first row of icons takes 60, not 72 where it is drawn.
- **A web's end without the wait**: its event is in the first queue (DS:2A63h, count DS:2A6Bh, 17 bytes each); its due time (the first dword) made 1 ends it at once.
- **A laid area**: who stands in which is 3 bytes a pair at 3B0h:0Fh (the creature, the area's number), their count DS:2102h beside the effects' DS:2100h.
- **The music's state**: DS:08BCh what is asked for (1 arriving, 2 walking, 3 a fight), 08BEh the last played, 08BAh a pause running, 43F8h its passes.
- The LOADED street's own tune is under two minutes (106 s), so the quiet ones can be waited for.
- `ravknow.py` writes the known spells at a fixed address that is DOSBox's: on Recompiled (loaded at A00h) they are at load +
  3D620h + 39Ch, 15 bytes a member. `ravlevel.py` finds its own places in both.
- `loadsave.sh`'s and `start_recomp.sh`'s clicks missed on a second display (:56): click the program's window by hand there.
