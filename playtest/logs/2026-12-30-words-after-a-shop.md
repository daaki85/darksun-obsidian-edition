# What a trader says once the shop closes (2026-12-30)

Under test: `claude/empty-talk-after-shop` (Daaki's report: leaving Celgor's shop left the talk's box empty) and Recompiled's
`claude/words-after-a-shop`. Nothing was saved.

**How the others were found**: every shop command (24h) in both games' scripts was listed with what follows it. All speak after it but
Celgor's, Kel's (GPL 25 at 590h, sold out), the sequel's road traders' (GPL 43 at 647h) and jann leader's (GPL 54 at 1EB8h, given nothing).

**DOSBox**

- Celgor, `selling-junk-celgor`, `openshop.sh`, Escape. Before: an empty box. Now "Anything else? The guards get curious..." with nothing bought and
  with a cloak bought, and "Learn them well..." with a scroll bought (the purse raised in memory).
- Kel, `startat.py 0x1A 40 40`, then `--run 16000087211600018d8e1400010019` (number 33 at 0, flag 142 set, GPL 25 called): 1, Escape. Before: empty. Now he speaks.
- Road trader, `ravager-roost`, `startat.py --rav 0x32 109 86 --run` with `25h -131, 1, 106, 87, 6, 0` and `1Bh 1, 43, -131, 12` (a woman put
  down, watching for the party with GPL 43): 2, Escape. Before: empty. Now "What else might you require?" She turns some asks away by chance: press 2 again.
- Jann leader, the same woman with GPL 54 at 6687: "Here, have a weapon.", Escape with nothing given: "Is there anything else?" A gift's own words
  were not played, only walked in `test_quest_repairs.py`.

**Recompiled**, 1920x1080: Celgor, Kel and the road trader. The trader's words from before the shop ran into the new ones ("Why not?I've got a fine
supply of weapons.What else might you require?"): the wide view kept what the shop wipes off the game's own box. Mended there; both then
right. The jann was not played there.

Learned: on Recompiled at 1920x1080 the title's menu and the LOAD screen take clicks at (960, 616), (800, 296) and (1430, 302) of the screen.
