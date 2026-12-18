# Grey Isles content isolation

This was a Loader build check using the installed games and temporary
output folders. It involved no DOSBox play or edits to saves. There
were no Act 1 maps or conversations in this checkout.

## Repeating with campaign layouts

With the Loader closed, use a private checkout. From `obsidian-edition/`
move any existing `areas/sl/` out of the way. Copy
`grey-isles/areas/sl/` to `areas/sl/` so its JSON files sit directly
inside the active directory. Launch SL on a disposable pre-visit save.
Close the game and Loader, remove only the test copy of `areas/sl/`,
restore the original directory and relaunch. Return to a pre-test save.
See [the developer guide](../../obsidian-edition/DEVELOPMENT-AREAS.md#testing-the-grey-isles).

## Results

I used the existing desert example in a temporary staging tree, changing
the doorway origin to 20. I reused one temporary DOS directory so stale
overrides from the active build would be visible on the third start.

| Layout location | Area 1 override | Area 20 MAS bytes | SL area marker |
| --- | --- | ---: | --- |
| Staged only | absent | 602 | absent |
| Copied into active folder | present | 617 | present |
| Active copy removed | absent | 602 | absent |

All 1,094 chunks in the restored GPLDATA.GFF matched the first build,
including talks. In both games the real-file startup checks compare
all GFF copies immediately before and after the area installer runs
with an empty active folder. This preserves ordinary mod changes while
checking for additional regions, doorway scripts or talk changes.
