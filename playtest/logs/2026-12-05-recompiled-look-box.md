# 2026-12-05: the Look box's bitten edge on Recompiled

**Under test:** Daaki's pictures of the Look box with a piece cut out of its left edge (the Trustee,
Mirlon, Scar), when the person looked at stood on the left. Save `pens-after-arena`.

- **DOSBox** (the mod's patched game): the eye on Legcrusher's right side (197,58), the box opens to
  his right; the pointer moved over the box and away: the box stays whole. Not the game's.
- **Recompiled, main at c2fafff**, wide view, window 960x540 (`SDL_RENDER_DRIVER=software`): at 5x
  (four wheel-ups), the eye at window (578,175) on Legcrusher, a click: the box opens beside him with
  a round bite out of its left edge where the eye's square stood, the map showing through; it stays
  after the pointer moves away. Seen.
- **Cause:** the window layer cuts a window out of the picture by flooding in from its rectangle
  through pixels unchanged since the last map picture, and took the pointer's pixels there as
  unchanged (`window_mask`'s 0xFFFF).
- Two tries that did nothing: clearing the pointer mark on bytes the game's pointer routine puts back
  (vga.c), and the centre's stale pass pointer mask (wide.c `world_pixel`/`compose`). Neither is the
  window layer's path.
- **Fix** (recompiled PR #98, branch `claude/look-box-edge`): the map picture notes the map's pixel
  under the pointer; inside a box such a pixel is unchanged only if it still shows that. After: the
  box whole at 5x (three runs) and at 3x.
- Seen once in three runs at 5x: a thin dark sliver of the looked-at figure beside the box (the
  game's dark outline for the one looked at differs from the map picture in the drop-shadow margin).
  Not the bite; left as it is.
- Water: nothing new (the pens' arena, as before).
