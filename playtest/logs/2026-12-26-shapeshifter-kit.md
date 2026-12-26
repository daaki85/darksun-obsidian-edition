# 2026-12-26: the Shapeshifter in the Wanderer's place

Under test: branch `claude/druid-kits` (DSCLOG 89,392 bytes, DSCLOG2 120,928) against `obsidian-edition` a468b74b, in
DOSBox. Each game from its own copy (`PLAYTEST_WORK=/tmp/play`) and the build from a worktree of its own, so the test
suite could run beside them.

| Step | Seen |
|---|---|
| Shattered Lands, `kitbegin.sh`, a human druid in slot 2, KITS | NO KIT, WARDEN, LIFEBINDER, SHAPESHIFT: the word fits its row |
| SHAPESHIFT, AIR, P-KINESIS, DONE | kit byte 3; `sheetinfo.py`: Shapeshifter; AC 6 with DEX 19 (no Wanderer's 1 worse); Effects: KIT: SHAPESHIFT |
| The same with the old build | WANDERER: HookBoldt, DEX 18, AC 7 |
| That `CHARSAVE.GFF` opened by the new build, HookBoldt added from ADD | Shapeshifter, AC 6, Effects KIT: SHAPESHIFT; scores, hit points, PSP and gear as they were |
| Wake of the Ravager, `ravcreation.sh 0`, a human druid, KITS | the same four rows; made (AC 7 with DEX 17), Effects KIT: SHAPESHIFT |

![The same druid in the old build and the new, Shattered Lands](img/2026-12-26-shapeshifter-kit.png)

Learned:

- `ravdice.py` needs its SECONDS: without them it stops at once with an IndexError, and Wake's screen is then without
  the Loader's kits rule.
- `ravcreation.sh 0` ends in ZeroDivisionError after the screen is open: no fault of the screen.
- An older build's character for a newer one: the older build from a worktree of its commit with the same
  `PLAYTEST_WORK`, Escape from VIEW CHARACTER (that writes `CHARSAVE.GFF`), then the newer build's `start.sh` (not
  `kitbegin.sh`, which puts the stock roster back) and ADD.
- No Recompiled here: it has no entry list yet for these two helpers.
