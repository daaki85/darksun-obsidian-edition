# Codex's review of Draj's race and class talks (#1769 to #1775)

Under test: branch `claude/draj-talks-review` on `claude/joined-2-22-0`. SL in DOSBox, two games side by side, save `pens-after-arena` with
`gameflags.py 138=1 264=0`, the player of [the first plays](2026-12-26-draj-race-class.md) and
[new scenes](files/2026-12-26-draj-talks-review-scenes.json). Memory edits only, nothing saved.

| Issue | Played | What came of it |
|---|---|---|
| #1769 | Pehtucl killed, the captives let out by a thief; again with the key paid for as well | Free: he dies with no purse and no word of a key (only `Old pens freed` and `Old master dead` are set). Paid: "Your 1,000 ceramic is still in his purse." |
| #1770 | The serf on a second visit: a preserver with Ylakez dead, a druid with her found, and nobody of the sort | "What killed the crops?" is there each time, with the ash and the drain |
| #1771 | A cleric and a druid back at Ylakez, who had told them who falls sick | The examination from her greeting and from "Who falls sick?"; she ends on the pyramid and doesn't tell of the doors again |
| #1772 | Xicotencatl by night, to a fighter, before and after the hungry woman is fed | "What's the meat for?" and on to the braxat; "That woman was hungry." only once she is |
| #1773 | The south pen with a captive killed, a mul by day and the watch by night; the same with nobody killed | No bluff, no threat and no "We've come for the captives."; with all alive the bluff works, in its new words |
| #1773, elsewhere | Xicotencatl with a captive killed | Doesn't ask the party to fetch them |
| #1774 | The sign at the gate after the basin has stopped, then the cages | He leads the party in, names the Alliance and shows the trapdoor |
| #1775 | Bartender to a thri-kreen, night watch to an elf, serf, pen guard, Tlotipec | The new lines, whole in their boxes |

Izel's and Pehtucl's replies about the old pens with a captive hurt weren't played (`test_draj_race_class.py` walks them).

## Learned

- **The arrival in Teaquetzl can start a stock talk** ("I must thank you with all my heart!") before the serf's: the scene's `bark` and a `hook` that
  clicks the fourth reply (`click.py 30 181`).
- A second visit's greeting doesn't start by itself: the player's `offs` clicks do it.
