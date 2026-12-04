# Obsidian inventory and item inspection in wide mode

**Approved by Daaki, including the twelve-slot shop shelf.** These 1920×1080 proposals keep the paper doll, pack and purse together. The character sheet has full saving-throw names and a skill column that appears for a thief or ranger. The weapon table gives small- and large-target damage, attacks per round (APR) and the helper’s per-weapon THAC0 on the same line. In a shop the merchant replaces the character sheet. The transaction, price, SELL and lantern square remain accessible together. Recompiled #77 implements conversation only.

| State | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Warrior | ![Gerakis, default party](../playtest/reviews/wide-screens/game-style-sl-inventory.png) | ![Thy’rokh, Grove Warden](../playtest/reviews/wide-screens/game-style-rav-inventory.png) |
| Thief | ![Cilla, six skills](../playtest/reviews/wide-screens/game-style-sl-thief.png) | ![Ar’Anda, Shadow-walker](../playtest/reviews/wide-screens/game-style-rav-thief.png) |
| Caster | ![Cermak, preserver](../playtest/reviews/wide-screens/game-style-sl-caster.png) | ![Terrannus, Crusader](../playtest/reviews/wide-screens/game-style-rav-caster.png) |
| Merchant and equipped lantern | ![Melkor and SELL](../playtest/reviews/wide-screens/game-style-sl-merchant.png) | ![Notaku and SELL](../playtest/reviews/wide-screens/game-style-rav-merchant.png) |
| Item inspection | ![Kreenfang, effective Hit +1](../playtest/reviews/wide-screens/game-style-sl-item.png) | ![Metal Dragonsbane +4](../playtest/reviews/wide-screens/game-style-rav-item.png) |

### Readback from the mod

The clean SL census image is DOSBox’s own 320×200 PNG from the pens save. Gerakis there has AC 6 and base THAC0 17. The main warrior board uses the earlier **default-party** capture, whose exact 2× pixels reduce losslessly to the guest grid. That Gerakis has AC 9, CON 22, Sling 1D4 T20, Long Sword 1D8+13 T18, and Gythka 1.5*2D4+13 T16. The two saves have different ages and gear. The boards use integer scaling throughout the equipment and stats panels. Each equipment texel covers 4×4 screen pixels, and each stats glyph texel covers 4×4. On the new Ravager run Thy’rokh has +1 Chatchka, 2*1D6+3 T10, and +1 Gythka, 1.5*2D4+11 T8, with 1D4+8 on the separate Bite row. The boards match weapon names against FONT 100 glyphs in the helper's finished yellow text. They separate the displayed attack multiplier into the APR column. A blank multiplier on a primary attack means one. [Default Gerakis](../obsidian-edition/docs/default-party-gerakis.png) · [Native pens capture](../playtest/reviews/wide-screens/dosbox-shattered-lands-1x.png) · [Native Roost capture](../playtest/reviews/wide-screens/dosbox-ravager-1x.png)

The other party members were selected in the same two DOSBox runs. The Ravager Loader identified Ar’Anda’s Shadow-walker kit, Thy’rokh’s Grove Warden kit and Terrannus’s Crusader kit. The extra SL ranger board uses the documented third-level ranger fixture, which contributes SLNT and HIDE. The Spellarcher board uses Cermak’s quiver playtest. These examples make the conditional fields visible without assigning a kit to a character who lacks one. [Cilla](../playtest/reviews/wide-screens/dosbox-sl-thief.png) · [Cermak](../playtest/reviews/wide-screens/dosbox-sl-caster.png) · [Ar’Anda](../playtest/reviews/wide-screens/dosbox-rav-thief.png) · [Terrannus](../playtest/reviews/wide-screens/dosbox-rav-caster.png) · [Ranger board](../playtest/reviews/wide-screens/game-style-sl-ranger.png) · [Spellarcher board](../playtest/reviews/wide-screens/game-style-sl-spellarcher.png)

### Inventory placement and damage

All four native portrait/status rectangles stay together. In guest coordinates the portrait strip occupies x 0–47 all the way through row 199. The equipment frame and command rail share one continuous run of inventory stone below the message field. Rows 153–199 of BMP 13001 extend down to the single outside bottom edge. The stone uses a common 4× texel grid through the former join. The purse and six command faces keep their 5× scale. The saves end before the skill column starts. Each panel has at least nine guest texels of horizontal padding, including its longest kit and its THAC0 heading. Both shops keep SELL and the selected character’s Small, Large, APR and THAC0 comparison. The wider stock proposal below uses the horizontal space for two more columns. [Native shop panels](../playtest/logs/img/2026-11-27-shop-screens-compared.png)

Each rail now uses BMP 13001 from its **own game's original RESOURCE.GFF**. Ravager's original inventory includes bare mottled stone below the equipment. The mod's version of the background contains an inset at that location. Both Ravager install configurations can use the original resource. The four-pixel texture grid runs behind the buttons. The parchment retains its burnt corner over a stone margin above the bag. These crops show the dock on the individual item, INFO, sheet and merchant boards at each presentation size. [SL corner gallery](../playtest/reviews/wide-screens/sl-bag-joins.png) · [Ravager corner gallery](../playtest/reviews/wide-screens/rav-bag-joins.png)

The previous layout painted the inventory’s bottom shadow immediately above the purse and then restarted the stone for the rail. The same shared frame appeared on all 27 inventory, sheet, item and merchant boards. The revision removes that interior shadow in both games. I also inspected the creation boards, the conversation slabs, the separate INFO and trait parchments, and the screen-census mock-ups for the same doubled edge. I found it only in the inventory family. This was an artwork review of the available boards and captures. [Detail before and after in both games](../playtest/reviews/wide-screens/lower-frame-comparison.png)

| Game | Inspection board at 1080p | At 1440p | Message-bar corners and command-strip ends at both sizes |
|---|---|---|---|
| Shattered Lands | [Kreenfang](../playtest/reviews/wide-screens/game-style-sl-kreenfang.png) | [Kreenfang](../playtest/reviews/wide-screens/sl-kreenfang-2560.png) | [Close-ups](../playtest/reviews/wide-screens/sl-frame-joins.png) |
| Wake of the Ravager | [Kreenfang](../playtest/reviews/wide-screens/game-style-rav-kreenfang.png) | [Kreenfang](../playtest/reviews/wide-screens/rav-kreenfang-2560.png) | [Close-ups](../playtest/reviews/wide-screens/rav-frame-joins.png) |

### A twelve-slot merchant shelf

Use four columns of three at the existing icon scale. The first two columns hold the current native page and the next two hold the following page. Reserve MORE for stock beyond twelve. Keep SELL under the portrait, the equipped comparison below the goods, and the native item name on hover. Keep partial shelves short and preserve the guest’s ordering and grouping.

| Game | Native evidence | Wide board |
|---|---|---|
| Shattered Lands | I replayed the modded selling-junk-user shop with wide mode off. MORE went from six occupied slots to three and back to the first six. Both pages’ icons and gold price lettering are taken from the replay. [First page](../playtest/reviews/wide-screens/sl-shop-native-page-1.png) · [Second page](../playtest/reviews/wide-screens/sl-shop-native-page-2.png) | [All nine offers together](../playtest/reviews/wide-screens/game-style-sl-merchant.png) |
| Wake of the Ravager | The recorded Notaku route has six offers followed by five. The board combines the recorded first-page icons, the documented undiscounted prices, and the second page of the stack-price test. The 216000$ label is the deliberately expensive test stack. In a separate 14-item Notaku fixture the proposed grid would page as 12 + 2 instead of 6 + 6 + 2. [First-page route and prices](../playtest/logs/2026-11-25-ravager-shops-scrolls.md) · [Stack price and second page](../playtest/logs/2026-12-02-shop-stack-price.md) · [14-item fixture](../playtest/logs/2026-11-26-ravager-spell-books.md) | [All eleven offers together](../playtest/reviews/wide-screens/game-style-rav-merchant.png) |

**Implementation feasibility.** There is real stock beyond the six visible slots. Start from the guest’s prepared shelf entries. A creature’s backpack alone can contain duplicates the shop groups or rows the shop omits. Shattered Lands has a documented 34-item shop limit. The selected merchant is at DS:179Ch in SL and DS:1A30h in Ravager. Ravager’s shop follows a display index to a 10-byte shelf entry through DS:619Dh, with the item index at +4. For price parity, capture the final shelf text at SL 83C13h and Ravager 90E9Ah, including markup, charisma and stack count. [SL merchant and price hooks](../obsidian-edition/dos/dsclog.asm) · [Ravager shelf and price hooks](../obsidian-edition/dos/dsclog2.asm) · [SL stock limit](../obsidian-edition/dsloader/worldgear.py)

**Interaction still to prove.** Each extra slot needs a mapping from the visible icon to its guest page, slot and current item. Before buying or inspecting a second-page item, activate the corresponding native page and confirm the item identity and quote. Refresh after a sale, purchase, customer change or shop reopen. A sold-back item can become the first entry. Test duplicate icons, a full pack, an unaffordable purchase and a last partial page. If a read-only host pass cannot obtain the full prepared list and quotes, a small helper export would be needed. The boards establish what fits. Second-page click routing and transaction parity still need a prototype in both games after approval.

The guest currently emits **small-target damage only** on the inventory. Both helpers branch around their large-dice formatter when the current draw has a creature. For these boards a local 16-bit harness assembled and executed each helper's own size selection, parse and print routines against the finished guest damage text. STR, specialization and the item plus were already in that text. Gerakis’s Long Sword therefore reads **1D8+13 / 1D12+13**, APR 1, THAC0 18. Thy’rokh’s missile reads **1D6+3 / 1D4+3** and the gythka reads **2D4+11 / 1D10+11**. Thy’rokh wields the gythka, which takes the place of his claws. His **Bite** deals 1D4+8 against either size, once per round. The dash under THAC0 points to the message bar explaining that the guest gives no separate bite score. In both games, label an attacking thri-kreen’s claws **Claws** and its bite **Bite**. Use **Unarmed** for another character fighting bare-handed. Take the label from the attack the guest is resolving. The sling retains 1D4 in both columns. The board harness exercises the helper routines in isolation. It does not turn on a new game feature. [Run the formatter](../playtest/wide_damage_review.py) · [Size rules and natural attacks](../obsidian-edition/PLAYER-GUIDE.md#size)

For production, extend DSCLOG’s SIZE_PRE at 72A8Ah and DSCLOG2’s site 250 at 7B1B2h to export a pair of completed damage runs per attack, together with the hand or natural attack, rate and row identity. Preserve the original inventory string, fit and draw. Publish the pair before BOX_FIT and handle an unchanged die by exporting the same result twice. Validate the separate missile and no-item paths against a live attacker in each game, including exceptional dice and grand mastery. Budget one to two days across both helpers for export and parity tests. The host should consume those runs.

### Item inspection in both games

| Item | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Kreenfang | [Inspect](../playtest/reviews/wide-screens/game-style-sl-kreenfang.png) | [Inspect](../playtest/reviews/wide-screens/game-style-rav-kreenfang.png) |
| Dragonsbane | [Inspect](../playtest/reviews/wide-screens/game-style-sl-dragonsbane.png) | [Inspect](../playtest/reviews/wide-screens/game-style-rav-dragonsbane.png) |
| Plain bone dagger | [Inspect](../playtest/reviews/wide-screens/game-style-sl-bone-dagger.png) | [Inspect](../playtest/reviews/wide-screens/game-style-rav-bone-dagger.png) |
| Wand of Missiles | [Inspect](../playtest/reviews/wide-screens/game-style-sl-wand.png) | [Inspect](../playtest/reviews/wide-screens/game-style-rav-wand.png) |
| Bracers of Defense | [Inspect](../playtest/reviews/wide-screens/game-style-sl-bracers.png) | [Inspect](../playtest/reviews/wide-screens/game-style-rav-bracers.png) |

### Native INFO verification

I opened INFO on all five items in each game in modded DOSBox. The two parties came from the pens and Ravager Roost saves. I staged a real item record in one hand in disposable guest memory, preserved the equipment links, reopened inventory and inspected the item. For Ravager's imported Kreenfang and Wand of Missiles, I used the Loader's transfer conversion and added the resulting objects to the disposable installation. Each link below is the game's own 320×200 INFO screen. Names are in guest order.

| Item | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Kreenfang | [Gerakis, Cilla](../playtest/reviews/wide-screens/native-info/sl-kreenfang-info.png) | [Thy’rokh, Gerakis](../playtest/reviews/wide-screens/native-info/rav-kreenfang-info.png) |
| Dragonsbane | [Gerakis, Cilla](../playtest/reviews/wide-screens/native-info/sl-dragonsbane-info.png) | [Terrannus, Thy’rokh, Gerakis](../playtest/reviews/wide-screens/native-info/rav-dragonsbane-info.png) |
| Bone dagger | [Gerakis, K’ratchek, Cermak, Cilla](../playtest/reviews/wide-screens/native-info/sl-bone-dagger-info.png) | [Ar’Anda, Thy’rokh, Gerakis](../playtest/reviews/wide-screens/native-info/rav-bone-dagger-info.png) |
| Wand of Missiles | [Gerakis, K’ratchek, Cermak, Cilla](../playtest/reviews/wide-screens/native-info/sl-wand-info.png) | [Ar’Anda, Terrannus, Thy’rokh, Gerakis](../playtest/reviews/wide-screens/native-info/rav-wand-info.png) |
| Bracers of Defense | [Gerakis, Cermak, Cilla](../playtest/reviews/wide-screens/native-info/sl-bracers-info.png) | [Ar’Anda, Terrannus, Gerakis](../playtest/reviews/wide-screens/native-info/rav-bracers-info.png) |

Ar’Anda is absent from the game's Dragonsbane list. Her equipped +1 Longsword alone cannot establish eligibility for this item. The captures also correct the bracers in both games. The wide boards show the state after the player has consulted INFO. In production, use the party list emitted for this item and party.

| Row | Source and display rule |
|---|---|
| Name, value, material, weapon family | Use the public guest item name, item value and selected type record. Keep Bone or Metal because breakage and kit eligibility depend on material. Show the family when the name alone does not give it. |
| Hit | Use the weapon's magical plus if present. Otherwise use the effective hit result from IB_MATERIAL, respecting wooden club/staff exceptions. Suppress zero. Kreenfang +1, Dragonsbane +4 and plain bone dagger −1 are three separate outcomes. |
| Hands and HEAVY | Show the hands required for the selected wielder. Gerakis can wield Kreenfang in one hand and Thy’rokh needs both. Omit numeric weight. When the native item box marks a weapon HEAVY, show that word on the Hands row. Dragonsbane reads “1, HEAVY” in both games. Its INFO explains “A HEAVY weapon can’t be held with another heavy weapon.” |
| Backstab | Show this row only for a selected character with the backstab ability. For that character show Yes or No for weapons, including No for missiles. The melee weapon limit is 40 game weight units, inclusive. Dragonsbane and the daggers qualify. Kreenfang does not. Ar’Anda’s dagger illustrates Yes and Cilla’s missile example illustrates No. |
| Damage and armor | Take SIZE_PRE's completed small and large item dice before BOX_FIT. Take the bracers' AC bonus from the helper and the unarmored AC from the bracers rule. |
| Charges, power, skills | Item +0Eh supplies charges. Power is +0Fh in SL and +10h in Ravager. Follow the game’s disclosure before rendering the spell name. Thief gear keeps the final helper line, such as Silent +20. |
| Who can use it | Keep the native INFO button. On first open, the player can press INFO. Dock its actual heading and party list when the guest returns them. Clear the result on item or party change. Automatic display on first open would require a read-only guest query or a helper export in each game. Spellarcher arrows retain their special heading and NO ONE result. |
| Glow | Use the live icon and palette. The review GIF advances its eight water colors at 125 ms per step. |

The main box gives the weapon's trait in one sentence. INFO explains its conditions, numbers and duration. Kreenfang follows the gythka rule for any wielder. Its first damaging called shot can leave the target easier for the whole party to hit. The two boards below show the full inspection and the expanded rule. The same treatment covers cahulaks, polearm reach, staff sling stinkpots and the specialist effects of lotulises, double spears and trikals. [Shattered Lands Kreenfang](../playtest/reviews/wide-screens/kreenfang-trait-and-info.png) · [Ravager Kreenfang](../playtest/reviews/wide-screens/rav-kreenfang-trait-and-info.png) · [Rules in the player guide](../obsidian-edition/PLAYER-GUIDE.md#equipment)

| Weapon details | Shattered Lands | Ravager |
|---|---|---|
| Gythka, cahulaks, polearm and staff sling | [Main and INFO text](../playtest/reviews/wide-screens/sl-weapon-traits-1.png) | [Main and INFO text](../playtest/reviews/wide-screens/rav-weapon-traits-1.png) |
| Lotulis, double spear, trikal and HEAVY | [Main and INFO text](../playtest/reviews/wide-screens/sl-weapon-traits-2.png) | [Main and INFO text](../playtest/reviews/wide-screens/rav-weapon-traits-2.png) |

Alagorn tells Kreenfang’s story in conversation. The item board needs no story flag or new helper bytes for lore in either game. Initiative has no weapon-speed field to display. [Helper damage traces](../playtest/logs/2026-11-29-item-box-dice.md) · [Bracers](../obsidian-edition/ITEMS.md#bracers-of-defense) · [Weight and carrying](../obsidian-edition/HOW-THE-GAME-WORKS.md#weight-and-carrying) · [Materials](../obsidian-edition/PLAYER-GUIDE.md#equipment) · [Palette animation](../obsidian-edition/dsloader/ravshine.py)

| Further 1920×1080 boards | State |
|---|---|
| [Cermak can use the arrows](../playtest/reviews/wide-screens/game-style-sl-arrows-permitted.png) · [NO ONE can use the arrows](../playtest/reviews/wide-screens/game-style-sl-arrows-no-one.png) | The INFO heading and party result sit on the parchment. |
| [Wand and charges](../playtest/reviews/wide-screens/game-style-sl-wand.png) · [Dagger hit and material](../playtest/reviews/wide-screens/game-style-rav-dagger.png) | Disclosed spell power and the separate hit row. |
| [Bracers](../playtest/reviews/wide-screens/game-style-rav-bracers.png) · [Boots](../playtest/reviews/wide-screens/game-style-rav-boots.png) | Armor bonus and thief-skill changes. |
| [Animated Dragonsbane board](../playtest/reviews/wide-screens/rav-item-glow.gif) | A review animation cycles the eight native water colors on the item icon. |

## What the inventory must preserve

| What a player sees | Where it belongs and how to obtain it | Mod capture or playtest |
|---|---|---|
| The lantern has its own square at (57,141). A belt still fits. Torches occupy a hand and the Eternal Coin uses the neck. | Keep the guest equipment rectangle and its drag targets intact, including an empty lantern recess. Keep DROP, SPLIT, the purse, actor selection and the pack live. | [Gerakis](../playtest/reviews/wide-screens/dosbox-shattered-lands-1x.png) · [Thy’rokh](../playtest/reviews/wide-screens/dosbox-ravager-1x.png) |
| Age, class outfit, body art and equipment overlays, with an individual painting for each supported race/class combination. Ravager uses the local palette and can use the SL interface. | Keep the original actor, equipment slots and party column together. Preserve the animated icon frames. | [SL paintings](../playtest/logs/img/2026-11-27-human-inventory.png) · [Ravager paintings](../playtest/logs/img/2026-11-27-ravager-inventory-portraits.png) |
| Base THAC0, five saving throws, six abilities, AC, PSI, age when enabled, DEX reaction and defense adjustments. Thieves get PICK, LOCK, TRAP, SLNT, HIDE and CLMB. Rangers get the last two stealth skills, SLNT and HIDE. | Give the helper's visible rows their own space. Only render supplied runs. When PSI is absent, start the row with AC. The optional DEX adjustment can follow AC. | [SL thief](../obsidian-edition/docs/inventory.png) · [SL ranger](../obsidian-edition/docs/inventory-ranger.png) · [Ravager thief](../playtest/logs/img/2026-11-29-ravager-thief-column.png) |
| Full weapon name, melee or missile damage and attacks per round, hand-specific damage, natural attacks by name and per-weapon THAC0 when supplied. | Pair each helper weapon label with its final damage run. Preserve punctuation, multipliers and off-hand order. SL's capture has a sling, Gythka and Long Sword. Ravager has a +1 Chatchka and +1 Gythka. Give each natural attack its own named row. | [SL default party](../obsidian-edition/docs/default-party-gerakis.png) · [SL and Ravager original inventory screens](../playtest/reviews/wide-screens/dosbox-ravager-1x.png) |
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

The tables link the native captures and the playtests for conditional rows. Mirror the guest’s public spell disclosure.

## A character with no PSI

In the Fire Fields test party I temporarily set current and maximum PSP to zero and opened K’ratchek’s inventory in DOSBox. The native panel printed PSI 0/0 and AC 9. The proposed host row omits the empty PSI field and its separator. The scratch run restored all eight PSP words after the capture. [DOSBox inventory](../playtest/reviews/wide-screens/dosbox-sl-zero-psi.png)

![Proposed compact row with AC alone](../playtest/reviews/wide-screens/sl-ac-row.png)

### Two other states of the docked parchment

| Shattered Lands, Cermak inspects wooden Chill Arrows | Ravager, Thy’rokh inspects bracers |
|---|---|
| ![The INFO parchment lists Cermak under SPELLARCHERS](../playtest/reviews/wide-screens/sl-conditional-item.png) | ![The open item prints the bracers’ name, small image, price and AC bonus](../playtest/reviews/wide-screens/rav-conditional-item.png) |

These details come from the [Chill Arrows INFO capture](../playtest/logs/img/2026-11-18-spellarchers-heading-cermak.png) and [bracers capture](../playtest/logs/img/2026-11-29-ravager-bracers-box.png). The same INFO action can instead produce NO ONE. An enchanted weapon, armor and ammunition each use different rows.

### Testing the unknown-power state

In the disposable pens save, Gerakis received the Loader's Wand of Missiles, object 31007, as item 200 in pack slot 14. Its power remained 9 and its charges remained 50. I changed only the displayed-spell word at +02h between 0 and 9 and opened the native summary each time. With zero, the summary showed a blue figure in the spell square. With 9 it showed the Magic Missile glyph. Both summaries printed “Wand of Missiles” and “Charges: 50”. The boards preserve that public name and follow the displayed glyph when deciding whether to print the spell name. The INFO screen listed Gerakis, K’ratchek, Cermak and Cilla. This is a controlled disclosure test. It does not establish a general item-name identification flag or a natural identification encounter. [Undisclosed native summary](../playtest/reviews/wide-screens/dosbox-sl-wand-undisclosed.png) · [Disclosed native summary](../playtest/reviews/wide-screens/dosbox-sl-wand-shown.png) · [Native INFO](../playtest/reviews/wide-screens/dosbox-sl-wand-info.png)

| Power undisclosed | Power shown |
|---|---|
| ![Wand with the public glyph and usable party members](../playtest/reviews/wide-screens/game-style-sl-wand-undisclosed.png) | ![Wand with Magic Missile, its charges and party members](../playtest/reviews/wide-screens/game-style-sl-wand.png) |

### Live sheet corrections

The carved ATTRIBUTES title sits below the upper relief. The ability and combat labels use gold and their values use ivory, following the Cermak reference. The lower face samples the current game's inventory grain below its message bar. The fourth party member’s HP and condition sit on that same face. The native portrait column is 48 pixels wide, but its final HP caption can reach farther towards the purse.

The earlier Ravager review capture used a stock-format save with the modded executable. The stock character sheet occupies 66 bytes and the mod expects 72. Repeating the after-ambush route with the Loader’s converted copy gives 48/48, 1/64, 75/75 and 143/165. At 1080p the portrait check compares each foreground caption texel on the native screen to all sixteen output pixels of its wide counterpart. All four captions matched in both games. The 1440p details below show nearest-neighbour presentation of the captured 1080p frames.

| Game | Live sheet | Marked areas at 1080p | Marked areas at 1440p |
|---|---|---|---|
| Shattered Lands | [Gerakis](../playtest/reviews/wide-screens/sl-inventory-divider-live.png) | [Details](../playtest/reviews/wide-screens/sl-inventory-stone-1080.png) | [Details](../playtest/reviews/wide-screens/sl-inventory-stone-1440.png) |
| Wake of the Ravager | [Thy’rokh](../playtest/reviews/wide-screens/rav-inventory-divider-live.png) | [Details](../playtest/reviews/wide-screens/rav-inventory-stone-1080.png) | [Details](../playtest/reviews/wide-screens/rav-inventory-stone-1440.png) |

### Sheet audit with the Loader attached

The older headless screenshots started the modded executable by itself. The Loader supplies live weapon THAC0, adjusted saves and skills, and manages aging. The missing age and weapon scores in those pictures were a review setup error. For each sheet below, the reference is the actual native 320×200 page supplied to the wide compositor on the same run. The comparison checks age, the six conditional skill slots and the printed weapon hit scores. It also checks both sizes of the separate bite against the native roll. Ages below belong to these saves and runs.

| Character | Age | Per-weapon THAC0 | Skills | Evidence |
|---|---:|---|---|---|
| Gerakis, SL | 30 | Sling 16, Long Sword 14, Gythka 12 | Gladiator | [Native](../playtest/reviews/wide-screens/sl-main-sheet-source.png) · [Wide](../playtest/reviews/wide-screens/sl-inventory-divider-live.png) |
| Cilla, SL | 21 | Sling 14, Club 15, Long Sword 16 | PICK 70, LOCK 55, TRAP 45, SLNT 67, HIDE 50, CLMB 87, Read Languages 5% | [Native](../playtest/reviews/wide-screens/sl-thief-sheet-source.png) · [Wide](../playtest/reviews/wide-screens/sl-thief-sheet-live.png) |
| Thy’rokh, Ravager | 6 | Chatchka 10, Gythka 8. The bite has no separate guest hit score. | Fighter / Druid | [Native](../playtest/reviews/wide-screens/rav-main-sheet-source.png) · [Wide](../playtest/reviews/wide-screens/rav-inventory-divider-live.png) |
| Ar’Anda, Ravager | 21 | Sling 13, Dagger 17, +1 Longsword 14 | PICK 90, LOCK 74, TRAP 65, SLNT 85, HIDE 73, CLMB 94, Read Languages 40% | [Native](../playtest/reviews/wide-screens/rav-thief-sheet-source.png) · [Wide](../playtest/reviews/wide-screens/rav-thief-sheet-live.png) |

Gerakis has STR 24 in both the stored sheet and the active creature record. All six attributes, AC, PSP, base THAC0, reaction, defense, the five saving throws, and the equipped weapon rows are present on these captures. The skill heading now checks all six native rows, so a ranger’s two lower rows can open the group. Thy’rokh’s bite displays its native 1D4+8 in both size columns, one APR, and a note explaining its THAC0. The renderer now reserves room for a fourth attack when three equipped weapons precede the bite.

The stone below the message bar now shows the selected member’s class names in ivory and the Loader’s kit or granted features in gold. Cilla has Preserver / Druid (earth) / Thief and Elven Shadow-walker. Age shares the THAC0 and reaction row, with a gold label and an ivory number. Read Languages follows Climb for thieves. The Loader supplies Cilla’s 5% and Ar’Anda’s 40%. The latter also matched a direct run of Ravager’s helper routine on the captured guest state.

The live combat modifiers also retain the short REAC and DEF labels. A ranger-only sheet, a four-attack loadout, bare claws, an unarmed non-kreen and a character without PSP still need gameplay checks. The four captures above cover armed characters.

### Expanded merchant stock

The live wide shelf shows up to 24 offers in four columns and six rows at the original review icon size. The first twelve positions keep their order. MORE advances by 24 and wraps at the end of the merchant’s inventory. The portrait and SELL share a centre line.

Disposable in-memory stock fixtures gave the Shattered Lands merchant 33 offers and the Ravager merchant 30. Each first shelf showed 24. MORE showed the remaining nine or six, then returned to the first shelf. Clicking the fifth row routed to native page 3, slot 1 in both games and passed the item and price checks. The regular nine-offer shop displayed its nine offers. [Shattered Lands fixture](../playtest/reviews/wide-screens/sl-24-offer-shelf.png) · [Ravager fixture](../playtest/reviews/wide-screens/rav-24-offer-shelf.png) · [Regular shop](../playtest/reviews/wide-screens/sl-shelf-lettering-live.png)

The shop now takes the portrait frame and both button faces from the active game resources. The buttons have 42×12 hit boxes and 40×12 painted faces. The expanded shop retains each complete painted face, and centres it on the portrait. The selected customer’s class and kit or features occupy the stone under the equipment message. The updated Shattered Lands captures open the merchant through his dialogue. The full-stock Ravager fixture enters the shop directly and supplies Notaku’s verified native portrait selection (PORT 23). In both games the enlarged face, SELL and MORE matched the corresponding native-page pixels, including the borders.

### Review 12 — weapon name widths and live shop transactions

The native attack formatter passes its complete name to the window printer at SL file offset 72963h and Ravager 7B086h. The wide sheet reads that string before the printer clips it. It uses the player's FONT 100, measures the ink and shadow, and picks the largest integer scale up to 4× that fits before Small. Ordinary names retain their original scale.

I enumerated the weapon records in the Loader's SEGOBJEX.GFF and OBJEX2.GFF copies, including weapons used for specialization and conjured weapons, looked up their game names, applied the signed bonus prefix used by the sheet, and measured each spelling. The two games have the same maximum advance in this catalogue. Read the names with the capitalization each game prints.

| Game | Longest by characters | Widest by FONT 100 advance | Visible clearance after the shadow at 1080p |
|---|---|---|---|
| Shattered Lands | +1 Spiritual Hammer (19) | +1 Spiritual Hammer, 92 game pixels | 12 px |
| Ravager | +2 Staff paralysis (18) | +3 Promere hammer, 92 game pixels | 12 px |

The two width fixtures put those name IDs and bonuses on equipped records in disposable sessions. They exercise the real formatter and layout. Their damage numbers describe the fixture equipment. The separate Ar'Anda capture uses her own loadout. A pixel comparison checks the entire name cell against FONT 100. It passed for the three labels above, +4 Dragonsbane, +2 El's Drinker and Ar'Anda's +1 Longsword. The longsword fits at 4× with 28 px clear. The THAC0 column now prints the native number without the T prefix.

[Shattered Lands width fixture](../playtest/reviews/wide-screens/sl-weapon-name-width.png) · [Ravager width fixture](../playtest/reviews/wide-screens/rav-weapon-name-width.png) · [Ar'Anda](../playtest/reviews/wide-screens/rav-thief-sheet-live.png)

Both games passed native-to-wide comparisons on a ranger-only sheet (SLNT and HIDE), a three-weapon loadout with a fourth bite row, bare claws and bite, and a non-kreen unarmed character with zero current and maximum PSP. The wide sheet labels natural attacks from the game's attack set, moves the multiplier to APR, and omits PSI when the character has no PSP capacity. Natural attacks without a native THAC0 have an N/A entry and an explanation.

The shop stays at four columns by six rows. These runs used disposable stock and recorded the purse, the item on the guest pointer, the merchant's linked stock and the quoted shelf record. Guest page 4 is the start of the second wide page. A purchase puts the item on the pointer, including when all twelve pack cells are occupied. SELL and the native TAKE IT confirmation sell that held item.

| Live check | Shattered Lands | Ravager |
|---|---|---|
| Buy from second wide page | Through Kalzith's dialogue, bought item 49 for 35. Purse 5,000 → 4,965. Item 49 left the merchant list and appeared on the pointer. | Bought item 49 for 29. Purse 5,000 → 4,971. Item 49 left the merchant list and appeared on the pointer. |
| Sell that same item | Received 21. Purse 4,965 → 4,986. Pointer emptied. | Received 17. Purse 4,971 → 4,988. Pointer emptied. |
| Matching icons | Six scroll offers shared the icon. Two cost 9,000. Buying item 209 put 209 on the pointer and left 210 in stock. Selling put 209 back in the merchant's pack. | The icons for items 49 and 57 matched. The 29-piece click delivered 49 and left the 36-piece item 57 in stock. |
| Full pack and insufficient funds | Gerakis had cells 14–25 occupied during the successful 35-piece purchase. With zero gold a one-piece offer left gold and pointer unchanged. | With cells 14–25 occupied a 29-piece purchase took 50,000 → 49,971. With zero gold the same quote left the pointer empty and the purse at zero. |
| Partial last page and refresh | 29 offers gave five on the final page. Buying rebuilt the shelf. Switching customer and reopening read the current list and prices. | 33 offers gave nine on the final page. Buying rebuilt it with 32. Switching customer and reopening read the current list and prices. |

Review 12 exposed a timing issue in the live shop. For Kalzith's scroll, the game repainted with eight offers before the Loader finished returning the sold scroll to stock. The ninth offer appeared when the customer changed. A redraw at sale confirmation alone cannot guarantee that a later Loader buyback is visible on an untouched shelf. Review 13 repeats this sale below.

### Review 13 — untouched shops and the character sheet

Kalzith’s shelf contained nine offers before the purchase. Buying scroll **209** for 9,000 left eight offers and 41,000 in the purse. Selling it put 5,400 back in the purse. The first native repaint still showed eight. When the Loader returned 209 to the merchant’s linked list, the inventory rebuilt the offers and quotes on the same page. The ninth offer reappeared alongside scroll 210. The last input was the sale confirmation at 90 seconds. The capture is at 116 seconds, with the same customer and 46,400 in the purse. [Untouched Shattered Lands shelf](../playtest/reviews/wide-screens/sl-kalzith-idle-buyback.png)

The Ravager fixture started with 33 offers. Buying item **15** for 10 reduced the purse from 5,000 to 4,990 and the shelf to 32. The sale paid 6. Once the Loader prepended 15 to the merchant’s list, the untouched shelf showed 33 offers, with 15 in the first slot at its own quote of 10. The pointer was empty and the purse held 4,996. The last input was confirmation at 76 seconds, and the screenshot is at 98 seconds. [Untouched Ravager shelf](../playtest/reviews/wide-screens/rav-idle-buyback.png)

**Portrait rail.** The native weapon printer wraps the suffix at the 320-pixel boundary and drops nine scanlines. The wide copy now restores the background saved before that print, including the area under the glyph shadow. The two complete portrait strips matched their short-name controls pixel for pixel in each game. The controls used the same party, equipment artwork and selection. [Shattered Lands strip](../playtest/reviews/wide-screens/sl-clean-portrait-strip.png) · [Ravager strip](../playtest/reviews/wide-screens/rav-clean-portrait-strip.png)

**Damage spacing.** The FONT 100 census covered 61 Shattered Lands and 67 Ravager weapon types. A pair with two-digit bonuses on both rolls, such as `1D10+20/1D12+20`, advances 344 output pixels at 4×. The space from the damage origin to APR is 338 pixels. The renderer closes the spacing within long pairs and keeps the glyphs at 4×. The STR 25 live fixtures had **22 pixels clear after the shadow** in both games. The Shattered Lands rolls included `1D10+18/1D12+18` and Ravager’s included `1D10+17/1D12+17`. The bonuses and name IDs are disposable fixture values. [Shattered Lands widest pair](../playtest/reviews/wide-screens/sl-max-damage-sheet.png) · [Ravager widest pair](../playtest/reviews/wide-screens/rav-max-damage-sheet.png)

**Natural THAC0.** The Loader supplies the weaponless score alongside each party member’s sheet. Thy’rokh’s bite shows **8** with base THAC0 15 and STR 25. The score includes the modifiers shared with an unarmed melee attack. The helper applies Erdlu Claw’s +1 only to the first natural set. The Loader likewise separates the claw and bite scores. The test covers an armed character with Bless and a character under Erdlu Claw. “Grove Warden’s AC” is the complete feature label in `dsloader/kits.py`. The sequel manual describes the benefit as one point of AC for every three druid levels. [Shattered Lands sheet](../playtest/reviews/wide-screens/sl-str25-sheet.png) · [Ravager sheet](../playtest/reviews/wide-screens/rav-str25-sheet.png)
