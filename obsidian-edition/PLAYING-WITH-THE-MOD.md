# Obsidian Edition: playing with the mod

Press **Esc** for the menu in **Shattered Lands** or **Wake of the Ravager** (Wake).
See [all keys](PLAYER-GUIDE.md#the-games-keys), [end a turn](PLAYER-GUIDE.md#how-to-end-a-turn)
or [change the defaults](LOADER.md#the-options-tab-at-a-glance).

## Contents

- [The game menu: Esc](#the-game-menu-esc), [the combat log on the map](#the-combat-log-on-the-map), [looking at a
  monster](#looking-at-a-monster), [names over figures](#names-over-figures)
- [Choosing an enemy: Tab and Enter](#choosing-an-enemy-tab-and-enter), [Alt](#showing-what-can-be-used-alt),
  [the map, the view and the pointer](#the-map-the-view-and-the-pointer), [keys on the
  screens](#keys-on-the-screens-t-s-m-u-and-i), [shops](#shops)
- [What the screens show](#what-the-screens-show), [saving and loading](#saving-and-loading)
- [The Merchants' Calendar](#the-merchants-calendar), [the world map](#the-world-map), [day and night](#day-and-night), [travel and waiting](#travel-and-waiting), [game speed](#game-speed), [how the party looks](#how-the-party-looks),
  [the Grey Isles](#the-grey-isles), [the City of Draj](#the-city-of-draj), [no manual check](#no-manual-check)

## The game menu: Esc

Click a button or its name. **Esc** closes the top window first. On the map it opens the menu even in combat.
With the mouse, open USE at top left, then click the shield beside the arch at bottom right.
Choose **Return** or press Esc to resume. Choose **Exit** to quit.

| PARTY | WORLD | GAME |
|---|---|---|
| Character | **Journal** | Saves |
| Inventory | **Calendar** | Options |
| Spells | **Log** | Exit |
| Effects | Area map | Walk |
| Center | **World map** | Look |
| Gather | **Keys** | Attack |

![Shattered Lands menu](docs/game-menu-sl.png)

![Wake menu](docs/game-menu-ravager.png)

The game pauses while you read. Close a page with **Done** or Esc.
**Keys** leaves out F5 and F9 when quick saves are off.

### The controller's buttons

In Dark Sun Recompiled press **Start**, then choose **Keys**.
Two Xbox button pages come before the keyboard. Check the second set of actions with the right trigger held.
Turn pages with the D-pad or right stick. **B** closes them.
These pages need mod 3.0.1 and Recompiled 0.3.1 or later. Use mouse and keyboard in DOSBox.

![Controller buttons](docs/game-keys-controller.png)

### The Journal in the game

Choose **Journal → Quests** for unfinished tasks first or **Talks** for conversations by day and place.
Talks opens at the latest entry. Your replies appear in green.

- Click a name to read. Scroll the list with the wheel or up and down arrows. Click a red **more** line to jump.
- Use **Prev**, **Next** or left and right arrows to turn pages and continue to the next entry.
- Enable **Keep a journal** to record talks. Search, check rewards and messages or switch games in the [Loader's Journal](LOADER.md#the-journal-tab).

![Browsing quests and conversations](docs/journal-tour.gif)

![Reading a conversation in Wake](docs/game-journal-talks.png)

## The combat log on the map

**L** or **Log** toggles the panel at bottom right. It remembers visibility and size.
Read the top line for date and time, [arena count](PEOPLE.md#arena-trips) between bouts or round and remaining turns during combat.
Click the date for the [calendar](#the-merchants-calendar). If folded, expand first.

| Control | What you can do |
|---|---|
| Least | See outcomes only. |
| Short (default) | Compare rolls with the numbers needed. 20 vs 16+ means a roll of 20 beat a target of 16. |
| Detail | See every [dice log](DICE-LOG.md) line, including attack bonuses. |
| − and + | Show 1, 7 or 12 lines. At 12, filter by All, Party, Damage (including deaths) or Saves (including magic resistance). |
| Scrollbar | Drag or click above or below to page through 200 lines. The wheel works here on Windows. |
| Latest | Check the count of unread lines and resume following play. |

Hits are green, misses grey, damage amber and saves blue. Red names are monsters.
Look here for skill rolls and level gains too. Clicking the panel never moves you.
Menus and conversations hide it. Scrolling at the edge hides it temporarily in DOSBox and DOSBox-X.
Shrink it if it covers damage numbers.

![Expanded combat log in Detail mode](docs/combat-log-detail.png)

## Looking at a monster

In combat switch to the eye with right-click, then click the enemy.
Read its level, [HP, AC, THAC0 and magic resistance](PLAYER-GUIDE.md#glossary), alignment, main defence and condition.
AC comes from the last attack or an estimate until then.

Close the box for further [defences](PLAYER-GUIDE.md#monsters), required weapons and special attacks.
The dice log keeps them. [Wide view](RECOMPILED.md#the-other-screens-in-the-wide-view) fits more in the box.

![Inspecting a zombie](docs/look-box.png)

## Names over figures

Watch the caster for a spell's name, including weapon spells. **Miss** appears over the target.
Blue text shows remaining charges or the end of protection.
After a shot check arrows or sling stones above the archer. Out of ammunition, computer control closes for melee if possible or ends the turn.
Up to four messages appear together. Look below figures near the top edge.

![Remaining Armor charges](docs/floating-charges.png)

## Choosing an enemy: Tab and Enter

On your turn **Tab** starts with the nearest enemy. Tab again cycles forward. **Shift+Tab** goes back.
The view follows the choice. You can disable the red ring in Options.
Check [your chance](PLAYER-GUIDE.md#the-chance-shown-before-the-swing), then press **Enter** to walk up if necessary and attack.
This works through overlapping figures and with keypad Enter.

![Selected enemy in a red ring](docs/rings.png)

## Showing what can be used: Alt

Outside fights hold **Alt**. Gold rings mark doors, containers, bodies, loose items, people and objects you can use.
Secret doors stay hidden. Move to see names for the four nearest the pointer.
Pale gold names mean you can talk. Red means you can only fight. Unnamed objects still get rings.

**Click the name** with Look to pick up something under a figure. Attack works on names too.
Distance, walls and ownership still matter. You can walk with Alt held but may slow down.
Release and press again after 30 seconds. Combat clears the marks.
In Recompiled this covers the whole view. Drag the title bar to move the window.

![Hold Alt to find things to use](docs/show-usable.png)

## The map, the view and the pointer

- Hold the wheel down and drag or touch the screen edge to scroll. Turn the wheel to [zoom in Recompiled's wide view](RECOMPILED.md#zoom). DOSBox has one scale.
- In combat the camera follows when a figure leaves the screen. Move the view on an enemy turn to keep it there.
  Attacks and spells briefly take you to the action. **Space** or your next turn resumes tracking.
- After combat the view returns to the leader if necessary. Everyone appears after fights and loads.
  Press **6** to gather behind the leader until then. **5** spreads the party out.
- Computer control switches to Walk. Put down anything on the pointer first.
- The pointer starts centred and keeps its position between screens. Click to skip scenes, even during logos.

## Keys on the screens: T, S, M, U and I

| Key | Action |
|---|---|
| T | Open a body or chest first. Take everything that fits, filling packs in party order. Coins need no space. Check the dice log for who got what. |
| Shift+T | Leave weapons with neither bonus nor power. T takes them later. |
| S | At a shop, offer the displayed member's plain spare weapons, armour, shields and clothes. Review the total. TAKE IT sells everything offered. LEAVE IT cancels. |
| M | Toggle the area map. O has no effect here. |
| U, I | Open USE or inventory. Repeat to close or press the other key to switch. |

**S** leaves worn and held gear, metal, magic, ammunition, keys, scrolls, provisions, gems, quest items and anything the shop refuses.

## Shops

Put a leader with high [Charisma](CHARACTERS.md#ability-scores) in front.
[Festivals](#festivals) add 10 percentage points to the discount, up to 40% total.
Shops pay 60% whether you sell individually or together. You can buy back magic items.

## What the screens show

**Inventory** updates when opened. The top THAC0 is your best base attack number.
T14 beside a weapon means THAC0 14 with that weapon, including training, equipment and active effects.
[Target-specific changes](PLAYER-GUIDE.md#hitting) appear in the dice log.

- [Saves](PLAYER-GUIDE.md#saving-throws) show 2–20 with general bonuses and Constitution for PPD.
  Add spell-specific bonuses when rolling. Spirit Armor adds 3 except on PPD.
- REAC affects initiative and fighting with two weapons. DEF already counts towards AC. Reverse its sign for dodging.
- [Thief skills](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets) include gear but omit situational adjustments.
  PICK, LOCK, TRAP, SLNT, HIDE and CLMB cover pockets, locks, traps, silent movement, hiding and climbing.
  Zero means unavailable and 100 means certain. Rangers see SLNT and HIDE. Check [age](CHARACTERS.md#ages) here too.

![Inventory numbers and thief skills](docs/inventory.png)

**View Character** shows saves under the icons and movement and THAC0 beside health and mental energy.
For multiple simultaneous classes, the XP line names the next class to advance. Read initials, Pr for preserver and Ps for psionicist.
Ties show both. Classes at maximum level drop out.

![Which class gains a level next](docs/xp-next.png)

**USE** shows [spell slots](MAGIC.md#spell-slots) for the selected list and level, including Wisdom bonuses.
PRI 3/5 means three priest spells left out of five. WIZ means wizard. Check for an armour warning.

![Spells left at this level](docs/use-slots.png)

**Right-click an item** in inventory for charges, skill bonuses, [material penalties](CHARACTERS.md#what-each-class-may-use)
and [weapon dice](PLAYER-GUIDE.md#size). The Fine Bow shows Hit +1 (in Wake only in wide view).
After [using a scroll](MAGIC.md#learning-preserver-spells), read the result under the figure.
Wake flashes it over inventory. Increase MESSAGE DELAY to keep it longer.

![Checking wand charges](docs/wand-charges.png)

**Effects** lists kits and weapon training. Hover for charges, spell armour class or Enlarge's extra damage dice.
Better existing armour wins. Enlarge doesn't add twice. The dice log includes it but inventory damage doesn't.
Wake displays charges in the effect name.

**Click a power to stop it.** Spells stay active when clicked except Wake's Anti-Magic Shell.
End that to cast inside again.

![Active effects and remaining charges](docs/effects-charges.png)

## Saving and loading

**Keep important saves on pages 1–4.** Each page holds ten saves.

1. Outside combat, press **F1**. Choose a numbered page and an empty slot. Give the save a name you'll recognise.
2. To return to it, press **F2**, select the save and click **LOAD**.

Use the page buttons or PgUp and PgDn to change pages. The window remembers the last numbered page.
Without the mod only page 1 is visible.
[Check Wake compatibility](RAVAGER.md#your-sequel-saves-are-converted) before switching back.

- **F5** saves immediately on the map outside combat. **F9** opens QUICK with the newest entry selected.
  It could be an autosave. Check the name before pressing Enter or LOAD.
- QUICK holds five quick saves followed by five autosaves. Each group replaces its oldest.
  To keep a quick save or autosave, load it first. Then press **F1** and save on a numbered page.
  The Loader also keeps a [copy under the name you gave it](LOADER.md#named-saves).
- Expect autosaves a few seconds after entering an area or ending combat, at most once a minute.
  Saving and loading can delay requests. Loading cancels a pending autosave.
- Close menus, windows and conversations first. Keep at least 4 MB free. If the Loader can't find the save folder,
  use F1 and F2 and start with a Play button next time. Check the dice log for failures.
- Change quick saves and autosaves separately under **Options → Saves**. Changes apply immediately.
  With quick saves off or the Loader closed, F5 redraws Shattered Lands or toggles sound effects in Wake.
  At camp F9 still breaks camp.

![Numbered saves and QUICK](docs/save-pages.png)

**Adding characters**

Right-click an empty place on View Character and choose ADD.
Click a name to preview the portrait, race, sex, levels and scores. Scroll to see the full roster.
Shattered Lands holds 29 created or dropped characters (only 19 visible without the Loader). Wake holds 40.

![Preview before adding a character](docs/add-list.png)

## The Merchants' Calendar

Choose **Calendar** even during combat. Browse with Prev and Next or left and right arrows.
**Today** or Home returns to today. Click once in DOSBox if asked to restore mouse control.

Both games begin at 08:00. Shattered Lands starts on 15 Macro in Priest's Defiance.
Wake starts on 15 Octavus the following year, Wind's Reverence.
Check the Journal for the year and saves for the date. [Birthdays](CHARACTERS.md#ages) count.

A year lasts 375 days. Each of twelve months lasts 30 days.
A five-day festival follows every fourth month. A king's age lasts 77 years.

![Months and festivals in order](docs/merchants-calendar.png)

![Dessalia on the calendar](docs/calendar-in-game-sl.png)

### Festivals

**Prize spoilers for Shattered Lands.** Both games mark Dessalia, Assalia and Zenalia below the month.
Highest Sun opens the year and Lowest Sun marks its middle. Look for gold dates.
Wide view lists all five. After 16 days visit [shops](#shops) for Dessalia in Shattered Lands or Assalia in Wake.
Watch the log and listen for merchants' greetings.

In Shattered Lands the arena crowd throws twice as many purses on festival days.
During your first 375 days collect each pair once, including the next Highest Sun.
Look at the leader's feet on your first arena visit that festival or by the big chests in your Teaquetzl hut.
Talk to Chahl to hear which festival it is.

| Festival | Prizes |
|---|---|
| Dessalia | Dunesong (a bow +1), Leather Helm +1 |
| Lowest Sun | Double Spear +1, Cloak of Protection +1 |
| Assalia | Cloak of Elvenkind, Boots of Elvenkind |
| Zenalia | Mace +2, El's Shield |
| Highest Sun | Great Sword +2, Bracers of Defense AC 5 |

From fight 1,000 onwards, visit the arena on a festival day for the king's gifts, El's Drinker +2 and Bone Gythka +3.

## The world map

Choose **World map** to pause and see visited places and roads, including those from older saves.
Blue marks your party. Dust hides unexplored country. Major Tablelands cities appear immediately.
Shattered Lands has Draj and Tablelands pages. Switch with their buttons or the arrow keys.
Wake has only the Tablelands.

![Choosing a destination and travelling](docs/world-map-tour.gif)

![The Tablelands in Wake](docs/world-map-ravager.png)

### Travel by the world map

1. Hover over a visited place. Click to turn its name gold and check [journey time](#travel-and-waiting).
2. Click it again to cancel or choose **Travel** to follow known roads.
3. Each area takes the usual time and can bring enemies. YOU HAVE BEEN WAYLAID means the journey stopped.
   Conversations and scenes also interrupt travel. Reopen the map to continue.

If you can't travel, read the message at the bottom. Start on open ground outside a fight.
You may need to finish an escort or another part of the story first.

**Location and story spoilers for both games follow.**

- **Shattered Lands**. No travel from the pens or arena or during the final war. Walk into Draj, caves, castles and temples.
  Cross the silt on foot or by skimmer for the Grey Isles.
- **Wake**. You can leave from the streets of Tyr. Leave tree houses, tunnels and the tents of the Jann before trying to travel.
  Take the Veiled Alliance tapestries to the volcano and giants' isles.
  For the Jann's oasis ask the caravan master at Tyr's main gate. Take the caravan back too.

## Day and night

With **Day and night** enabled, the leader's square sets the light for the whole view.
Outside, warm dusk gives way to blue night. Indoors the light dims at 18:00 and returns at 06:00.
Turning the option off gives constant day. Lighting changes immediately.

Your strongest [carried light](ITEMS.md#carried-lights) counts. A torch lights 30 pixels around you, a hooded lantern 44
and the Eternal Light Coin or Lantern of Continual Light 60.
Candles reach 18 pixels, coals 24, wall torches and braziers 30, open fires and fire elementals 44.
Cold hearths stay dark. Check fallen enemies for usable lights.
Check [attacks](PLAYER-GUIDE.md#hitting), [fire priests](MAGIC.md#how-spells-work) and [hiding](PLAYER-GUIDE.md#hiding-in-shadows).

**Night encounter spoilers**

- **Shattered Lands**. Enter wilderness at night for twice the chance of wandering foes.
  Wild Rampagers hunt only at night. Arena and story encounters stay fixed. Restart for this option to affect hunters.
  At Arant's camp ten guards sleep and two stand watch. You'll miss the sleepers' XP. Once attacked the camp stops changing.
- **Wake**. Once a night in Tyr, one to four feyrs appear on the first route you walk by the Pyramid, middle street or south road.
  Each has 18 HP and AC 2. A bite deals 1d4. Save against spells or flee for 2d6 rounds.
  Each kill earns 975 XP. Dawn removes survivors for no XP. Killing the Mistress of the Garden ends visits.
- **Both**. Visit the Elven Caravan in Shattered Lands or Shadow Square in Tyr after dark.
  Regular shops and quests remain. Bet 5, 20 or 50 ceramic pieces against the Elven Gambler. Roll two dice. He wins ties.
  Attack anyone in the night gathering and they scatter. Visit by day before they return.
  In older saves leave and re-enter for new night encounters.
- At the caravan Madame Larissa offers a clue for 50 pieces. No clue, no fee.
  South of the Shadow Square fire, the Night Trader restocks [twelve items](ITEMS-RAVAGER.md#scrolls-spellbooks-bracelets-potions-and-fruit-in-the-sequel) each evening.

## Travel and waiting

**Check for [poison](PLAYER-GUIDE.md#getting-started) before leaving.** Timed spells can expire and [PSP](PLAYER-GUIDE.md#psionics) recover.
Torches don't burn down during travel or waits. Check the log for elapsed time.
Doors, stairs, caves, city crossings and magical shortcuts take no time.
Disable **Travel time** to remove these journey times immediately.

| Way | Hours |
| --- | --- |
| Shattered Lands: between neighbours near Draj | 2 |
| across the open desert, one map to the next | 4 |
| over the plateau and through the badlands | 6 |
| the Grey Isles on foot | 2 or 4 |
| the merchants' isle and the ssurrans', on foot or by skimmer | 2 |
| the skimmer: between the other isles, and to the ruins | 4, and 6 |
| Wake of the Ravager: Tyr and Humbleton forest | 2 |
| the caravan between Tyr and the Jann Oasis | 2 days |

Outside combat use Look on a fire ring.

- [Rest](MAGIC.md#resting) eight hours.
- Wait until dawn or dusk. Eight hours or longer counts as one rest.
- Wait one, two or four hours. Short waits restore no spells or health except regeneration from Constitution 20 or higher.

In Wake, paying for a room at an inn starts your rest immediately.
Check [the volcano warning](RAVAGER.md#the-volcano) before resting there (story spoilers).

![Rest and wait choices](docs/fire-ring-menu.png)

## Game speed

Choose a speed under **Options → DOSBox** before the next start.
See [system requirements](README.md#suggested-system-requirements).

### Speed presets by engine

Both DOSBox versions offer the same choices. Recompiled ignores this setting.

| Choice | When to use it | GOG DOSBox cycles | DOSBox-X cycles |
|---|---|---|---|
| As the game ships | Original speed. Walking can be choppy. | 7,000 | 8,000 |
| Faster | Older computers. Expect fewer frames. | 20,000 | 22,000 |
| Fastest (default) | Full party at full speed. | 35,000 | 42,000 |

### Steady pace

Leave **Steady pace** on to keep walking smoothly. On busy maps it skips pictures to maintain speed.
Fights show every frame. Recompiled asks to rebuild after a change.

![Same walk at half speed. Steady pace is on at right.](docs/steady-pace.gif)

## How the party looks

Change race, sex or class in creation to preview [outfits and portraits](OUTFITS.md).
Humans show the active class. Other races show class combinations except thri-kreen, who keep one portrait.
Elves have pointed ears. Half-elves have their own figures. Cilla uses the elf figure after loading or changing areas.

![Humans, elves and half-elves](docs/half-elves.png)

Gear changes show immediately. Thri-kreen show only weapons and shields.
A druid's cape can hide armour and belts. Some figures have little clothing to recolour.

| Look for | Meaning |
|---|---|
| Weapons in hand | Shape and colour show type and material. Check the back for bows and the hip for slings or chatkchas. |
| Circlet | Feather for leather, dark stone for iron, spikes for bone. |
| Colour changes | Armour, cloak, boots or belt. Hair greys with age. |
| Glints or sparks | [Magic equipment](ITEMS.md#icons-and-names). Conjured weapons glow. |
| Shadow or dust | Living figures cast shadows. Walking on sand or dirt raises dust. |
| See-through figure | Hidden or invisible. Detect Invisibility or ready Shadowseeker to see invisible foes clearly. |

![Party with magic weapons](docs/magic-glint.gif)

![A hidden thief becomes visible on attacking](docs/backstab-see-through.gif)

Other people can show different weapons even with the same face.
Look for a mirrored eye for Gaze Reflection and a blue shield for Wake's Serten's Spell Immunity.
On the ground watch for circling blades, thorns, Fire Seeds bursts and Whirlwind's dust funnel.

![Whirlwind in the arena](docs/whirlwind.gif)

## The Grey Isles

**Shattered Lands only. Mild spoilers.** Available in every mod game. Aim for levels 7–10.
Bring a +2 weapon or better to hurt the tunnel guardian.

- Ask Laussa or the sage about the tunnel. Take the eastern ridge opening in the Elven Slavers' area.
  Cross the Far Sands past the salt traders. Follow the tunnel lamps to the merchants' isle. Take a skimmer between isles.
- Rest at the traders' camp, by the tunnel lamp keeper (water nearby) or in the Druid's grove.
  Earn the tribe's trust to use the shaman's fire.
  Rest before the merchants' isle. Neither it nor the outpost has a bed.
- Visit the outpost gate and the market's only shop, the relic trader, by day. Return at night for different encounters.
  Some enemies return. Search containers, junk and skeletons. Complete armour and earn XP for helping people.
- Heed the [tomb warning](PEOPLE.md#the-judge-in-the-tomb). That hard fight is optional.
  Check the Journal under The Grey Isles road and The Grey Isles or [read the walkthrough](PEOPLE.md#the-way-through-the-isles).
  Turning off new items replaces magic finds with plain gear.

![Crossing the silt by skimmer](docs/skimmer-ride.gif)

## The City of Draj

**Shattered Lands only. Mild spoilers.** Win the final battle, even in an older save.
Aim for levels 8–12. Bring spells and +1 weapons or better. Small parties may need to talk their way through.

- Ask the serf in Teaquetzl for directions or go straight to the field drain.
  In the sewers climb the broken pipe leaking green dye.
- Talk, pay or back away from guards. Helping people opens doors. Change leaders to try other race or class replies.
  Killing or insulting a guard turns all guards hostile. Leave through the sewers until night or morning to clear the alarm.
- By day shop with the Obsidian Smith, Fruit Seller and Cloak Seller. The smith and Cloak Seller each have two magic items.
  Search jars and chests. Replace the west wall obelisk's gem to travel there with Llod's Rod.
- Take the east alley to House Tsalaxa's villa. With new items off one treasure becomes Arrows +2.
  Head north for the pyramid. At night fewer guards patrol and you can pass the temple gate.
- Rest north of the Warren Chief in the sewers. Try the wheel or Tari guard for the gate.
  In the pyramid rest with the jaguar keeper or behind the kitchen. No market or villa fires, but a friend in the villa offers a bed.
- Follow the arena corridor to the old pens. The arena fight is difficult and optional.
  Find side stories at a market seller, in the pens and at chapter end. Choices affect each outcome.
  Check The city of Draj in the Journal or [read the walkthrough](PEOPLE.md#the-way-through-draj).

![Draj market by day](docs/draj-market.png)

You can [save normally](#saving-and-loading) throughout Draj and the Isles. [Older saves](README.md#compatibility-with-older-saves) carry over.

## No manual check

Start either game through the Loader to skip the manual word question.
