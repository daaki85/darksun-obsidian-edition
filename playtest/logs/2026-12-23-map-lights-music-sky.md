# 2026-12-23: torches, music, and Wake's sky, night and questions from the area editor

Under test: branch `claude/map-lights-music-sky`, test layouts in `areas/<game>/` (Shattered Lands' area 17, Wake's 64),
removed afterwards. Saves `pens-after-arena` and `ravager-roost`. The lights were
seen again in both games once the branch had met the darkness lantern (#1372) in `nighttint.py`: lit at 22:00, not at 12:00.

- **Lights, Shattered Lands**: at 22:00 a lantern, a torch and a foe's torch are lit, and the person without one is dark. At
  noon none is lit. A light goes out when its bearer dies. Not looked at: the torch lying on the body (a test covers it).
- **Lights, Wake**: lit at 22:00 and 01:00, not at 13:00 under an open sky. The night's tint shows on the map.
- **Night flags, Wake** (numbers 152 and 153): 0/0 at 13:00, 1/0 at 22:00, 1/1 at 01:00. `ravdice.py SECONDS OUT` has to run.
- **Question, Wake**: "Do you know the shore?" stands second in Reyhan's menu, is answered, and is gone the next time.
- **Music, Shattered Lands**: the driver plays song 1, the one picked.
- **Music, Wake**: the CD's number is 19 (track 18) on the map and 22 (track 21) in a fight, both as picked. Start with
  `RAV_CD_MUSIC=1 RAV_SOUND=1 sh ravload.sh ravager-roost`, or the word stays FFFFh.
- With the party at a quarter of its health the game played its own track 4 whatever the map: the stock game does so (state 8
  in DEVELOPMENT-AREAS, "The maps' music"). Healed first, it played ours.
- Water: none.
