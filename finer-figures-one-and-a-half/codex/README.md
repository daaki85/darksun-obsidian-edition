# Half-giant and Fighter at 1.5× detail

[Watch the six walks](walks.gif) at 6 fps, or open the [half-giant](half-giant-sheet.png) and [Fighter](fighter-sheet.png) sheets at 100%. Each pair shows today's figure on the left and the trial on the right. The small views on the sheets are at player size. The GIF is twice that size and keeps the original stride offsets.

I drew directly on the new grids in rows of symbols, one per pixel, using the original palette. I reused the head and torso for each direction at whole-pixel offsets, then drew the limbs, clothing and grips for each pose. I used the original silhouettes as stencils to trim stray dots and extend neighboring colors into gaps. After looping the walks beside the originals, I tightened the half-giant's grip, lightened his boots and adjusted highlights on the Fighter's shoulders and belt.

The half-giant still looks a little dark from behind, especially in `walk-10`. At player size the Fighter's fingers are hard to pick out against the kilt in `walk-04`.

## Output from `python3 check.py codex`

```text
half-giant
  walk-00 outline overlap  94 in 100, edges off by (left, top, right, bottom) [0, 0, -1, 1], average color [101, 45, 30] today [105, 48, 33], half-clear dots 0
  walk-01 outline overlap  93 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 1], average color [90, 40, 25] today [91, 42, 26], half-clear dots 0
  walk-02 outline overlap  93 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 0], average color [113, 51, 32] today [115, 52, 33], half-clear dots 0
  walk-03 outline overlap  95 in 100, edges off by (left, top, right, bottom) [-1, 0, -1, 0], average color [103, 47, 31] today [106, 49, 33], half-clear dots 0
  walk-04 outline overlap  95 in 100, edges off by (left, top, right, bottom) [0, 1, 1, 1], average color [100, 44, 28] today [104, 46, 29], half-clear dots 0
  walk-05 outline overlap  96 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 0], average color [102, 46, 30] today [105, 48, 31], half-clear dots 0
  walk-06 outline overlap  94 in 100, edges off by (left, top, right, bottom) [-1, 1, 0, 1], average color [102, 46, 30] today [107, 49, 33], half-clear dots 0
  walk-07 outline overlap  94 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 0], average color [92, 42, 26] today [94, 43, 28], half-clear dots 0
  walk-08 outline overlap  94 in 100, edges off by (left, top, right, bottom) [0, 1, 0, 0], average color [94, 42, 27] today [98, 44, 28], half-clear dots 0
  walk-09 outline overlap  94 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 0], average color [89, 41, 26] today [92, 42, 27], half-clear dots 0
  walk-10 outline overlap  94 in 100, edges off by (left, top, right, bottom) [0, 0, 1, 1], average color [91, 41, 25] today [98, 44, 28], half-clear dots 0
  walk-11 outline overlap  94 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 0], average color [109, 48, 29] today [115, 53, 33], half-clear dots 0
  walk-12 outline overlap  92 in 100, edges off by (left, top, right, bottom) [1, 1, 1, 1], average color [110, 49, 27] today [115, 52, 31], half-clear dots 0
  walk-13 outline overlap  93 in 100, edges off by (left, top, right, bottom) [-1, 0, 1, 0], average color [113, 51, 30] today [115, 53, 32], half-clear dots 0
  walk-14 outline overlap  94 in 100, edges off by (left, top, right, bottom) [-1, 1, 1, 1], average color [111, 50, 32] today [114, 53, 35], half-clear dots 0
fighter
  walk-00 outline overlap  93 in 100, edges off by (left, top, right, bottom) [-1, 0, 1, 1], average color [94, 51, 41] today [96, 54, 44], half-clear dots 0
  walk-01 outline overlap  91 in 100, edges off by (left, top, right, bottom) [0, 0, 1, 1], average color [80, 48, 39] today [78, 48, 40], half-clear dots 0
  walk-02 outline overlap  92 in 100, edges off by (left, top, right, bottom) [0, 0, -1, 0], average color [84, 47, 39] today [87, 50, 42], half-clear dots 0
  walk-03 outline overlap  94 in 100, edges off by (left, top, right, bottom) [-1, 0, -1, 0], average color [95, 53, 43] today [95, 54, 44], half-clear dots 0
  walk-04 outline overlap  92 in 100, edges off by (left, top, right, bottom) [0, 1, -1, 1], average color [98, 56, 46] today [94, 54, 44], half-clear dots 0
  walk-05 outline overlap  92 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 1], average color [98, 56, 46] today [95, 55, 45], half-clear dots 0
  walk-06 outline overlap  90 in 100, edges off by (left, top, right, bottom) [-1, 1, -1, 1], average color [97, 56, 46] today [91, 53, 43], half-clear dots 0
  walk-07 outline overlap  93 in 100, edges off by (left, top, right, bottom) [1, 0, 1, 0], average color [74, 47, 38] today [75, 49, 40], half-clear dots 0
  walk-08 outline overlap  94 in 100, edges off by (left, top, right, bottom) [-1, 1, 0, 1], average color [73, 46, 39] today [75, 48, 41], half-clear dots 0
  walk-09 outline overlap  93 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 0], average color [77, 49, 41] today [77, 50, 41], half-clear dots 0
  walk-10 outline overlap  93 in 100, edges off by (left, top, right, bottom) [0, 0, 1, 0], average color [76, 48, 40] today [76, 49, 42], half-clear dots 0
  walk-11 outline overlap  93 in 100, edges off by (left, top, right, bottom) [-1, 0, 0, 0], average color [88, 52, 45] today [89, 54, 46], half-clear dots 0
  walk-12 outline overlap  91 in 100, edges off by (left, top, right, bottom) [-1, 1, -1, 0], average color [95, 56, 49] today [98, 57, 49], half-clear dots 0
  walk-13 outline overlap  93 in 100, edges off by (left, top, right, bottom) [0, 0, 0, 0], average color [99, 58, 50] today [103, 59, 51], half-clear dots 0
  walk-14 outline overlap  91 in 100, edges off by (left, top, right, bottom) [1, 1, 1, 0], average color [85, 52, 44] today [87, 51, 44], half-clear dots 0
```
