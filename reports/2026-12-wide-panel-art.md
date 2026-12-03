# Wide panels in the games’ own artwork

**Four 1920×1080 boards for Daaki’s art decision.** The earlier census and font boards establish panel locations and available space. These four show the proposed finish. Each uses option (a), compositing artwork from the player’s own installation. The runtime would read that game’s resources and active palette. These are review images assembled from local resources and play captures.

### Inventory · Shattered Lands

![Gerakis, his equipment and pack, attributes and three complete weapon lines on grey stone](../playtest/reviews/wide-screens/game-style-inventory.png)

Gerakis’s equipment, pack, DROP, SPLIT and purse keep their guest artwork. The attributes and weapon rows sit on the inventory’s grey stone, using BMP 13001. Cut the corners at native pixel size and extend the middle. Use the carved button letterforms for the two headings. Yellow names and white values use FONT 100. Each equipped weapon has its own line, including Gerakis’s Gythka and Long Sword. The board preserves the multiplier symbol the formatter actually emitted.

### Item box and INFO · Wake of the Ravager

![Ar’Anda’s pack with an Obsidian Dagger, damage, price and eligible party members on the item parchment](../playtest/reviews/wide-screens/game-style-item.png)

Extend the actual burnt-edge parchment from BMP 15001. Keep the bends and corners, extend the paper between them, and use the item’s own icon and INFO button. This board shows the dagger with INFO expanded. Its damage, price and eligible names come from the game. Use the dark ink from the native box on light paper. Other items can use the same space for their hit bonus or charges when the helper supplies them.

### Conversation · Wake of the Ravager

![Uhubito's framed portrait, speech and five replies with the Tyr street visible between the stone windows](../playtest/reviews/wide-screens/game-style-conversation.png)

Keep the original framed portrait. The two text surfaces use the grey dialogue slab, BMP 12003 in Ravager and BMP 3007 in Shattered Lands. Crop the transparent part of each resource before extending its face. Yellow speech and replies use FONT 100. The reply heading sits on the lower slab and the numbers stay with their choices. The space between the windows shows the scene.

### Character creation · Shattered Lands

![Seneca with Warden selected and a matching parchment describing the Grove Warden beside the creation board](../playtest/reviews/wide-screens/game-style-creation.png)

Use creation parchment BMP 20086 for the side panel. Keep the outlines of its irregular corners and extend its paper field. The headings use the same carved letter shapes as the class and kit selectors. The panel uses dark ink like the creation board. The left side shows Seneca’s actual WARDEN selection from the two-game kit sweep. The right side draws the Grove Warden’s existing manual text. The cost and selection-source proposal remain in the [creation report](2026-12-creation-information.md).

### Implementation boundary

The layout owns panel bounds, draw order, guest rectangles, the active choice and input focus. The paint routine receives those rectangles and text runs and reads the current game’s window images, bitmap font and palette. Changing a frame, border or text colour must leave hit testing untouched. The player’s runtime cache holds the decoded surfaces. The PNGs in this review directory are the only new visual artifacts for these four boards.

The previous smooth and plain-pixel comparisons are historical layout studies. The lettering selected for this proposal is the player’s game font with carved headings from its buttons. Daaki’s approval of these four boards comes before further panel implementation.
