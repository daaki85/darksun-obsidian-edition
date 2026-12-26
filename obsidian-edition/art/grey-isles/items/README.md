# Grey Isles equipment pictures

Each game has its own one-frame inventory pictures in the Loader's BMP
chunk format. The largest dimension is 16 pixels. Use the native sizes
and centre the smaller pictures. The signet, relic, device, cure and
tally cord are quest pictures; the mysk is the relic trader's. Nothing in this folder assigns an item or a type.

Each `worn.zip` contains transparent equipment layers. For example,
`300/Warrior/grey-scale-walk.chunk` uses the same frame order and padded
canvas as `sprites.Pictures.build(300, False, {}, (), role="Warrior")`.
Composite the nontransparent pixels of frame *n* over the matching
outfit frame *n*, before other equipment. Keep the original foot point.
Use `combat` for the fighting bank. Slashes inside a class name become
hyphens. [All 291 combinations](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/grey-isles-assets/roster.md)
have walk and combat banks for these pieces, all but the javelin.

* `grey-scale` uses the metal ramp of Grey's Scale with alternating bright scales. `grey-scale-helm` is its helm.
* `floater-hide` uses warm leather and teal stitching.
* `harpoon` uses the right-hand bone polearm grip.
* `staff` uses the two-handed staff poses and weathered bone.
* `javelin` is the harpoon's shaft with a knapped obsidian point. Wake's copy is the same picture in its colours.
* `displacement-cloak`, `arachnida-cloak` and `protection-cloak-2` hang as the game's Living Cloak does: cream with a brown
  lining and blue glints, near-black silk with thin threads and a red spider, and royal blue with a gold edge.
* `smoking-mirror` is a black glass dagger with violet in the blade, `maca` a club with obsidian teeth, `fire-ring` a ring
  with a flame for its stone, and `quickness-manual` a closed green book. `tally-cord` is knotted hemp, `skimmer-key` a key.
* Draj's own: `moonlight` is a sword of black glass with one bright edge and a crescent guard, `stoneheart` the
  `golem-heart` (black stone, lit red inside) on a bone haft, `jaguar-helm` a white jaguar's head with green eyes, and
  `moonscale-chest`, `-arms` and `-legs` rows of white bone scale with dark rows between.
* `braxat-shield` is a pointed shield cut from a braxat's shell, in the figure's own colours: three plates, two bowed and broken
  seams, a dark rim, two spikes at each side and one glint at the upper left. On an arm it is the figures' round shield in those
  colours, a dark rim, lit at the upper left and one bright pixel, its seams seen only from behind, in both games, whatever its
  item's material (`areaitems.SHELLS`, `spritegear.SHELL`).
* Draj's side stories: `founders-ring` is a worn gold ring with a pale stone, `silk-robe` yellow silk with a red edge and
  `ulars-collar` a leather collar with bone claws and a spot of green.
* Codex drew these but the maca, the shield and the side stories' three; `../../item-icons` holds its drawings of older items.

The thri-kreen has no class outfit. Its two weapon banks live under
`313/Thri-kreen`. An empty layer in a particular pose leaves the figure
unchanged, for example when the game hides a melee weapon to shoot.
Only the equipment pixels ship here. The player supplies the figures.
