# 2.22.0 rehearsal, DOSBox half (2026-12-25)

Build under test: the mod release draft db3b17127 (branch claude/release-2-21-8), zipped as release.yml does
(40.3 MB with DOSBox-X), unzipped to /tmp/rehp/root/obsidian-edition and played from there with the kit of the
same commit beside it (/tmp/rehp/root/playtest). Helpers DSCLOG 675060cf, DSCLOG2 3bda9151. DOSBox 0.74 (kit).

## Shattered Lands (save pens-after-arena)

- Window 320x240. buildcheck: "NOT THE BUILD (3)", the three the guide expects with the Isles' and Draj's maps (types,
  names) and label_put's lone DIFFERS. Dice log restarted under python3.12 for the pages (Tk).
- **Game menu**: Tab opens it (PARTY / WORLD / GAME). Every button clicked: Character, Inventory, Spells (USE), Effects
  open their screens; Center and Return close the menu; Gather toggles the party gathered / shown and leaves the menu
  open; Journal, Calendar, World map (both pages, DRAJ and TABLELANDS) and Keys open their pages, DONE closes; Log turns
  the combat log off and on; Area map opens the overhead map; Saves opens LOAD/SAVE GAME, Escape back to the menu;
  Options opens the volume window; Exit opens EXIT: SAVE GAME?, CANCEL back to the menu; Walk, Look, Attack set the
  pointer. Shots sl-01 to sl-20.
- Journal on this copy: "No quests yet." and "No talks written down yet.": a fresh unzip has no journal history.
- **Saving and loading**: F5 wrote "Quick - 15 Macro, 08:24"; Saves > LOAD > QUICK > LOAD loaded it (08:24, the party as saved).
- **FAULT? F9's LOAD window is drawn under the docked combat log**: the panel stays over the window's lower right (PAGE 3,
  PAGE 4, QUICK hidden), with the log turned on from the menu and with L. The same window from Saves > LOAD has the panel
  put away. Shots sl-22-f9.png. (The docs' F9 picture, Wake's, has no panel.)
- **ADD list**: in-game VIEW CHARACTER's right-click menu is EDIT NAME / DROP / CANCEL (no ADD): the ADD list is on the
  creation menu's VIEW CHARACTER. (Played below.)
- **Far Sands packs** (autosave and quick saves off first; fights with fightout.sh's hp.py 1, a memory edit: nothing saved
  after). `startat.py far-sands` again and again never rolled a new visit: the same five soldier kanks every time. Walking
  out the real east exit to the Cliff and back (Right keys from the landing, then Left keys) rolls it.
  - **By day** (18 Macro, 08:38): two dune reapers stood together at one place (1240-1256, 1256-1272). Walking towards them
    started the fight. The menu opened in the fight (USE at 20,15, then the shield at 236,171) and **Calendar** showed 18 Macro
    in the fight; DONE back to the fight. Fought out in 3 rounds, 2 kills. Shots sl-26 to sl-29.
  - **By night** (third night tried, 35%): eight sand howlers in a 3 x 3 knot at (1512-1544, 408-440). They ran at the party
    from far off and the fight began; 8 kills in 3 rounds, K'ratchek reached Psionicist 3 (the power pick, EXIT). Shots sl-30, sl-31.
  - Water: none seen on the Far Sands between the east landing and the two pack places.

## Older save (kraxis, made 2026-12-18 before 2.21.7; no save marked 2.21.7 exists)

loadsave.sh kraxis: loaded in area 0x7 (15 Macro 08:22). Tab opened the menu (sl-36-kraxis-menu.png), World map
opened THE LANDS OF DRAJ with Red Sands marked (sl-37-kraxis-worldmap.png), DONE closed it. PASS.

## ADD list card (Shattered Lands)

start.sh, title clicked past, CREATE CHARACTERS (165,92): VIEW CHARACTER with four empty slots. Right-click slot 1
(64,52): INACTIVE CHARACTER / NEW / ADD / CANCEL (sl-38). ADD (112,66): the ADD list, Garn's card beside it (sl-39).
Garn clicked (sl-40: Male Human Fighter 3, HP 27/27), then Aticus (sl-41: STR 19, HP 31/31, the card changed), then
Seneca (sl-42: Female Human Fighter 3, her own picture, HP 36/36). ADD put Seneca in slot 1 (sl-43). PASS.

## Wake of the Ravager (continued after a break; same DOSBox, then a new game)

- **Saving and loading**: F5 wrote "Quick - 15 Octavus, 08:05" (the QUICK page, slot 1; SAVQ01.SAV written). F9
  opened LOAD on the QUICK page with the quick save chosen, and **no combat log panel over it** (rav-31-f9.png),
  though the log was docked on the map. Return loaded it (rav-32-loaded.png). PASS.
- **ADD list card**: Tab > Saves > RESTART to the title menu, CREATE CHARACTERS (160,92), slot 1 right-clicked
  (70,56), ADD (115,70): the list (Clk'whrr, Meggyn, Zontorra, Borzak) with Clk'whrr's card (Female Thri-kreen
  Druid 6 / Psionic 6, scores, HP 54/54, PSI 121/121; rav-34-add-list.png). Meggyn clicked: her own card (Female Elf
  Cleric 6 / Preserver 6, HP 48/48; rav-35-add-second.png). PASS. All four added to the party (rav-36-party.png).
- **A fight with the menu**: Escape to the title, S (START GAME), Shift held to skip the intro, "Lead on!" (100,171),
  Return x4: the Tyr ambush, round 1, Borzak's turn (rav-37-fight.png). The top-left icon (20,15) opened VIEW
  CHARACTER, its menu button (236,171) the game menu in the fight (rav-38-fight-menu.png); **Calendar** opened the
  Merchants' Calendar (DOSBox: its own window, 15 Octavus, Day 230 of 375, 08:00; rav-39b-fight-calendar-page.png),
  DONE back to the fight, still round 1 (rav-40-after-calendar.png). L hid the log, `ravfight.py tabfight` fought it
  out: 5 Draxans killed, "Each party member receives 10000 experience points!" (rav-41-fight-won.png). No memory edit.
  PASS.

## F9's LOAD window under the docked combat log: is it new?

- **Wake of the Ravager (2.22.0 draft)**: no. F9 puts the panel away (above).
- **Shattered Lands, published 2.21.7** (git tag v2.21.7 in its own worktree, kit and mod of that tag, same game
  install): `sh loadsave.sh pens-after-arena`, window 320x240, the combat log docked at the lower right as it
  starts. F5 ("Quick - 15 Macro, 08:21"), then F9: the LOAD window opens with **the docked log panel drawn over its
  lower right**, hiding PAGE 3, PAGE 4, QUICK and the name line's end (v2217-sl-f9.png). The same as the 2.22.0 draft
  (sl-22-f9.png). **So the fault is older than tonight's game menu: it was already in 2.21.7.** Escape closed the window.

## End

Stopped by pid: Wake's DOSBox and dice log, the 2.21.7 DOSBox and dice log, the watchdog, and the lock holder
(reh.held removed). Nothing saved after a memory edit.

## Pictures

Shots of every step are in the project's rehearsal folder; a selection here, in
[img/2026-12-25-rehearsal-2-22-0-dosbox/](img/2026-12-25-rehearsal-2-22-0-dosbox/):

![rav-01-menu](img/2026-12-25-rehearsal-2-22-0-dosbox/rav-01-menu.png)
![rav-31-f9](img/2026-12-25-rehearsal-2-22-0-dosbox/rav-31-f9.png)
![rav-35-add-second](img/2026-12-25-rehearsal-2-22-0-dosbox/rav-35-add-second.png)
![rav-38-fight-menu](img/2026-12-25-rehearsal-2-22-0-dosbox/rav-38-fight-menu.png)
![rav-41-fight-won](img/2026-12-25-rehearsal-2-22-0-dosbox/rav-41-fight-won.png)
![sl-01-menu](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-01-menu.png)
![sl-12-worldmap-page](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-12-worldmap-page.png)
![sl-13-keys-page](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-13-keys-page.png)
![sl-22-f9](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-22-f9.png)
![sl-26-reapers](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-26-reapers.png)
![sl-28-fight-calendar-page](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-28-fight-calendar-page.png)
![sl-30-howlers](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-30-howlers.png)
![sl-36-kraxis-menu](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-36-kraxis-menu.png)
![sl-41-add-second](img/2026-12-25-rehearsal-2-22-0-dosbox/sl-41-add-second.png)
![v2217-sl-f9](img/2026-12-25-rehearsal-2-22-0-dosbox/v2217-sl-f9.png)
