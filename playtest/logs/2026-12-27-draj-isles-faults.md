# 2026-12-27: faults from the Draj and Grey Isles playtests

Branch `claude/draj-isles-faults`. Shattered Lands in DOSBox, 4:3 view. Nothing here was played in Recompiled or in Wake of the Ravager.

| What | Seen |
|---|---|
| The high templar's fight (a save of the playtest's before the bowl; the party moved to the garden, hit points kept up by memory edits) | With his last Moon Priest and all the guards dead and an Insect Plague on the garden, the fight goes on to round 4 with no "Fight over" |
| The bowl turned on him | He stands with 24 of 100 hit points; all 100 before the mend |
| His death, the golem and the end of the story | Not played |
| The sick wizards, Ular Lael, the market's hungry women | Not looked at: a loaded save doesn't run a map's arrival script, which sets them |
| The Relic Trader's shop | INFO on the Manual of Quickness names all four; the Torch's box says 1$ ([picture](img/2026-12-27-shop-info-torch.png)) |
| The standing stones, Far Sands, nobody a ranger who passes the check | "The wind has blown sand over some old tracks. You can't tell what made them." ([picture](img/2026-12-27-stones.png)) |
| The standing stones, the cliff, no druid | "Bits of thin, dry skin cling to the stones. Something got caught on them." |

## Learned

- The engine fills everyone it puts down to the sheet's most (SL 6836Ch, Wake 22996h). SL's own script 41 sets fewer points afterwards at 29Dh.
- The game ends a fight as soon as nobody has a foe in sight and begins it again at Round 1 when one comes in sight. That is its own rule and stays.
- An item worth 1 gets no value line in its box: 536 of SL's stock items are, mostly scenery. The shops' torch is the stock one (type 43h), not
  the mod's (type 162), so a test of the type missed it; the name (44) fits both.
- `click.py`, `pointer.py` and `shot.sh` all count in the game's 320x200 picture: read a button's place from a shot and click just there. Times 1.2
  for the 320x240 window presses beside the lips and only shuts the Look box.
- `shot.sh` with no new capture leaves the old picture in place: remove it first, or an old screen is taken for a new one.
