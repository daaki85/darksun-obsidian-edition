# 2027-01-02: Acid Arrow's acid in the unchanged Shattered Lands

Under test: the stock GOG 1.10 program in DOSBox, no Loader and no patch, from the save `fountain-user`, in its fight. The question
was OpenDS's: does Acid (effect 1) burn again after the hit? Our note of 21 December said no.

Acid was put on two party members in memory, as the spell's record gives it (a time, no count of charges). **The spell itself was not
cast.** Nothing was saved after the edit.

| Who | Hit points as their turns began |
|---|---|
| Seneca | 200, then 195, then 190 |
| Ester | 200, then 197, then 190 |

- Each loss fits the 2d4 in the code, and came as that member's turn began, two turns in a row.
- **The place**: the start of a turn calls 781ABh (from 577CEh), which asks for effect 1 (781CDh), rolls 2d4 (781D3h) and does the
  damage (78201h). Our earlier reading had followed the count of charges alone (76803h).
- Wake of the Ravager wasn't tried in this play. It was later the same day, and burns at each turn's start too (81D34h;
  [pull request 2119](https://github.com/daaki85/darksun-obsidian-edition/pull/2119)).

**Learned**

- "Nothing calls it" needs a search for the effect's number in every routine, not for the callers of one handler.
