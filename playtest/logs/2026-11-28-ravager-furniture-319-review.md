# 2026-11-28: review of PR #319 (Ravager furniture: Mines 1, Jann, Cloud, Crypt), live check

**Under test.** PR #319 (`claude/ravager-giants-furniture`, Codex's work) with `obsidian-edition` merged in
(merge 86d254a6, `DSCLOG2.EXE` rebuilt from the merged `dsclog2.asm` with NASM 2.16.01: the two sides'
EXEs conflicted). The new piece of code is the Mines 1 region copy (`D:\RGN0382.GFF`, bit 256 of
`copied`) and the copy paths moved into DSCLOG2's resident tail (`mov ds, [cs:tail_seg]` before the open).

**Build.** `ravtail.py`: tail at the segment the header says, every table as built. Window 640x480 (the
grabs below are looks only, no tool read them at game coordinates).

**Save and route.** `ravload.sh ravager-roost`, then `ravjump.py REGION COL ROW` and the look on Reyhan;
the view moved by writing the camera (DS:1408h) and opening and closing USE (U, Escape). Nothing saved.

## Seen

1. **Mines 1 (0x38, 122 83).** The two-piece red bed joined. Camera (538, 66): the northern barrel stack
   (object 9966) stands joined, the upper barrel on the lower with no floor between, as Codex's
   "revised" panel: so the game opened the Loader's RGN0382.GFF through the new tail path.
   [4x](img/2026-11-28-furniture-319/mines1-barrels-4x.png)
2. **Mines 1 sickroom** (camera 1780, 500): the two empty cots have the 37 x 39 footprint of Sicky's
   occupied cot. [Grab](img/2026-11-28-furniture-319/mines1-cots.png)
3. **Veiled Alliance HQ (0x33, 6 26)**, a fresh load: the red bed's blanket continuous (the defect of the
   first #265 review is gone), the chair and pale table (2591, 2704) on the floor; the storeroom crates
   stacked. So the older region copies still open through the moved paths.
   [Grab](img/2026-11-28-furniture-319/alliance-red-bed.png)

Not replayed here (Codex's DOSBox captures in `reports/ravager-furniture/` reviewed instead): Kovar's
shackles, the Cloud jars, the Jann baskets.

**Water.** None seen in these rooms.
