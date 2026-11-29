# 2026-11-29: the thri-kreen's creation picture

**Under test**: branch `claude/thri-kreen-portrait`: inventoryart.chunks gives the thri-kreen's class-less
inventory key (6D00h) its one painting, and rav_chunks keeps it rather than the stock figure. Reported: the
female thri-kreen's full-length picture switched between the stock standing figure (no class picked) and
the crouching painting (any class) in Wake of the Ravager's creation screen.

**Cause**: the creation screen asks for the inventory key of the classes picked (CREATION_PORTRAIT_FAR,
DSCLOG2's CR_FIGURE). With no class the key has no class bits; SL had no picture there and INVENTORY_LOAD
fell back to the stock figure, and the sequel was given SL's stock figure there on purpose. For every other
race the stock figure is the same body undressed; the thri-kreen's painting is a different pose.

**Wake of the Ravager** (`ravcreation.sh 0`, then 13 clicks on the portrait at 40,60): female thri-kreen
as a fighter, crouching; Fighter clicked off (252,29): the same crouching picture. Before the fix the
second was the standing stock figure (the user's screenshot).

**Shattered Lands** (`start.sh`, two title clicks, 35 s, CREATE CHARACTERS 165,92, right-click 64,52,
NEW 110,57, 13 portrait clicks): the same, with a class and with none.

Tests: test_inventoryart.py and test_start_files.py on both games' real files, passed.
