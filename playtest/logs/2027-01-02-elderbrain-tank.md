# The Elder Brain's tank breaking, slowed (2027-01-02)

The save `ravager-roost` in DOSBox with the patches `scene_wait` and `tank_pictures`. The party came by a memory edit, so nothing was saved after it.

| Check | Seen |
| --- | --- |
| The scene | PASS: the glass cracks, bursts, and the brain lands on the floor, each picture up for 0.20 to 0.23 s. Then the flash to white and the game's words "You have destroyed the Elder Brain!" |

- **The way there**: set Wake's script flags 276 and 254 (the barrier is down), then `startat.py --rav 0x3A 14 45`, and the party stands by the throne with the tank above it.
- **Washed-out colors**: a party put there has the wrong palette, since the sector's script didn't run. `--run 228f2489278f008f00228f2589278f008f01` after it
  (the script's requests 36 and 37 for sector 11) sets it right.
- **The blow**: the sword pointer (DS:1440h is 4), then a click on the tank. The pace before the patch is in the [log of 2026-11-27](2026-11-27-ravager-mines-diners-and-elderbrain.md).
- No water seen.

Not played: the walk there, and the mind flayers' fight before it.
