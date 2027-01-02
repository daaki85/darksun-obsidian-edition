# Three faults from Codex's fifth playtest

Mod issues 2120, 2121 and 2122, all on Dark Sun Recompiled built from `d04e760f` with the release's helpers (ds1o-9913bff8, ds2o-54fd1427), Xvfb, no sound.
The saves are Codex's (`pr-assets`, `playtest-3-0-9/reports`) and this folder's `pens-after-arena`, `pens-after-scar` and `rest-no-call-user`.

## Bonus experience after switching saves (issue 2122)

The log tells a load by the map being read. Its look missed that when the Loader was held up for a few seconds, and a later save of the same party then looked
like experience just earned, so the bonus for high abilities was written into the party. Brought about by stopping the dice log (SIGSTOP) as the save loads:

| Game, saves | Held | Before | With the fix |
|---|---|---|---|
| Wake, the Crypt then Cosmos | 6 s | Ashara +1,051,760 XP with +95,614 bonus, Shandra +23,541, Ulf +153,793, Durny +36,602 | the save's 1,820,712 / 886,586 / 2,413,502 / 1,150,437, no line |
| Wake, the ambush then Arslan | 6 s | not played | the save's 45,998 / 71,000 / 41,000 / 93,000 |
| Shattered Lands, `pens-after-arena` then `pens-after-scar` | 6 s | the load was seen | not played |
| Shattered Lands, the same | 14 s | Gerakis +1,510 XP with +137 bonus, level-up lines | the save's 8,806 / 4,091 / 5,806 / 4,091, no line |

A load is now also told by the clock: it went on by more than the time that passed, a fight's rounds and whole hours (a rest, a road) can explain, and so did
the map's. Checks that nothing else is taken for a load, with the log held the same way:

- Wake, the experience for the Elder Brain's tank: paid with its bonus (Ashara and Ulf +110,000 in all, Shandra and Durny +52,500).
- Shattered Lands, `rest-no-call-user`: a wait until dusk ("The party waited 1 hour, until dusk.") and eight hours of rest ("The party rested 8 hours.").
- Not played: a road, a rest in Wake. `LoadSeenTests` has a road, a rest, a wait and a way out.

What it can't tell: a save whose clock is less than about 90 game seconds ahead, when the map's reading is missed too.

## The Elder Brain's tank (Wake, issue 2120)

Before: "Shandra attacks ? ... -> miss" on a d20 of 4, and the tank broke all the same. The tank is object 1339, a thing with a moving picture (kind 5), and
any attack breaks it. Now: "Shandra attacks the Elder Brain's tank ... -> HIT (it breaks)", and in the panel "Shandra hits the Elder Brain's tank (it breaks)".

## Not now before the first build (issue 2121)

A Recompiled with no game built, started by the Loader, Escape at the question. Before: "Dark Sun Recompiled closed with exit code 1" and a crash report. Now
"Dark Sun Recompiled closed." and none, in both games. BUILD IT with a builder that fails still gives the report.

## A spell scroll's words (Shattered Lands, Recompiled's issue 579)

Codex's `part-6/Scrolls.SAV` at 1920x1080. A scroll that teaches a spell had the words of a rolled sheet ("a message, a map or a spell"). In Shattered
Lands all of these are named "Scroll": the spells' are of type 96 and the story's (objects 1092, 1517, 1518, 2045, 30055, 30115 to 30117) of type 60.
Two causes: the Loader looked at the name before the type, and the box found its words by the name alone, so with both kinds about one would have had the
other's. Now Gerakis' Fogbolt scroll has "A spell written in magic signs. The writing fades once somebody learns it." With that one turned into type 60 in
memory (no save made), it has the rolled sheet's words and the Spook scroll under it keeps the spell's.

No water seen: no new area.
