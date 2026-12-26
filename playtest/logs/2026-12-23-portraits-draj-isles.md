# The new portraits of Draj and the Isles, in the game (2026-12-23)

**Under test**: branch `claude/draj-isles-portraits` (#1450): 39 portraits by Codex (#1442) and Count Kalkin's, named in the layouts.
DOSBox at 320x240, the save `pens-after-arena`, flags 138=1 264=0, a jump to each person with `talkface.sh` (new).

![Twenty-four talk windows](img/portraits-draj-isles.png)

- **Seen with their own face, and named so in the talk log**: on the Isles both pilots, a giant, the Giant Herder, the Old Gardener, a ssurran
  woman and warrior, the Salt Hauler and the maze's Salt Trader; in Draj the Weaver, Bartender, Dyer, Obsidian Smith (log only), Izel, Hungry Woman, Potter, a House
  Guard, Ydris, Count Kalkin, the Cook, a slave, a Moon Priest, the Kitchen Slave, Chimali,
  Nauhyotl, a Jaguar Warrior and a captive of the pyramid; the Serf in Teaquetzl.
- **Found and fixed**: Teaquetzl's own warrior (portrait 39) greets the party as it arrives, and the Loader learned his face as the Serf's
  ("Portrait 39 is Serf"). The layout's `speakers` keep the game's Warrior (39) and Bowyer (82) now.
- **In Dark Sun Recompiled** (its `main` at c2d203d, built with this branch's helper): Count Kalkin, a ssurran woman, the Weaver, the
  Skimmer Pilot and the Salt Hauler, each with the right face and name. `loadsave.sh` stayed at the main menu with only
  `PT_TARGET=recomp`; with `DS_WIDE=0 SDL_RENDER_DRIVER=software` too it loaded, and `talkface.sh` works there unchanged.
- **Not seen**: the young ssurrans, the Isles' House Guards, and in Draj the people who are only there at some hour or point of the story
  (the Deserter, the other captives, Tlotipec, Cocoton, the Sick Wizard, Xicotencatl, the Hired Knife, Balint, the Cloak and Fruit
  Sellers). `test_speakers.py` checks that everyone who talks has a face. Wake wasn't run.
- **Learned**: the pyramid's people are rolled again on each arrival from another map with n169=0 n170=0 (`gameflags.py`), and a
  jump inside the map finds them gone. At a map's edge the camera stops, so `talkface.sh` reads where it is. After `teleport.py` alone the look pointer is crossed out on everything; a jump by `startat.py` clears it. The lips
  are 56 pixels under the left end of the Look box's health bar, wherever the box opens. Clicks meant for a talk that never opened
  land on the party and bring up the USE screen: Escape closes it.
