# Wide panels in the games’ own artwork

**Four 1920×1080 boards for Daaki’s art decision.** The earlier census and font boards establish panel locations and available space. These four show the proposed finish. Each uses option (a), compositing artwork from the player’s own installation. The runtime would read that game’s resources and active palette. These are review images assembled from local resources and play captures.

### Inventory and item box in both games

[Four revised boards with the Obsidian additions and DOSBox comparisons](2026-12-wide-obsidian-inventory.md).

### Conversation · Wake of the Ravager

![Uhubito's framed portrait, speech and five replies with the Tyr street visible between the stone windows](../playtest/reviews/wide-screens/game-style-conversation.png)

Keep the original framed portrait. The two text surfaces use the grey dialogue slab, BMP 12003 in Ravager and BMP 3007 in Shattered Lands. Crop the transparent part of each resource before extending its face. Yellow speech and replies use FONT 100. The reply heading sits on the lower slab and the numbers stay with their choices. The space between the windows shows the scene.

### Character creation · Shattered Lands

![Seneca with Warden selected and a matching parchment describing the Grove Warden beside the creation board](../playtest/reviews/wide-screens/game-style-creation.png)

Use creation parchment BMP 20086 for the side panel. Keep the outlines of its irregular corners and extend its paper field. The headings use the same carved letter shapes as the class and kit selectors. The panel uses dark ink like the creation board. The left side shows Seneca’s actual WARDEN selection from the two-game kit sweep. The right side draws the Grove Warden’s existing manual text. The cost and selection-source proposal remain in the [creation report](2026-12-creation-information.md).

### Implementation boundary

The layout owns panel bounds, draw order, guest rectangles, the active choice and input focus. The paint routine receives those rectangles and text runs and reads the current game’s window images, bitmap font and palette. Changing a frame, border or text colour must leave hit testing untouched. The player’s runtime cache holds the decoded surfaces. The PNGs in this review directory are the only new visual artifacts for these four boards.

The previous smooth and plain-pixel comparisons are historical layout studies. The lettering selected for this proposal is the player’s game font with carved headings from its buttons. Daaki approved conversation and creation. The new inventory and item-box boards await review.

## Conversation playtest

At 1920×1080 and 2560×1440 the lower slab repeats its face at native texel size. The ten Tyr runs each began before opening the conversation. For each of the five choices the physical mouse click and matching number key produced the same next speech. [Actual 2560×1440 frame](../playtest/reviews/wide-screens/conversation-2560.png) · [All ten responses](../playtest/reviews/wide-screens/uhubito-five-choices.png)

The Shattered Lands merchant conversation also opened on the modded build. Selecting a reply advanced the dialogue and the merchant opened the guest shop. [SL conversation during the sale route](../playtest/reviews/wide-screens/sl-conversation-live.png)

The final dialogue paint anchors the stone to the guest's scroll-control strip. The upper and lower windows now reach the controls without drawing a second bevel. The two dialogue images below came from independent SDL runs. The other panels in the comparison are proposal boards displayed at both target sizes. [Edge comparisons at 1920×1080 and 2560×1440](../playtest/reviews/wide-screens/panel-edge-comparisons.png).

## Conversation headings for Daaki

Daaki chose the carved reply prompt. Both games read its text from the active guest reply feed and use capitals cut from the player’s own class-selection icons. Speech begins at the top of the slab for every speaker, including disguised characters and conversations without portraits. The census and placeholder tests cover both games. [Portrait and script census](2026-12-wide-speakers.md)


| Earlier lettering | Approved carved heading |
|---|---|
| ![Current Uhubito dialogue](../playtest/reviews/wide-screens/game-style-conversation.png) | ![Carved reply prompt, speech at the top](../playtest/reviews/wide-screens/game-style-conversation-carved.png) |

The current builds draw the prompt from each game’s reply feed. [Shattered Lands in Gedron](../playtest/reviews/wide-screens/sl-conversation-live.png) · [Ravager in Tyr](../playtest/reviews/wide-screens/rav-conversation-carved-live.png)

### Scrolling and the right corners

The native menu has up to ten 51-byte reply slots and displays five at a time. In SL the first-visible index, count and reply table are at DS:5502h, 5503h and 5537h. In Ravager they are at DS:6321h, 6322h and 6356h. The title occupies the 51 bytes immediately preceding the replies. Recompiled reads this window, trims the left padding and aligns each answer after its key label.

For a repeatable seven-row test I extended Uhubito’s five-choice menu with two existing reply strings in a disposable test build. The normal game handled scrolling, drawing, input and returning the selection. One Down moved the first-visible index from 0 to 2. Stock showed the five visible texts without a number prefix. In wide mode the approved number column shows the active keys 1–5. Key 4 in stock and a click on wide row 4 each returned script reply **6**. In another wide run key 5 returned script reply **7**. The fixture adds no dialogue or code to the shipped game. [Stock and wide after scrolling](../playtest/reviews/wide-screens/conversation-scrolled.png)

The extended stone now ends at the slab’s native right corner. Transparent texels leave the lit scene visible and the live arrow buttons stay inside the bevel. The new SL capture is from the Gedron merchant route after the corner change. [SL at 1920×1080](../playtest/reviews/wide-screens/sl-conversation-live.png) · [Ravager at 2560×1440](../playtest/reviews/wide-screens/conversation-2560.png)

### Creation in both games

Each board uses its own game’s WARDEN selection, parchment, lettering and tiled stone surround. The description wraps inside a 117-texel column, with at least 16 texels between text and the panel bounds on each side. Both panels take the class eligibility and description from the same manual entries.

| Shattered Lands | Wake of the Ravager |
|---|---|
| ![Shattered Lands Grove Warden board](../playtest/reviews/wide-screens/game-style-creation.png) | ![Ravager Grove Warden board](../playtest/reviews/wide-screens/game-style-rav-creation.png) |
