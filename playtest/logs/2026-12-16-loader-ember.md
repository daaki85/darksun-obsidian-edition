# Carved Loader theme

Compare the actual Loader on the same two live parties before and after the artwork change. Use copies of both installations with pens-after-arena and ravager-after-ambush on isolated displays.

- Loaded the Shattered Lands save in region 0x29 and the Wake of the Ravager save in Tyr. Stopped the standalone dice logger, attached the running Viewer to each game in turn and captured both four-member parties. The process IDs and dice attachment stayed visible.
- Took the first comparison at 1320×780, then used the Viewer's own zoom at 2.0 and 2640×1560. The first carved buttons covered their captions because the clam border painted last. Removed the inherited border flag and repeated the captures. Verified the labels on Play, Reconnect, Help, text scaling and the log controls.
- Selected Spells by tab name in each game and repeated both sizes. Both parties retained the two-column character pane, and the spell descriptions and controls were visible. No game window or save edits. Stopped the watchdog and both private DOSBox instances.
- Theme, Viewer, party and real-installation startup tests passed, 62 tests with 60 subtests.

[Before and after captures](../../reports/loader-ember/README.md)

## Gold end caps and banner rails

Repeated both saves on fresh copies with the new studded plates. The connected status showed process 14467 for Gerakis's party and 14692 for Ar'anda's party. The Viewer reported all four names and a live dice log on both runs. Captured the default tab and Spells at 1320×780 and again at 2640×1560 with 2× text. The previous Spells captures are alongside the new ones for comparison.

Stopped the private watchdog and both copies of DOSBox. The repeated theme, Viewer, party and real-file startup run passed 62 tests and 60 subtests.

## Shared stone header and party summaries

Repeated the two saves on fresh copies. Gerakis's party connected to process 18787 and Ar'anda's to 19068. Both showed four names and the attached dice log. Captured the default and Spells tabs at 1× and 2×. Opened the first two cards with their Show details buttons and repeated the capture at each scale. Both sheets stayed open during refresh. Stopped the watchdog and both private DOSBox sessions. Theme, Viewer, party, calendar and real-file startup checks passed with 73 tests and 60 subtests.

## Minimum window and installed title

Loaded pens-after-arena and ravager-after-ambush from fresh installation copies. Both games connected with four party names and the installed title font. The 1320 × 780 Spells views show the expanded summaries. Switching to Memory tools and resizing to 1080 × 640 left a 50-pixel rail, 551 pixels for the right notebook and 117 pixels of live record bytes in each run. The tools requested 541 pixels. Opened the first card and let the game refresh. Captured the default tab and repeated the check with enlarged text. Stopped both private DOSBox processes and the watchdog.

The first trial exposed an unstable wrap width on the Shattered Lands cards and a narrow divider after resizing. Measuring the available column independently from the label's preferred width and rechecking the sash after Tk lays out the panes fixed both in the repeated runs.

The final Linux game-files run used xvfb-run and unittest discovery with NASM 2.16.01 and both installations. All 4,417 tests passed, including the two real-file startup tests. The three minimum-width checks also passed under Xvfb at 120 DPI. Tk logged stale timer callbacks from teardown between test windows.
