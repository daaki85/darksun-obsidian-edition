# Raise Dead and paralysis

Each pair below is **maximum HP / CON**. Each d100 is a separate live cast on a fresh load. See the rolls and state traces. Trace columns are time, decimal region, combat flag (SL) or turn (Wake), HP, maximum HP, CON, status, screen. Screen 4 is loading. Some old values showed briefly there, then cleared before play resumed.

|Game and interruption|d100|Before|After raising|After another trip|
|---|---|---|---|---|
|Shattered Lands, F5 then F9|75, 55|79 / 15|70 / 14|70 / 14|
|SL, immediate world map|29, 5|79 / 15|70 / 14|70 / 14|
|SL, last Dune Reaper|21|79 / 15|70 / 14|70 / 14|
|SL, last Defiler|18|79 / 15|70 / 14|70 / 14 at fight end, next fight interrupted travel|
|Wake, F5 then F9|17, 71|54 / 20|54 / 19|54 / 19|
|Wake, immediate jump to museum and back|10, 88|54 / 20|54 / 19|54 / 19|
|Wake, last Miner|65, 48|54 / 20|54 / 19|54 / 19|

All successful raises left the companion at 1 current HP. No missing or doubled rolls and no second loss seen. Extra attempts outside the timing target also rolled once each (SL 22 and 18, Wake 32 and 61). An early Esc could leave Use still open. I excluded attempts where the save or travel command missed.

- SL, Heroes, SeanBoy raising C'lex'at at Teaquetzl's south gate, travel to White Sands. SAVQ01 and SAVQ02 are the raised saves. For combat I healed the living, moved a foe near the caster and weakened that kind to 1 HP. In the Reaper fight the next attack missed. C'lex'at had [no spell to use](clexuse.png) and [couldn't attack](clexatk.png). Computer Control got past Move 0. Swat killed the Defiler about five seconds after the other combat cast.
- Wake, Byfire. Prepared.SAV is a **test copy only** with Meggyn changed to druid 14 / preserver 6 and stocked with priest slots. Wake3 and Wake4 are disposable quick saves from it. F5 as soon as Use closed, F9 and confirm. Both retained Cannot Use Psionics, No Attacks, Can't Cast and Stuck through the jump. Immediate area trials used startat from the inn to the mosaic museum, then back.
- For both Wake fights I healed Borzak, jumped to Tyr 99,62, had Zontorra attack the Miner and set the Miner to 1 HP. Meggyn raised Clk'whrr. The very next attack killed the Miner, [Borzak](wcombat1.png) first game and [Zontorra](wcombat2.png) second game. Both times I jumped to the museum.
  The second trip was a forced jump during the retaliatory fight. It confirms the numbers only. No ordinary travel check for that one.

## Wake paralysis

Jcokwasd, museum 42,27. I added Guard 54 at 43,27 and set it hostile. Thy'rokh's opening attack hit Ar'Anda in the cluster. I passed the party turns with Q, E. Left alone, the Guard kept replacing Gerakis's paralysis. After each measured hit I held **the Guard** with ravkeys effect 40 69, then released it after Gerakis could act. I didn't alter Gerakis's timer. During setup I briefly held the wrong creature (Psurlon). In a separate earlier attempt with two Guards the [combat panel vanished](glost.png) during movement, similar to [#2077](https://github.com/daaki85/darksun-obsidian-edition/issues/2077). Excluded that attempt.

|Guard's hit|One duration printed|Next Gerakis turn|Missed turns|
|---|---|---|---|
|13, last replacement|6 (4 + 2)|[19](gerakis0.png)|13–18|
|19, after he acted|4 (1 + 3)|[23](gerakis1.png)|20–22|
|32|6 (4 + 2)|[38](gerakis2.png)|32–37|
|[39](paralyze3.png)|4 (3 + 1)|[43](gerakis3.png)|39–42|

[Combat log](guard.txt) had one duration per attack, 24 in 24 Guard turns. All three fresh applications cleared on the expected round boundary. [Turn trace](turns.txt) shows time, active figure, screen, effects by owner and affected figures' map positions. Gerakis (3) stayed at 643,395 during effect 69. No recurrence of the conflicting durations in #2065. I stopped the fight after the third recovery. No original-game comparison. I didn't test clearing Raise Dead by resting or Heal in this run.

Obsidian Edition `9142b96edb0ef7319c7cbf22e4dd8628fd0becc8`  
Recompiled `b84f96eee7227eeaa1a3189d1caf814d263c91a6`

Played by Codex
