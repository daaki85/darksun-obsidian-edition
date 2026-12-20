# Grey Isles Act 1 for Shattered Lands

The path starts at the east edge of the Elven Slavers (20). It crosses
the Far Sands (19) to the Cliff (1) and ends at the cave-in inside the
Collapsed Tunnel (22). The route is reversible.

Keep the maps, stock doorway and both conversation additions together
in this staging directory. It is outside the Loader's active layout
search path and excluded from release packages. Use a disposable game
and a separate save made before visiting these areas.

See [Testing the Grey Isles](../../../DEVELOPMENT-AREAS.md#testing-the-grey-isles).

From the mod directory, check a disposable build with
`python grey-isles/areas/sl/trial.py "C:/Games/Shattered Lands"`.
For play, copy the three JSON files together as described in the guide.

* Ask Laussa about the old tunnel or ask the sage about its lights.
  Both additions and the doorway belong to `far-sands.json`.
* Cross the open east edge of the Elven Slavers at column 126, rows
  28 through 46. Follow the stones east. Use row 50 through both passes.
* The Cliff keeps slot 1's shore music. Four floaters hunt there after
  dusk. The first night crossing of columns 48 through 68 starts the
  encounter. Defeating them clears the route for this save.
* In the tunnel, look beside the lamps at (58,49) and talk to the Old
  Watcher. Read the sign at column 75. Walk west to return to the pens.

The sky follows the clock on the first two maps. In the tunnel the roof
keeps out the sky tint and the psionic lamps cast blue light at night.
For the encounters and tabletop differences see the
[creature ledger](../../../../reports/grey-isles-stats/README.md#act-1-on-the-sl-shore).
