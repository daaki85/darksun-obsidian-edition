# Test log: a text for every blow, and what came of a spell (2026-12-30)

Recompiled's wide view at 1920x1080 and DOSBox at 4:3, both games: `fountain-user` for Shattered Lands, `ravager-after-ambush` and Tyr's thieves
for Wake of the Ravager. The spells, hit points and saving throws were set in memory; nothing was saved.

| Case | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Several misses on one figure | Each has its "Miss"; the older ones go up | The same |
| A wound | Its number rises after the red burst: 14, 16, 12 | 25, 24, 13 twice, 20 |
| A last blow | The whole of it, 14 on a Templar with 6 left | 24 on a thief with 20 left, 13 on a thug |
| A saving throw | "Slow: saved" | "Hold Person: saved", on two thieves |
| Magic resistance | "Slow: resisted" | Not met |
| An effect | "Slowed", "Paralyzed" | "Paralyzed" |
| Healing cast from the USE screen | "+5" once the map is back | "+4" |
| DOSBox: no damage numbers, no motion | "Slow: saved", "Slowed", "+2" | "Hold Person", "Paralyzed" |

Mended on the way:

- **A killing blow showed what was left of the target's hit points** (6 after a burst of 13). It is the whole blow now.
- **A killing blow's number never came in Wake**: the figure is off the map before the number. Recompiled now remembers where each fighter stood a second ago.
- **Healing cast from the USE screen was lost under it.** Texts wait for the map now.
- **A text could be over before it was seen**: once in six casts in each game in DOSBox, the first after a start. The Loader reckoned the text's time from the start of its pass, and
  a pass that reads something for the first time can be long. It is from the moment the text is written now. The first cast after a restart was right then; the lost ones couldn't be made to happen again at will.

Seen, not of this work: in Wake, as the daylight changes, part of a house's wall is darker for about a quarter of a second in the wide view.
No water, jugs or waterskins but the fountain.

## The colors, after Daaki's look at the films

Wake's "+4" was a dull grey where Shattered Lands' "+5" was green: each text took the nearest of its game's 256 colors, and the sequel has no bright green (nor a light
red: its damage was orange). A passing label now carries its ink in full color for Recompiled (`labels.MARK_FULL`), as Shattered Lands shows it. Filmed again: a cure in
Wake (+1) and in Shattered Lands (+3), both (85, 255, 85), and Wake's damage in the same red. In DOSBox healing takes the palette's nearest green: "+2" in Tyr, green.

Seen in the first of these films and mended in Recompiled: a spell's name, pushed up by a number, dropped back as the number ended. The number now stays as long.
A cure cast out of a fight floats nothing over a member who isn't the leader: only the leader is on the map then.
