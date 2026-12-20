# Grey Isles Act 1 for Shattered Lands

The path starts at the east ridge of the Elven Slavers (20). It crosses
the Far Sands (19) to the Cliff (1) and ends at the cave-in inside the
Collapsed Tunnel (22). The route is reversible.

Keep the maps, stock doorway and both conversation additions together
in this staging directory. It is outside the Loader's active layout
search path and excluded from release packages. Use a disposable game
and a separate save made before visiting these areas.

See [Testing the Grey Isles](../../../DEVELOPMENT-AREAS.md#testing-the-grey-isles).

From the mod directory, check a disposable build with
`python grey-isles/areas/sl/trial.py "C:/Games/Shattered Lands"`.
For play, copy all four JSON files together as described in the guide.

* Ask Laussa about the old tunnel or ask the sage about its lights.
  Both additions and the doorway belong to `far-sands.json`.
* Walk east from (95,40) through the cut in the ridge. Only
  `elven-pass.json` opens the ground. Cross column 126 on rows 28–46.
* In the Far Sands take the northern trail by the ruined lookout or
  the southern wash past the camp. Both lead to the ochre crossing
  at the east edge, rows 50–61. On entry there is a 35% chance of five
  pack kanks in the south. Once they appear there is no replacement pack.
  Use the crate at (34,70) for the Skimmer Key and a Hooded Lantern.
  Rest at the fire at (38,72).
* On the Cliff climb past the ruins or skirt the wreck to the south.
  Use the locker at (56,53) with the key or a thief to find Windlash.
  Slot 1 keeps its shore music. Four floaters hunt in the narrows
  (columns 64–73, rows 38–63) on the first crossing after dark.
  Defeating them clears the route for this save.
* Head north through the arch at (103,21). In the tunnel follow the
  lamp fragments past the fork, through the broken hall and down
  to the Old Watcher at (91,64). Look at him and choose the lips.
  The boat carving at (25,65) opens a question about the last crossing.
  Take the northeast passage to the sign at (109,32). The road
  beyond the fall stays closed in Act 1. Go back to the south
  threshold at (14,96), then west across both outdoor maps.

The night messages at the stones and lamps and the sign at the fall
appear once per crossing. Step off the marked ground and return to
read them again. Use a pre-campaign save when changing layouts.
A save inside an area keeps its old walk triggers.

The sky follows the clock on the first two maps. In the tunnel the roof
keeps out the sky tint and the psionic lamps cast blue light at night.
For the encounters and tabletop differences see the
[creature ledger](../../../../reports/grey-isles-stats/README.md#act-1-on-the-sl-shore).
