# 2026-12-07: the purse's sound after S's TAKE IT, played on the shop's screen

**Under test:** branch `claude/sell-sound-now` (on `obsidian-edition` at #641). Daaki's find: after S and TAKE IT
the sale's sound played only once the shop was left.

**Why:** the Loader asked for the purse (SOUND_REQ, header +1822) after it wrote SB_DONE, and the only thing that
played SOUND_REQ was SOUND_TICK in the map's main loop, which doesn't run while a shop is up.

**The fix:** the Loader writes SOUND_REQ before SB_DONE (`dicelog._sell_pass`, Ravager's through it), and the
helpers play it as they draw the shop again: DSCLOG's SHOP_LOOP calls SOUND_TICK after the tail's SELL_ASK
(3 bytes resident; IF on, as SELL_ASK left it), DSCLOG2's SELL_ASK (tail) calls its SOUND_TICK after the redraw.

## Shattered Lands (DOSBox, `selling-junk-user`, `openshop.sh`, `sellsound.py`)

- Fixed build: offer "I'll give you 95$"; TAKE IT: SB_DONE, the sound asked (141, the purse) at 0.159 s after the
  click and played (SOUND_REQ back to FFFFh) at 0.163 s, the shop's screen byte (DS:11B2h) still 1. Shop drawn again:
  SOLD!, money 85$ -> 180$ ([picture](img/2026-12-07-sell-sound-sl-sold.png)).
- Control (`git stash`: DSCLOG and dicelog.py as on obsidian-edition): the same sale, the sound asked at 0.160 s and
  **still asked** 4 s later on the shop's screen.

## Wake of the Ravager (DOSBox, `ravager-after-ambush`, Notaku's shop)

- Route as `logs/2026-11-25-ravager-shops-scrolls.md` (`ravgo.py x 1176 y 1224 x 296 y 936`; two right-clicks, the
  eye on him at game 175,12; the Look box's talk button at 197,66 (the window 640x480: game y is screen y / 2.4); keys
  3, 1, 3, 2).
- Gerakis's two Bone Brigandine Armors put in his backpack (`pickpocket.place` inside `log._items_writable()`, cells
  14 and 15: a test edit, nothing saved), `ravdice.py` running with `RAV_NO_SAVES=1`, Gerakis shown.
- `PT_RAV=1 BOX_OFF=1914 SCREEN=0x143D sellsound.py`: offer "I'll give you 42$"; TAKE IT: "Gerakis sells 2 things for
  42 ceramic pieces", the sound asked at 0.298 s and played at 0.316 s, SHOP_SCREEN still 1; SOLD!, 5,000 -> 5,042
  ([picture](img/2026-12-07-sell-sound-rav-sold.png)). No crash.
- `sellsound.py` first clicked TAKE IT with SL's `click.py`, which reads SL's pointer: missed. It now takes
  `ravclick.py` with PT_RAV.

Hearing the sound itself wasn't checked here (no audio in the container): SOUND_REQ taken is PLAY_SOUND called.
