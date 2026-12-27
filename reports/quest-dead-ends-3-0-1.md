# Quest dead ends and rewards · 3.0.1

Reviewed `claude/second-patch` at `931c2ab3a5905e6f3a6e5e3e6f859919615a47f6`. **All findings are script readings. I played neither game.** I found one unreachable Journal objective, one lost acceptance bonus, one premature promise and four ways a reward can exceed its apparent limit. None establishes that the campaign becomes unwinnable.

## 1. The freed workers cannot join the alliance

**Shattered Lands · Hot Springs · High confidence**

Accept the alliance task at Teaquetzl first. At the springs, show the templar the metal detection wand or defeat the templar and his guards. Try talking to a surviving worker immediately, then leave and come back. The party gets the clearing award but cannot send the workers to Teaquetzl or earn the separate 500 XP per member.

* GPL 183 L177–179 @3223 sets F135. GPL 148 L152–182 @2015–2264 and GPL 153 L140–149 @2336–2395 set F485 and start the departure. They pay 4,000 or 6,000 respectively.
* MAS 35 L1–5 @0–32 routes both worker talks to GPL 128 @60. L14–26 @60–224 ends the talk if F485 is true. L28–35 @226–279 calls @1773 **only if that same flag is true**. There is no intervening write or other incoming talk binding to that routine.
* GPL 128 L114–149 @1773–2403 checks F135 and the first conversation flag F483. L150–173 @2404–2745 leads to the Teaquetzl answer, the only set of F484 and the 500 award through GPL 74 @135. MAS 35 L28–38 @208–288 removes both worker objects on return. The Journal explicitly expects F484 in `dsloader/quests.py` L212–214.

**Smallest repair.** Call the existing recruitment conversation once before sending the workers away when F135 is set and F483 is clear. Cover both ways of clearing the springs. Changing the early greeting alone still leaves a race against their departure. Keep the existing farewell for parties without the alliance.

## 2. Asking for details can forfeit the chief's offer

**Shattered Lands · The chief's daughter · High confidence**

Before freeing the daughter, ask the High Warren Chief about his problem, then for more information. Return from the kidnapping questions without accepting. If Mikquetzl is available, ask about him and then why his worshippers follow him as the last topic on the **outer** menu. Try talking again. There is no need to refuse the job.

* MAS 40 L60 @345 and GPL 120 L28–41 @199–246 select the greeting. GPL 125 L2–7 @1–30 records F440 on entry. L314–322 @4972–5127 enables information L17, terms L22 and acceptance L23. L288–296 @4579–4647 consumes L17. The inner exit @8455–8611 (L550–563) calls @5128 if L22 is still set, clearing it at @5295. With no Mikquetzl topic this alone can exhaust the counted options.
* For the longer route, with Churrr dealt with (F436), ask who took her in the kidnapping menu. GPL 125 L477 and L491–506 @6996 and @7396–7617 enable L19. Return to the outer menu before asking about Mikquetzl. L520–525 @7844–8016 exchanges L19 for L36. L546–549 @8333–8454 clears L36.
* L20–30 @278–711 offers acceptance but omits L23 from the exhaustion test at @663. It closes while acceptance is still possible. On return F440 is set and F449 is clear, so @1438–1685 (L110–127) calls the smaller @4648 menu (L297–313), which has no way to @5301.
* The loss is F479 and **500 XP each** at L332–338 @5301–5369. GPL 117 L55–62 @268–294 can still record the rescue. The successful temple ending in GPL 125 L158–193 @2199–2810 still has its own award. F479 is not a prerequisite for either.

**Smallest repair.** Include L23 in @663. For existing saves, also offer acceptance on return while the daughter is captive, F479 is clear and the party has not refused (F480, @5930). Keep the refusal and post-rescue paths intact.

## 3. The Sultan promises the treasury before the party presents proof

**Wake of the Ravager · The jann and Asim Drac · High confidence in the premature promise**

Return Magnolia, use the allotted treasure picks, then talk to the Sultan again before showing Asim's note. Ask whether there is anything else to do and leave. He offers unrestricted treasure, yet the visit still has the old restrictions. The note remains a way forward.

* MAS 59 L2 @9 → GPL 69 L10–27 @43–112. Stage 4 in global number 46 calls GPL 70 @1. Stage 5 calls its thank-you directly. GPL 69 L64–98 @397–1017 sets the original allowance and stage 4.
* GPL 70 L8–13 @58–286 calls the same thank-you after **every** stage-4 answer. Only the proof answer (L18–40 @335–654) consumes the note, advances to 5 and pays 75,000. Asking about work @655 or taking leave @835 does none of these. L64–69 @1094–1284 nevertheless offers the room and sets F175.
* GPL 69 L397–426 @5475–5665 moves the guards for stage above 4 or the original local permission. GPL 63 L109–117 @665–750 still checks the allowance below 5 for a peaceful party. No decoded script reads F175 to grant the promised access.

**Smallest repair.** Gate the call at GPL 70 @286 on stage 5. Preserve the proof reward and the original limited picks. Test a return both with and without the note.

## 4. Notaku can pay again for the same batch

**Wake of the Ravager · Repeat drake hide sales · High confidence in the stale count, medium in repeated payment in play**

Complete one air drake hide commission. In a fresh conversation bring another air hide, sell it, stay in the main menu and offer the same kind again. The same path exists for fire hides. Check ceramics before and after the second sale. This concerns the later cash sale, not the original 30,000 XP.

* MAS 50 L180 @1222 → GPL 150 L50–52 @400–434 counts hides. L140–153 @1217–1757 loops back to the menu using those cached counts. Fire L316–332 @4114–4259 and air L333–348 @4260–4344 copy the count and choose the repeat routine once bit 128 or 512 of number 86 is set.
* Both callers clear their count only if L17 is true. The first commission sets it at @4915 (L384–385). The repeat sale L390–406 @4928–5179 removes the hides at @5093 without testing the result, sets XP to zero and pays 1,000 times the cached count through @7429 (L587–599, money @7449). It never sets L17. The menu can therefore still offer the sold batch.

**Smallest repair.** Set L17 on successful repeat sales too, reset it before each offer and check removal before paying. A declined sale should leave the option available.

## 5. The false dome can pay the same disarm twice

**Shattered Lands · Gem Fields · High confidence**

Spot the cord on a false dome, successfully disarm it, then attack that same dome or use a pick on it. Pass the detection and disarm checks again. Compare the acting character's XP. There are two such domes, so mark the square first.

* MAS 6 L6, 10, 24 and 42 @46, 90, 217 and 382 binds both tool combinations, look and attack on object −2028 to GPL 164 @1271. Region 6 has two matching ETAB rows, indices 138 and 197.
* GPL 164 L149–170 @1271–1552 checks perception and disarming, changes look and use at @1526 and @1534, then pays 500 through GPL 74 L36–41 @171–193. Neither attack nor the two tool combinations is replaced. No spent-state check protects @1271. The sprung path also changes only those two handlers at @1899 and @1907.

**Smallest repair.** Mark the individual dome spent on success or springing and check it at @1271. Route later actions to the ordinary dome behavior. A single region flag would deny the other dome its independent attempt.

## 6. Calming Asquir can pay again for the same answer

**Wake of the Ravager · Chandelier of Ancestry · High confidence in repetition, medium that it was unintended**

Before finishing the chandelier, ask Asquir where you are. End the talk, speak again and ask about the gray things. After a successful Charisma check, repeat that same question in a new talk while other topics remain.

* GPL 100 L229 @1297 binds Asquir to GPL 104. GPL 104 L3–14 @4–55 chooses the follow-up while the masked topics are incomplete. L61 and L73–77 @406 and @863–966 set bit 2 of number 20. L94–108 @1187–1258 enables the gray-things question **when that bit is set**.
* L209–214 @2999–3019 calls the check and then @5252 on success. L371–376 @5252–5356 ends the discussion and ORs the same bit back in. L495–522 @7156–7346 loads 250 on each success. GPL 27 L28–33 @148–170 awards the speaker and clears the amount. No new information is required.

**Smallest repair.** Remember a successful explanation separately and suppress the award for that repeat topic. Preserve retries after failure and other Charisma checks.

## 7. The first hide is also paid as an extra

**Wake of the Ravager · Notaku's first trade for each hide type · High confidence in arithmetic, medium in intended price**

Offer exactly two air hides on the first hand-in of that type. The item buys the first hide and the offer prices extra skins at 1,000 each. The party receives the item and 2,000 instead of 1,000. With one hide it receives the item and no cash.

GPL 150 L316–343 @4114–4331 routes both hide types to @4345. L349–376 @4345–4734 selects the item, branches on count greater than one and at @4627 multiplies the **entire** count by 1,000. L591 @7449 pays that amount. This is independent of the stale menu in finding 4.

**Smallest repair.** Use count minus one at @4627 only. Leave the later cash-only rate at @5111 alone.

## Leads that need a save before calling them faults

* **Wake · Runner and Notaku's eggs.** Compare collecting the white eggs first with talking through the crack, saying goodbye and then entering the nest. GPL 241 L342–347, 367 @2881–3021, 3145 and GPL 243 L22–30 @395–465 move Runner to (53,71). GPL 244 L46–52 @199–244 sends object −3018 away when Traxiss is present and Runner is close. Region 54 has ten 3018 placements. But MAS 54 L77 @725 also binds pickup of the separate 1703 to GPL 241 L158–181 @866–1056, which now jumps to @5607 to give 3018. GPL 150 L53–54, 465–483 accepts 3018 or 3013 and awards the first bonus. Check whether the separate pickup is usable and whether all ten disappear. I could not establish loss of the entire errand chain. If no egg survives, preserve one accessible pickup. The full-pack fix covers a different failure.
* **Wake · Velden and Notaku.** After freeing Helmine, compare taking a hide to Velden first against handing every carried air hide to Notaku. MAS 65 L23 and GPL 120 L13–27, 31–39, 120–137 require F5 and one −3335, then pay armour and 5,000 after the wait. GPL 150 @4693 and @5093 request removal of all carried hides. GPL 1 L668–677 @4392–4460 supplies more from two drake types. The sale is explicit and another hide may be available. I would test a cleared nest before considering a warning for the last hide.
* **Wake · Generoe's treasure.** Use the stone pick twice on the same patch. MAS 65 L5 @39 binds the pair to GPL 264 L20–42 @132–324. It changes the object's appearance, pays 5,000 and sets F598 without reading it first. Whether the changed object still accepts the pick decides this case. If it does, test F598 before paying.

## Scope and verification

I used the two private installers, both bundled clue books, the private Shattered Lands and Wake walkthroughs and the area guides to check routes and intent. I compared the branch changelog, its archive, `obsidian-edition/GAME-BUGS.md` and 28 open issues. I excluded documented fixes, deliberate refusals, deaths with story consequences and alternative endings. I found no substantiated collision between unrelated quests. In particular, equal numbers in separate games or local variables in separate talks do not share state.

**How to read the citations.** GPL is a game script and MAS a master script. Numbers after @ are decimal byte offsets in the named chunk. Line numbers count top-level commands from 1, including padding and counting a menu as one line. To reproduce them privately, use `dsloader.gpl.load_scripts` on GPLDATA.GFF, then enumerate `gpl.decode(chunk, field_types)` from 1, printing each Op on one line. For Shattered Lands overlay `kalzith.script_chunks(data, champions=True, hay=True, messengers=True)` on the stock scripts. For Wake apply `ravscripts.script_fixed(data)[0]` before loading, then overlay `gifts.script_chunks(gff.read_gff(data), {}, field_types, True)`. These are script builds, without a running Loader. F is a global flag, L within a condition is a conversation flag. Module paths below are relative to `obsidian-edition/`.

**Breadth.** I decoded all 250 Shattered Lands and 350 Wake stock chunks. The repository's `questdraft` found 57 shared-routine calls and 34 direct awards in the first game, 125 and 103 in the second. Several commands can make up one award. I compared all 56 and 74 Journal reward locations respectively with the modified scripts. The Mindhome reward moves from GPL 204 @1486 to @6715 behind F695. I excluded that repaired repeat. I also checked the Journal's opening and ending conditions, alternative endings and repeated flag uses, including the added maps' packed bits. A completion marker alone does not establish that the player can reach it, as finding 1 shows.

**Checks.** The focused unittest run covered `test_quests`, `test_ravquests`, `test_quest_deaths`, `test_isles_quest_order`, `test_isles_way_on` and the Draj deaths, walkout, silk, Chimali, jaguar, market, arena and told tests. 244 passed. Eight Journal window tests skipped for lack of a display. The passing tests include script and layout checks. The added-map tests model such cases as getting the bloom first, curing Toma before returning the cord, leaving the arena and losing a quest giver.

**Limits.** The count covers Journal objectives screened, including individual discoveries, fights and stages. I traced the reported paths by hand. The remaining rows received a narrower check of tracked conditions, reward sites or layout tests. I did not independently trace every reply from first contact to payout for all rows or every unlisted errand. I did not exhaustively test shop buyback, item destruction, companions leaving with items, NPC schedules, map reloads, save migration or the final battle variants. Wake's later campaign in particular has objectives outside its Journal. The counts below exclude unlisted conversations such as Notaku's Wake trades and Asquir's checks.

## Coverage ledger

Each row gives the Journal key, the recorded opening condition if any, the normal completion marker or reward message, and the award site or implementation. A dash means the Journal has no separate opening test. N is a minimum number, B a packed word and bit. Commas between separate markers mean alternatives. The table gives the ordinary ending, omitting death-specific closure text. The last two columns use script @ offset. MAS lists sample starting points found by following static branches, menu targets, calls and event registrations forward from the master scripts to the awards. These paths ignore condition values and include alternatives that may be impossible together. They are navigation aids, not proof of reachability. A range gives the first and last sites in a group. Several consecutive commands can make a single large award.

### Shattered Lands · 79 objectives

| Objective | Opens | Closes | MAS | GPL or source |
|---|---|---|---|---|
| bound-prisoner | — | F26 | 42 @120, 42 @109 | 5 @408/649 |
| semyon-alliance | F30 | F29 | 42 @93 | 5 @3697 |
| arena-ring | — | F783 | — | 5 @7058 |
| gilal | F527 | F528 | 41 @72 | 139 @331 |
| pens-door-east | — | F517 | 41 @511 | 137 @6704 |
| pens-door-west | — | F518 | 41 @519 | 137 @7051 |
| water-pot | — | F522 | 41 @729, 41 @833 | 137 @7885/8229 |
| shipment | F756 | F758 | — | semyon.py L261–276 |
| proper-meal | — | F781 | — | vulture.py L67–75 |
| champions | F759 | F807 | — | 2 @10449 |
| escape | — | F503 | 41 @232 | 137 @1021/1034 |
| chiefs-daughter | F449 | F464 | 40 @289, 40 @72 | 117 @289, 125 @2796 |
| parted-water | — | F466 | 40 @577 | 124 @289 |
| drain-lever | — | 500 XP individual | 40 @553 | 124 @2202 |
| rope | — | F724 | 8 @126 | 210 @54 |
| captives | — | 3000 XP each | 8 @36 | 210 @915 |
| kalinin | — | F268 | 8 @102 | 208 @3066 |
| temple | F616, F595, F596 | F597 | 45 @29, 45 @37, 45 @45, 45 @61 | 170 @219, 163 @1943–2879 |
| notaku-delivery | F581 | N96 ≥ 2 | 7 @21 | 156 @278 |
| notaku-bloom | N96 ≥ 2 | N96 ≥ 4 | 7 @21 | 156 @636 |
| notaku-stinger | N96 ≥ 4 | N96 ≥ 5 | 7 @21 | 156 @1613 |
| oasis-seed | — | F413 | 18 @0, 18 @98 | 109 @2605/3144 |
| hesutu | — | 1000 XP each | 26 @109 | 35 @77 |
| dispatch | — | F247, B238.3, B238.7, B238.11 | 9 @391 | 58 @2390 |
| freed-slave | — | 3000 XP each | 9 @118 | 134 @1651 |
| hot-springs | — | F485 | 35 @16 | 148 @2264, 153 @2395 |
| freed-workers | — | F484 | 35 @0 | 128 @2740 |
| safe | — | F310 | 3 @239 | 71 @6540 |
| mountain-way | — | F185 | 31 @13 | 38 @625 |
| grain | — | F196 | 31 @93 | 39 @7273 |
| vision | — | F753 | 34 @16 | 160 @5985 |
| clarity | — | 500 XP individual | 34 @214 | 166 @3825 |
| geysers | — | F605 | 6 @281 | 165 @1731 |
| false-dome | — | 500 XP individual | 6 @46 | 164 @1547 |
| shimmering-wall | — | F110 | 29 @492 | 17 @347 |
| wyvern-master | — | F64 | 28 @58 | 10 @528 |
| tara | — | F77 | 28 @261, 28 @237 | 17 @1493, 12 @428 |
| cleansing-wind | — | F88 | 28 @261 | 17 @1176 |
| alliance | F135 | F138 | 11 @476, 10 @38 | 183 @3233, 62 @5852 |
| chahl | — | F645 | 11 @476 | 181 @5390 |
| katti | — | N37 ≥ 3 | 11 @476 | 180 @4459 |
| leader | — | F648 | 11 @476 | 188 @5865 |
| fine-shot | — | 50 XP individual | 11 @138 | 178 @1978 |
| grove | — | 3000 XP each | 30 @485 | 198 @726 |
| folk-peace | — | F695 | 30 @220 | 204 @6715 |
| balkazar | — | F34 | 44 @126 | 6 @3033 |
| oasis-cleared | — | F370 | 33 @52, 33 @44 | 91 @170, 92 @4358 |
| isles-road | B178.2, B177.0 | B177.9 | — | areas/sl · Grey Isles |
| isles-toma | B178.2, B175.1 | B178.3, B178.9, B178.10 | — | areas/sl · Grey Isles |
| draj-ylakez | B214.0 | B214.6 | — | areas/sl · Draj |
| draj-basin | B214.7, B179.1, B179.3 | B179.10 | — | areas/sl · Draj |
| draj-golem | B222.11 | B215.5 | — | areas/sl · Draj |
| draj-home | B179.10 | B214.14 | — | areas/sl · Draj |
| draj-grain | B214.8, B221.1 | B221.4, B221.3 | — | areas/sl · Draj |
| draj-pen | B214.12 | B214.11 | — | areas/sl · Draj |
| draj-old-pens | B215.9, B215.6 | B215.7 | — | areas/sl · Draj |
| draj-captives | — | B179.2 | — | areas/sl · Draj |
| draj-tsalaxa | B221.5 | B221.6, B221.7, B221.8, B222.9 | — | areas/sl · Draj |
| draj-count | B222.13 | B223.3, B223.4, B223.0 | — | areas/sl · Draj |
| draj-braxat | B176.1 | B176.6, B176.5 | — | areas/sl · Draj |
| draj-well | B218.5, B174.0 | B174.1 | — | areas/sl · Draj |
| draj-jaguar | B226.9 | B227.7 | — | areas/sl · Draj |
| draj-green-test | B225.0 | B225.5 | — | areas/sl · Draj |
| draj-chimali | B225.5 | B225.7 | — | areas/sl · Draj |
| draj-silk | B218.7, B218.8, B218.9 | B218.14, B219.9, B219.1, B219.2, B219.3 | — | areas/sl · Draj |
| isles-raiders | B189.1 | B229.1 | — | areas/sl · Grey Isles |
| isles-pens | B229.2, B189.4, B189.9 | B189.7 | — | areas/sl · Grey Isles |
| isles-heir | B189.14, B232.3, B187.7, B232.4 | B232.5 | — | areas/sl · Grey Isles |
| isles-chief | B229.6, B229.13 | B229.8 | — | areas/sl · Grey Isles |
| isles-patriarch | B229.12 | B229.7 | — | areas/sl · Grey Isles |
| isles-faces | B229.14, B229.15 | B185.3 | — | areas/sl · Grey Isles |
| isles-flower | B232.3 | B187.7 | — | areas/sl · Grey Isles |
| isles-cove | B187.4 | B187.5, B186.5 | — | areas/sl · Grey Isles |
| isles-helm | B232.10, B233.4, B233.5, B187.12, B185.4 | B232.11 | — | areas/sl · Grey Isles |
| isles-judge | B185.15 | B184.1 | — | areas/sl · Grey Isles |
| isles-toma-cure | — | B232.7 | — | areas/sl · Grey Isles |
| isles-hunter | — | B232.8 | — | areas/sl · Grey Isles |
| isles-peace | — | B232.12 | — | areas/sl · Grey Isles |
| isles-ruler | B185.3, B183.5, B183.7 | B183.6 | — | areas/sl · Grey Isles |

### Wake of the Ravager · 43 objectives

| Objective | Opens | Closes | MAS | GPL or source |
|---|---|---|---|---|
| arslan | F337 | F341 | 50 @982 | 131 @3702/4900 |
| fayina | F325 | F324 | 50 @1214, 50 @124 | 128 @7890, 138 @1508 |
| kalak-statue | F381 | F361 | 50 @1286, 50 @1126 | 146 @1935, 137 @1695 |
| elemental-wards | — | F360 | 50 @843 | 137 @319 |
| tavern-chest | — | F362 | 50 @1134 | 137 @2535 |
| romila | — | 10000 XP each | 51 @206 | 162 @907 |
| hidden-door | — | F393 | 51 @366 | 185 @1933 |
| garden-mistress | — | F188 | 52 @1869 | 322 @298/311 |
| trapped-villager | F730 | F734 | 69 @311, 69 @204 | 324 @2605/3824 |
| chandelier | — | F279 | 60 @187 | 99 @2206 |
| mosaic-puzzle | — | F278 | 60 @187 | 98 @1632 |
| quarrelling-wizards | — | F285 | 60 @25 | 109 @379/384/389 |
| sultans-cart | — | F180 | 59 @307, 59 @276 | 74 @2944/3006 |
| jann-saved | — | F178 | 60 @81 | 110 @1184–1214 |
| dariya-judgment | — | F94 | 1 @237 | 32 @1014 |
| obelisk-tracks | — | F92 | 1 @594 | 39 @100 |
| ptar-key | — | F131 | 1 @845 | 47 @1155 |
| yuanti-hunt | — | F109 | 1 @269 | 35 @4983 |
| humbleton-hostages | — | F113 | 1 @1233 | 37 @501/506/511 |
| dmitri | — | F104 | 1 @261 | 34 @1556 |
| wall-tracks | — | F530 | 54 @353 | 236 @2913 |
| tunnel-branch | — | F537 | 54 @113 | 237 @1116 |
| tunnel-halflings | — | 30000 XP each | 54 @364 | 238 @4126 |
| surrakina | — | N126 ≥ 2 | 55 @9 | 254 @3752 |
| temple-prisoners | — | F138 | 55 @9 | 245 @1579/2223 |
| flayer-prisoner | — | F224 | 58 @30 | 86 @4270 |
| flayer-lab | — | F226 | 58 @748 | 87 @3768 |
| flayer-chemicals | — | F231 | 58 @840 | 87 @4498 |
| gas-vial | — | F248 | 58 @1121 | 91 @2995/3000 |
| yiss | — | F274 | 58 @908 | 95 @1200 |
| elder-brain | — | F253 | 58 @1132 | 91 @5102/5115 |
| giants-field | — | F306 | 99 @215 | 119 @2352 |
| drake-armour | F311 | F312 | 65 @161 | 120 @673 |
| generoe-treasure | — | F598 | 65 @39 | 264 @293 |
| acolyte | F585 | F584 | 65 @17 | 264 @1545 |
| beastheads | — | F588 | 65 @193 | 260 @1999 |
| cloud-plank | — | 3000 XP each | 66 @113 | 1 @1189 |
| cloud-rod | — | F6 | 66 @124 | 1 @1767 |
| wind-flute | — | F2 | 66 @102 | 1 @4547 |
| drake-flute | — | 30000 XP each | 66 @102 | 1 @486 |
| sunken-rocks | — | 15000 XP each | 66 @575 | 1 @4145 |
| helmine | — | F5 | 66 @113 | 1 @1487–1547 |
| prosser | — | F483 | 62 @184 | 233 @334 |
