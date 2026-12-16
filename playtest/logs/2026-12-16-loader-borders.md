# Loader borders and connection light, 2026-12-16

Compare the running Loader before and after the theme changes. Use private copies of the two installations and the pens-after-arena and ravager-after-ambush saves. Only the Loader window is under test.

- Loaded both saved parties in DOSBox on isolated displays. Shattered Lands reported region 0x29 outside combat. Wake of the Ravager loaded After Ambush. The games stayed open throughout the comparison.
- Stopped the Shattered Lands command-line dice log and attached the Loader to each process in turn. Both connections showed all four names. A named-save notification briefly took the place of the connection message on the first run. Reopened the Loader to capture the process line.
- Compared the default 1320×780 layout with a 2640×1560 window using Viewer.zoom(2.0). The first border pass left the name plate too close to the outer edge. Added four pixels of padding and centred the name.
- Repeated the captures with the final spacing. Both games reported a connected process and an attached dice log, and kept all four party members. The two-column pane still scrolls. Stopped the watchdog and both test games. No gameplay or save changes were needed.
- Theme, viewer, character card and startup checks passed on Linux with a display and both real installations (62 tests, 52 subtests). The light was checked through offline, building, connected, a temporary status message and detach.

[Open the captures](../../reports/loader-borders/README.md).
