# Story memory: flags and counters in the scripts' long numbers

**Under test**: `claude/more-story-facts`. The area builder's maps can keep their flags and counters in the free long
numbers of the games' scripts too: 416 more facts in Shattered Lands (752 to 1,168), 64 more in Wake of the Ravager (640 to
704). No helper file changes. Both games, DOSBox and Dark Sun Recompiled (a build of the day's map numbers branch).

## The test map

A "Hall of facts" in each game (`files/2026-12-23-story-memory/facthall.py`: area 97, a copy of 2, and area 72, a copy of
50), which declares a flag at every new place. Nine rows down the hall run the builder's own actions: clear every flag
and ask each with `unless`; set every flag and ask with `if`; then only the even bits, then only the odd ones, asked with
both. Two counters add 1 or 100 for each half of a long number whose 16 answers were right. In the second version the
last long numbers are the counters. A quest in the Journal watches the first and the last flag.

The party was put in the hall with `startat.py`. Its jump touches no story memory, and the saves were of throwaway games.

## What was seen

| | Shattered Lands, DOSBox | Recompiled | Wake, DOSBox | Recompiled |
| --- | --- | --- | --- | --- |
| Every new flag cleared, set and asked | 416 of 416: 26 halves right in all four rounds | the same | 64 of 64: 4 halves right in all four | the same |
| Counters in long numbers | three, to 2020, 2020 and 1000 | read right from DOSBox's save | one, to 1000 | on from the loaded 1000 to 2000 |
| Saved, the program started again, loaded | every flag and counter kept (`SAVE` 31) | DOSBox's save loads with all of them | kept (`SAVE` 32) | DOSBox's save loads with all of them |
| The Journal's quest | given and ended as the flags say, after the load too | given and ended | given and ended, after the load too | the same |

Recompiled's logs had no "no function" line.

- **Older saves.** In all of the kit's saves in `playtest/saves/`, players' own among them, the new places are zero, so no
  old game starts with a fact set. pens-after-arena, semyon-rack-user and ravager-oberhan-done were loaded in the game: every
  flag, number and long number of the game is as saved (`oldsave.py`). In Shattered Lands the Loader sets words 138 and
  190 to 193 and two bytes of its own flags on each load, as before.
- **A new game** has all twenty long numbers clear: both programs clear them wherever they clear the flags and the words
  (Shattered Lands 1A521h and 5343Ah, Wake 1C9D4h and 57AD3h).
- **From Shattered Lands to Wake.** The Loader's transfer of a party with the new facts set, and of one with counters, writes
  what SSI's CHARTRAN.EXE writes (`ravxfer_check.py`: 4 members, 20 chunks, the same). Neither takes any story fact along,
  old or new: Wake starts with its own story.

![The Quest flags page in Shattered Lands and Wake of the Ravager](img/2026-12-23-story-memory.png)

## Learned

- `startat.py`'s box triggers stay round the spot it jumped from. A jump to the same area leaves them there, and
  walking over that spot later jumps again. Go to another area first, then back.
- A map changed between a save and its load gives the loaded party the new scripts under the old triggers. A counter
  added to on the row the party stands on then goes up at once: save off the rows before comparing.
- Clicks timed for a busy machine miss when it is idle: Recompiled's title menu came up a click early and
  the second click started a new game. Wait for the menu's picture before clicking.
