# 2026-11-29: the docs pictures round seven left, and the sequel's bracers played

The coordinator's ask from the docs review's round seven: retake `view-character.png`, `kalzith.png`,
`kalzith-body.png`, `dicelog-readable.png`, `squares-in-reach.png`, `semyon-escape.png` and
`ravager-shop-panel.png`, and play the What's New lines for #404 and #407 (the bracers), written from the code.
All in DOSBox with the Loader's patched game (the mod at `obsidian-edition` of that evening).

## The pictures

- **`view-character.png`**: Cilla's View Character screen, the EXP line now `EXP: 87230 (90000 Pr)` with the space
  #401 gave it (a crop 180x128 at 133,34 of the shot, doubled). FEATURES quotes that line.
- **`kalzith.png`, `kalzith-body.png`**: a new stocking of Kalzith (his STOCKED flag 763 cleared in memory in
  `selling-junk-user`, never saved): his shop holds the Bracers of Defense AC 8 at 6000 beside the cloak (24),
  the Ashen Robe (6000), the staff (1) and two scrolls at 9000; his body (killed with the recipe's attack
  pointer, camera 1320,752, the sword at 262,126) gives a Scroll, the bracers, the Quarterstaff, the Ashen Robe
  and the Cloak. PEOPLE's two captions name them.
- **`squares-in-reach.png`**: the fountain fight (`fountain-user`), Seneca's move, the Arena Guard chosen with
  Tab, R pressed (the squares shown), camera 880,1368.
- **`dicelog-readable.png`**: the Loader's window on a second display (Xvfb `:56` at 1700x900, the window started
  with `view --pid` on the game's DOSBox; `:55` kept for the game at 320x240), so no window moves or Reconnect.
  `fountain-user`, every foe Paralyzed, `passuntil.sh 3`; hidden and unheard on the third load. **The Templar's
  hold taken off before the first Tab** (`addeffect.py del 25 34`): a held target's Tab line says "hits whatever
  the roll (Paralyzed)", not the chances. Then Tab: `Templar (41 HP), Bone Hayneedle +1 needs 7+ (70%) a
  backstab; Metal Shadowseeker +1 needs 11+ (50%); Leather Sling needs 7+ (70%) unseen`, Enter: the backstab for
  13, the poison saved, two misses, the Templar's swing back. The removal writes "Paralyzed ends on Templar"
  in the log; that one line was cut out of both halves of the picture. README's caption says what it shows now.
- **`ravager-shop-panel.png`**: Shattered Lands' half from the new `kalzith.png` shop (game x 228 on, 92 wide,
  tripled: the old half's place, matched by pixels), the sequel's from Notaku's shop in `ravager-after-ambush`
  (the round-seven route: y 1224, x 296, y 936; the eye on him at game 160,14; the Look box's first button at
  181,65; keys 3 1 3 2): his items now show the swapped icons (the purple scroll, the orange and green stones).
  552 by 600 with a 4-pixel black line between; the old halves were 286 wide.
- **`semyon-escape.png`**: not retaken. The three runners in it are Scar's gladiators, not the party (as the
  2026-11-27 retake log says), so the outfits don't touch it.

## The sequel's bracers, played

Test edits, never saved: an item of Ar'Anda's made type 110 with the pair's object, price and plus
(`logs/files/2026-11-29-ravager-bracers-make.py`'s fields with the object, price and plus as arguments), its slot
byte written straight (0 the arm slot, 14 and up the pack), her leather (item 0) moved to the pack the same way,
then another portrait and back, twice, for the inventory panel's AC (`ravdice.py` attached).

`ravager-roost`, Ar'Anda (DEX 21), leather in the pack: **bare AC 4; the plain pair (plus 1) 3; the AC 8 pair
(plus 2) 2; the AC 4 pair (plus 6) -2; the AC 2 pair (plus 8) -4**, each its AC less her 6 from DEX and the rest.
With her leather back on and the AC 2 pair still worn: **4, the leather's AC alone** (the bracers count for
nothing over armour). So What's New's AC 9, 8, 4 and 2, and "only with no armour", hold as played; the prices
(3,000 an AC point) are the built OBJEX2's, read in the earlier log (logs/2026-11-29-leather-bracers.md).

An oddity not chased: in `ravager-after-ambush` the same steps read one less each time (bare 3, the plain pair
3, the AC 8 pair 2) and her AC went 3 to 2 when her +1 Longsword was moved to the pack with nothing on her arms.
Something on her there (a weapon's or an effect's AC) stands in; the steps between the pairs are the same.
`ravager-roost` was also mid-fight by the end (the party hurt and Terrannus dead after a few minutes in the
inventory), and its last reading lagged (bracers taken off, still -4): read each pair right after its edit.

## Water

No new area reached.
