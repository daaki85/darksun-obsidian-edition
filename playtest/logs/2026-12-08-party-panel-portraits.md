# 2026-12-08: the Loader's Characters cards show the class paintings

**Under test**: branch `claude/party-panel-portraits`. The Characters tab's cards drew the game's stock
creation-screen figure (RESOURCE.GFF BMP 20000-20013) by race and sex; they now draw the inventory's
picture for the race, sex and classes (`inventoryart.figure_rows`, keyed as the helpers' INV_FIGURE).

**Shattered Lands**: `sh loadsave.sh pens-after-arena`, then `python3.12 -m dsloader view` (apt's
`python3-tk`) on the same display: it attaches to the running DOSBox by itself and fills the cards.
Window moved to 0,0 and sized 1440x900 (`xdotool windowmove/windowsize`), the sash between the panels
dragged from x 610 to 1250 (`mousedown`, two moves, `mouseup`). Gerakis (Gladiator), K'Ratchek
(Fighter/Druid/Psionicist), Cermak and Cilla all show their paintings:
[picture](files/2026-12-08-party-panel-sl.png).

**Wake of the Ravager**: the SL DOSBox and its dice log killed by pid, `sh ravload.sh ravager-roost`,
the window the same way: Ar'Anda, Terrannus, Thy'rokh and Gerakis show the paintings (the user's
screenshot had the stock figures): [picture](files/2026-12-08-party-panel-ravager.png). The cards use
Shattered Lands' figures and palette in both games, as before.

The window copies the loaded save into Named saves (its status line says so): harmless in the work folder.
