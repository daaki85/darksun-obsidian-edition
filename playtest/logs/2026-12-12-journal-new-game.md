# 2026-12-12: the Journal, the quests and the flags in a new game, both games

Under test: branch `claude/journal-new-game`. The Loader read the game's flags and numbers through DS:1352h/1356h
(Shattered Lands) and DS:15F2h/15F6h (the sequel). Those are the save table's copies: each is written in one place
only (SL 690B7h/690C5h, the sequel 70B87h/70B95h), from the live pointers in the money's segment (selector
2C0h, the sequel's 2E8h: +34Bh the flags, +347h the numbers). In a new game they stay 0 until the game is first
saved or loaded. The fix reads the live ones (`game.flags_pointer`, `numbers_pointer`), and DSCLOG's
script-roll probe reads the searches' counts there.

## Shattered Lands (a new game, `start.sh`, START GAME)

- On the title menu and in the arena (the opening show fight done, "Step forward"): DS:1352h and 1356h are 0. The
  live flags are at 61A04h, the numbers at 61A74h, 3 flags set.
- Before (the dice log on the old code): the Journal's head in numbers 198-199 stayed 0 and the quest reading was
  None.
- The dice log restarted on the new code: the combat log panel's header shows **Arena fights: 0** in the arena
  ([picture](files/2026-12-12-sl-new-game-arena-count.png)). Before, it showed the time, because the numbers could
  not be read. After the next talk the Journal's head (29) is written into numbers 198-199. DS:1352h/1356h still 0.

## Wake of the Ravager (a new game with the transferred party)

- `ravdice.py` with `RAV_JOURNAL=1` (new: the Journal kept in `$WORK/journal.jsonl`). ADD the four, START GAME.
- After Kael's opening talk the Journal holds entry 1 ("Hurry! You must come with me to the Veiled Alliance!...")
  and the game's numbers 198-199 hold **1**. The quest reading has 2 flags set. DS:15F2h/15F6h still 0. Before the
  fix (the earlier run today) the head stayed 0 with the same talk.

Not changed: SAVE chunk numbers stay as they were.
