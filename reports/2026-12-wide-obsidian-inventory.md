# Inventory and item-box boards for Daaki

These four 1920×1080 boards use the modded equipment screen. The left board is a DOSBox capture, including the light slot, pack, purse and action buttons. The right board uses the player's window art and lettering. The damage examples below reproduce the particular equipped character or inspected item in the linked captures. The inventory and item box await Daaki's design decision.

| Shattered Lands | Wake of the Ravager |
|---|---|
| ![Gerakis, equipment, lantern square, attributes and damage](../playtest/reviews/wide-screens/game-style-sl-inventory.png) | ![Thy’rokh, equipment, lantern square, attributes and damage](../playtest/reviews/wide-screens/game-style-rav-inventory.png) |
| ![Kreenfang with its framed icon, two damage dice and INFO](../playtest/reviews/wide-screens/game-style-sl-item.png) | ![Bone +1 Gythka with its framed icon, two damage dice and INFO](../playtest/reviews/wide-screens/game-style-rav-item.png) |

## What the inventory must preserve

| What a player sees | Where it belongs and how to obtain it | Mod capture or playtest |
|---|---|---|
| The lantern has its own square at (57,141). A belt still fits. Torches occupy a hand and the Eternal Coin uses the neck. | Keep the guest equipment rectangle and its drag targets intact, including an empty lantern recess. Keep DROP, SPLIT, the purse, actor selection and the pack live. | [Gerakis](../playtest/reviews/wide-screens/dosbox-shattered-lands-1x.png) · [Thy’rokh](../playtest/reviews/wide-screens/dosbox-ravager-1x.png) |
| Age, class outfit, body art and equipment overlays, with an individual painting for each supported race/class combination. Ravager uses the local palette and can use the SL interface. | Keep the original actor, equipment slots and party column together. Preserve the animated icon frames. | [SL paintings](../playtest/logs/img/2026-11-27-human-inventory.png) · [Ravager paintings](../playtest/logs/img/2026-11-27-ravager-inventory-portraits.png) |
| Base THAC0, five saving throws, six abilities, AC, PSI, age when enabled, DEX reaction and defense adjustments. Thieves get PICK, LOCK, TRAP, SLNT, HIDE and CLMB. Rangers get the last two stealth skills, SLNT and HIDE. | Give the helper's visible rows their own space. Only render supplied runs. When PSI is absent, start the row with AC. The optional DEX adjustment can follow AC. | [SL thief](../obsidian-edition/docs/inventory.png) · [SL ranger](../obsidian-edition/docs/inventory-ranger.png) · [Ravager thief](../playtest/logs/img/2026-11-29-ravager-thief-column.png) |
| Full weapon name, melee or missile damage and attacks per round, hand-specific damage, alternate damage in parentheses and per-weapon THAC0 when supplied. | Pair each helper weapon label with its final damage run. Preserve punctuation, multipliers and off-hand order. SL's capture has a sling, Gythka and Long Sword. Ravager has a +1 Chatkcha and +1 Gythka. Use another line for an alternate attack. | [SL default party](../obsidian-edition/docs/default-party-gerakis.png) · [SL and Ravager original inventory screens](../playtest/reviews/wide-screens/dosbox-ravager-1x.png) |
| Kit names, specializations and active effects have their own context. | Show lines emitted for the current window. Keep the Effects screen reachable. Neither kit eligibility nor an inferred encumbrance statistic belongs on every character's card. | [Ravager Effects and specialization](../playtest/logs/img/2026-11-25-ravager-effects-specs.png) · [both games’ feature descriptions](../obsidian-edition/FEATURES.md#thac0-saves-and-thief-skills) |
| The armed pickpocket pointer shows a purse over a person in talk mode. The inventory purse remains a control. “Squares in reach” toggles the movement crosses in combat. | Carry guest cursor state through opening and closing the inventory. Keep the lantern recess visible for either R setting. | [SL purse](../playtest/logs/img/2026-12-01-purse-pointer-sl.png) · [Ravager purse](../playtest/logs/img/2026-12-01-purse-pointer-rav.png) · [combat squares in DOSBox](../playtest/logs/2026-11-29-squares-hidden-default.md) |
| I toggles inventory, U switches to USE. T and Shift+T act on an open body or chest. S sells ordinary gear in a shop. Messages and the dice log have separate lifetimes. | Send keys and focus to the active guest window. Let the helper hide the dice panel during a modal screen and reveal it on return. Keep the message strip below the figure, including the seller's result. | [Shop sale](../playtest/logs/img/2026-11-25-ravager-sell-s.png) · [key and panel behaviour](../obsidian-edition/FEATURES.md) |

## What the open item must preserve

| Output from the mod | Wide placement | Mod capture or playtest |
|---|---|---|
| Small framed item picture, value, material, handedness, identification-sensitive name, enchantment and the item's active shimmer. | Use the live picture and displayed name from the open item, including inside a shop. Reserve the top of the parchment for the name and price. Keep the closed pack's icon visible. | [SL lantern in a shop](../playtest/reviews/wide-screens/dosbox-sl-lantern-itembox.png) · [Ravager lantern in a pack](../playtest/reviews/wide-screens/dosbox-rav-lantern-itembox.png) · [SL glow](../playtest/logs/img/2026-11-29-glow-sl-jenna.png) · [Ravager glow](../playtest/logs/img/2026-11-29-glow-rav-1.png) |
| Small/large target dice, material hit penalty, magical hit modifiers and armor bonuses. | One full damage line and a separate hit or AC line when present. Read the completed helper damage string immediately before BOX_FIT shortens the last row to clear INFO. BOX_PICS supplies the smaller art in both games. | [DOSBox captures and formatter traces for both games](../playtest/logs/2026-11-29-item-box-dice.md) · [hit penalty](../obsidian-edition/docs/hit-line-box.png) · [Ravager helm](../playtest/logs/img/2026-11-21-ravager-helm-box.png) |
| Charges, spell power or scroll icon, thief-skill changes on a wearable, item-specific restrictions and usable characters. | Keep the native spell button and INFO action. Give charges a row separate from damage. Preserve INFO_HEAD’s actual heading. Spell arrows can produce SPELLARCHERS: / Cermak or SPELLARCHERS: / NO ONE. Use the actual eligibility and INFO text for the item and party. A scroll result uses the message area in SL and a timed native message box in Ravager. | [Spellarcher eligible](../playtest/logs/img/2026-11-18-spellarchers-heading-cermak.png) · [Nobody eligible](../playtest/logs/img/2026-11-18-spellarchers-heading-no-one.png) · [Charged wand](../obsidian-edition/docs/wand-charges.png) · [Ravager charge trace](../playtest/logs/2026-11-20-ravager-item-box.md) · [Ravager scroll result](../playtest/logs/img/2026-11-25-ravager-scroll-learn.png) |
| Named-item details, weapon type, kit-specific use and item powers may differ even with similar inventory pictures. | Dock the selected item's INFO beside the pack or merchant. Let the game's emitted text determine the rows and leave space for long names. Keep the price, sale target and modal dismissal distinct. | [SL Dragonsbane](../playtest/logs/img/2026-11-27-sl-dragonsbane-box.png) · [Ravager Dragonsbane](../playtest/logs/img/2026-11-27-ravager-box-large-dragonsbane.png) · [Ravager bracers](../playtest/logs/img/2026-11-29-ravager-bracers-box.png) |

The inventory producer is DSCLOG's PROBE_DAM_LINE and PROBE_MISSILE_LINE, with the matching DAM_LINE and missile handler in DSCLOG2. The item-box producer is SIZE_PRE at SL 72A8Ah and Ravager 7B1B2h. The material or charges line comes from the item-box hook at SL 8C1A1h and Ravager 9A4FEh. Capture final helper output while drawing the active guest window. A resource name lookup can disclose an unidentified item and a stock damage formatter can lose the mod's multiplier. [SL helper](../obsidian-edition/dos/dsclog.asm) · [Ravager helper](../obsidian-edition/dos/dsclog2.asm)

The captures linked here are from earlier mod playtests. The boards illustrate equipped weapons and an identified weapon box. A paired unidentified-item capture and a per-game capture for every conditional INFO line are still outstanding.

## A character with no PSI

In the Fire Fields test party I temporarily set current and maximum PSP to zero and opened K’ratchek’s inventory in DOSBox. The native panel printed PSI 0/0 and AC 9. The proposed host row omits the empty PSI field and its separator. The scratch run restored all eight PSP words after the capture. [DOSBox inventory](../playtest/reviews/wide-screens/dosbox-sl-zero-psi.png)

![Proposed compact row with AC alone](../playtest/reviews/wide-screens/sl-ac-row.png)

### Two other states of the docked parchment

| Shattered Lands, Cermak inspects wooden Chill Arrows | Ravager, Thy’rokh inspects bracers |
|---|---|
| ![The INFO parchment lists Cermak under SPELLARCHERS](../playtest/reviews/wide-screens/sl-conditional-item.png) | ![The open item prints the bracers’ name, small image, price and AC bonus](../playtest/reviews/wide-screens/rav-conditional-item.png) |

These details come from the [Chill Arrows INFO capture](../playtest/logs/img/2026-11-18-spellarchers-heading-cermak.png) and [bracers capture](../playtest/logs/img/2026-11-29-ravager-bracers-box.png). The same INFO action can instead produce NO ONE. An enchanted weapon, armor and ammunition each use different rows.
