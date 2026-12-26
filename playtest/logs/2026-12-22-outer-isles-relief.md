# 2026-12-22: the outer isles' maps with raised walls

Areas 12, 21, 25 and 37 as reworked on `claude/outer-isles-relief`, looked at in Shattered Lands.
Pictures: the pull request's.

- Build: the branch on `obsidian-edition` with #1258 and #1260-#1264. Save `pens-after-arena`,
  DOSBox at 320x240. The four staged layouts copied into `areas/sl/` for the play, removed after.
- `startat.py` put the party on 12 (64,24) and (37,41), 21 (18,13), (107,78), (119,47) and
  (119,63), 25 (61,79), (57,25), (88,61) and (63,50), 37 (65,37) and (50,24). Each arrived.
- Walls, wall shade, rock faces and stock scenery drew as in the editor's picture.
- **Switchable scenery stood out of place**, on the earlier maps too: the ruins' door stood on its
  own stairs, the tomb and the halfling bloom to the right and below. The game takes a scripted
  object's anchor from its SCMD step, where the Isles' own script held 0. Fixed in
  `islesart.toggle_script`; the door, bloom, device stand, mirror and bramble gate then stood where
  the editor shows them. The tomb was mostly off the top of the picture.
- Seen once each, from arrival squares. No walk through, no Use of the scenery, no fight. Not run on
  DOSBox-X or the recompiled program.
- Water: a spring at 25 (63,49) and a trough at 37 (32,48), both scenery without a script yet.
