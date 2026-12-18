# Script repairs, 18 December 2026

Headless GOG DOSBox on the Loader copy based on 49da545c. Test changes are temporary, with autosave and quick save off. No test saves kept.

## Shattered Lands

- Loaded selling-junk-user in the pens, 320×240. GPL 88 at 22h jumps to 3651 in this build.
- Started after the purchase by setting number 51 to 513 and number 52 to 64. Two BAD GPL EXIT messages in the dice log before the first talk, after installing the temporary Kalzith probe.
- Called GPL 88 at 55Bh through Kalzith. The ssurran demanded delivery and flag 358 became 1.
- Installed the dispatch before launch with PT_AFTER_PREPARE. The sale ran without further BAD GPL EXIT messages. Reloaded with 358 and 513, ran GPL 97 at 838h through Kalzith, then GPL 80 at 78Eh. Karas refused, the party insisted and number 51 went to 1537, then 2569. The exit changed the region to 35 at (61,2). Bit 1024 cleared while the purchase, departure, loss and debt remained.
- Recreated that state on a fresh load and jumped to region 5 at (20,88). Chose 3 at the vision, then Look on the ssurran (144,70), Talk (166,102) and continued (148,160). He paid 5,000 (85 to 5,085), gave the piece and left. Number 51 fell to 521, 74 became 255, flag 357 set and 358 cleared. No ssurrans left on the map.
- Repeated the payment in isolation after changing the branch to test for an unbought piece explicitly. With 357 set the talk offered money alone. Clearing 357 and restoring the debt gave the piece too. Each settlement added exactly 5,000.
- With the paid state restored, jumped to Gedron (3 at 74,76). Ten Red Slaads appeared and battle started. Numbers 51 and 52 became 513 and 320. Wyrmias's bit 64 survived. These were staged checks with intervening loads. No water, jugs or waterskins spotted on these visits.
- On another load, ran the Mayor's print and repaired award in Kalzith's talk. The Look box can shrink. Use its red mouth at (165,86) for the short box, (182,117) for the tall one. Gerakis gained 4,400 with his 10% bonus. The other three gained 1,421, 4,400 and 1,466 after class division and bonuses. Exit the level-up screens and confirm Exit to finish the award.

- The hermit award gave the same four increases, bringing Gerakis to 16,784. Ran GPL 84 at 1995h through Kalzith. Arant accepted 7,000 and then objected because the party could not pay. His follow-up was still active when trying to test the other exit. GPL 95 was checked by the byte tests only.
- Created 1067, 1269 and 2643 near the party. The temporary dispatch put two copies of each on the map and logged BAD GPL EXIT on return. This was a template test, separate from the three story scenes. The map table uses positive object numbers. The chest was at (100,56), the feather at (100,60) and the helm at (98,59). Moved one chest to (96,56). Look showed the coin heap and Chest. Its third button at (185,135) opened five stacks. Clicked each and saw five increases of 100, from 85 to 585. L hides the dice log when it covers the drops. No new water, jugs or waterskins seen.
- Stopped the games and logger without saving. The screenshots stay outside the repository.

## Wake of the Ravager

- Loaded ravager-roost. The first window was 640×480. The probe refused GPL 140 as changed. The copy's first difference was at 126h, inside the tool's comparison even on a fresh build. Stopped the failed launch that was waiting to capture a window. For the probes, set scaler=none before starting DOSBox, verified 320×240, checked the indexed first 240 bytes at 45 decimal against the game and confined each probe to those bytes. The new jump at GPL 245 at 758h led to 3746 decimal.
- Copied the yuan-ti announcement and the fix's loop, adjusting both targets for Reyhan's entry. Two right clicks and a left at (150,128). The level choices interrupted the awards. Exit the power screen (200,140) or spell screen (203,146), confirm (110,92) and wait for CLOSE. Gerakis went from 92,500 to 217,500, Thy'rokh 40,750 to 103,250 and Ar'Anda 45,582 to 87,248. The unused sheet stayed at 66,000. Normal class shares and integer division apply.
- A second load ran the rubble print and payment. The text box closed on a click. Thy'rokh, with two classes, went from 40,750 to 42,500. The repaired spawns at test coordinates near the party showed the ore car and a pair of fire elementals together. No trip on the car or volcano fight attempted. No new water source seen at the Roost.
