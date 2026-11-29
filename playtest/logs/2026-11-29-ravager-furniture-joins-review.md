# 2026-11-29: Review of Codex's furniture joins and wall fixes (PR #333) in DOSBox

**Under test.** `codex/ravager-cosmos-review` at 5d2e90e5 through the Loader, `RAV_SKIP=figures` as the stock
control. Save `ravager-roost`, `ravjump.py`, the look on Reyhan, then the camera written per spot
([the run](files/2026-11-28-ravager-furniture-region.sh)), window 640x480. Looks only, nothing saved. Before
it: CI green, and `test_start_files.py` on both real games passed (also after merging `obsidian-edition` in).

## Seen (each picture: stock left, mod right)

1. **Tyr (0x32, 42 22)**, spots (575,1140) blue stall, (480,580) cloth stall, (636,190) banquet table,
   (630,770) orange stall, (670,950) yellow stall, (230,1080) barrel stack, (407,110) red bed. Every canopy
   meets its posts and front, the table's hem is whole, the barrel rims are joined, and the bed's headboard
   overlaps the wall trim as in stock: [Tyr](img/2026-11-29-furniture-joins-review/tyr-cmp.png).
2. **Tyr drawers 2825** at (515,78), (687,334), (967,877), (1691,79): all four back onto the wall (closed
   pose only). **Tyr pile 9268 at (1889,1128)**, the 82% drawing (3975): the jar neck and the sacks' tops show
   over the low wall, smaller than stock but not hidden: [drawers and piles](img/2026-11-29-furniture-joins-review/tyr2-cmp.png),
   [pile zoom](img/2026-11-29-furniture-joins-review/pile-zoom.png).
3. **Alliance HQ (0x33, 45 52)**: the jars and sacks at (129,1276) stand clear above the wall (the old mod hid
   them); the ruined green bed at (1680,1089) touches the wall with its pillows. A floor mark the stock bed
   covered now shows below it: painted in the map, harmless:
   [Alliance](img/2026-11-29-furniture-joins-review/ally-cmp.png), [bed zoom](img/2026-11-29-furniture-joins-review/ally-bed-zoom.png).
4. **Under Tyr (0x45, 97 72)**, pile at (1517,1105): above the wall, like stock:
   [Under Tyr](img/2026-11-29-furniture-joins-review/ut-cmp.png).

The scripted states (Mosaic potion and tapestry, the Cosmos offerings, Snaggle's bed, Utella's loom) were
checked on Codex's own captures in `reports/ravager-furniture/`, not replayed.

**Water.** None seen in these rooms.

**Setting up.** This container had no `dosbox`, `xdotool` or `innoextract`: `apt-get install` them first, then
`setup_game.sh` and `setup_ravager.sh` (both stop at "innoextract: not found" without it).
