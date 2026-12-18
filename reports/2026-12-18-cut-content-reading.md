# People and dialogue left out of the two games

18 December 2026 · Reading for a decision · No changes to either game

ElWardoLoco (Preserver Engine) found these loose ends. I checked the script entries against the two GOG installs and compared them with Obsidian Edition at `49da545c`. The references below use the original GPL and region master (MAS) offsets in hex. Coordinates are map squares, counted from the top left. No game files or dialogue dumps accompany this report.

**My first picks are the caravan visitor and the two explicit introductions in the temple.** SSI supplies both sides of those conversations, and they can run without adding a fight or changing quest rewards. I would try El's recorded scene separately, with a save from before the tunnels. Adding an enemy or deciding when someone flees needs a design decision as well as a script change.

Effort estimates cover implementation with the area editor's script writer and creature support (#1041, #1059), plus a targeted playtest in a new visit and an existing save. A small job takes about half a day, medium one to two days, large three to five. Original figure art, new recordings and a full campaign replay would add time. Each row is a separate choice.

## Shattered Lands

| Person | What changes in play | Work and cost |
|---|---|---|
| Caravan visitor 212 | After the victory an admirer comes to the Elven Caravan and recognises the party as heroes. | **Small.** Give 212 a visitor's OJFF and RDFF, name and compatible caravan figure. Keep the existing victory condition. GPL 28 at 52A creates one at (74,95), then orders a walk to (75,15) and registers GPL 36 at 540. MAS 26 at 75 registers the talk on re-entry. No permanent placement. Check the walk, GPL 21 at 3C0 counting visitors and a second visit. The roughly 70 instructions include 20 prints. |
| Undermountain 145 | One more enemy joins the Spider Mage group after the entity dies. | **Medium.** Pick a rank, stats and existing figure for the missing actor. GPL 198 at 1E2 creates 145 at (64,28) beside a group of three 161s and links them at 1FE. Keep that group order. Check hostility and pursuit in GPL 200 at 84A and GPL 205 at 6DD, the GPL 194 check and the end of combat. No new speech indicated. The exact identity and strength are uncertain. |
| Worker 137 | A worker could appear among the labourers. No specific event calls for one. | **Medium.** The six-hit-die record exists in Limbo. Check its figure against the chosen workplace, place one noncombatant, supply a look and decide whether to share another worker's talk. Neither a location nor a job is established. Leave out unless a particular scene needs a worker. |
| Shadow 153 | A second variety of shadow could appear in the Ssurran Ruins. | **Medium.** Reuse the existing three-hit-die record and check its figure. A fight-music entry suggests the ruins, but the table was copied elsewhere. Try replacing one ordinary 154 in a test encounter, with matching hostility, targeting and death handling. Check difficulty and XP before adding any extra foe. |
| Ssurran Tribesman 241 | The party sees the tribe whose arrival Ssovan announces. | **Medium.** Use the existing record and tribe figure. Spawn a small group in free squares near Ssovan in the salt flats on reaching state 3 (GPL 160 at 2CB). Check a return visit, the reunion and hostility. Keep the paths clear and avoid duplicate spawns. Count, squares and any new greetings are choices. |

### Who the temple remembers

MAS 45 at 5, D, 15 and 1D registers the four speakers. No new actors or pictures are needed. These five reads have no matching flag store. Only two clearly mean a prior conversation. Setting all five on first meeting would hide directions or make the party claim knowledge it never gained.

| Flag | Who or what it describes | Suggested connection and check |
|---|---|---|
| 287 | A'poss, 222 at (27,7), GPL 1 | **Small.** Record hearing his account. GPL 64 at 625 enables two ways of citing him to Zeefram, and GPL 190 at 4E6 lets the party cite him to Tynan. Check both orders of meeting them. |
| 288 | Knowing the way to the main chamber | **Medium.** Zeefram, 223 at the front gate (62,96), offers directions while this is clear (GPL 64 at 8E1, reply ACD). Try marking the chamber on reaching it. The answer describes the hall and rubble. There is no evidence for a particular fifth person. |
| 660 | Zeefram, the gate watchman | **Small.** After his account of the wizard, let Tynan, 225 at (109,6), hear what the guard said (GPL 190 at 4CD, reply 513). A look at the guard alone should leave it closed. |
| 661 | Tristram, 224 at (115,79), GPL 170, already in her crystal | **Small.** GPL 190 at 161A gates asking where she is. Reuse the live capture state 596 from GPL 163 at 8C2, which removes 224. SSI already made that substitution at GPL 190 at 1E8F in 1.10. Check before and after capture. |
| 662 | Tynan's explanation of entering the crystal | **Small.** At GPL 190 at 1A20 the repeat question goes to 1791, where he explains activation near him outside the circle. Remember hearing that explanation on the first visit. Check that it can be requested again later. |

Test the four entrances in different orders. Leave the global general-purpose flag alone. The diary's section flags (592–594) are local to its reading sequence in GPL 163. Capturing the two shadows and using the altar have separate checks.

### The 48 unavailable answers

These are menu answers, not 48 missing actors or 48 separate quests. The counts group ElWardoLoco's original findings, before the proposed guard bluff repair. All use existing speakers and portraits except the visitor above. Test from a fresh menu and on returning, including the last goodbye and the scroll arrows. Enabling every answer at once could disclose future events.

| Count | What the player would hear | What needs connecting and cost |
|---|---|---|
| 10 | Why Draj threatens all the free villages, why one village cannot resist, and why the party should unite them before even escaping. | **Medium.** Open the two missing entry answers for the five-answer chain in the arena (GPL 5, region 42, 2Ah). After receiving water, the tied-up prisoner calls uniting the villages a quest worthy of the Veiled Alliance and tells the party to escape (F3A–108E). Tie three Trustee answers in GPL 146 and two in GPL 147 to the appropriate visits in the pens (region 41). This moves the main quest explanation earlier. |
| 8 | Dinos on escapes and Merzol, the Trustee on resting and the aftermath, Gilal's pain at the thought of escape and an unanswered shout. | **Medium.** Restore three entries in GPL 139, one in 146, two in 147, one in 140 and one in 138. Separate before and after the breakout. Gilal's line changes how the player understands captivity. |
| 6 | The psurlons and Cragg discuss whether the party means to use the genie or surrender it. | **Large.** Three each in GPL 167 and 168. Connect the purpose of the visit to the curse and the existing coffin bargain. Check refusal, hostility and the continuing route to the genie. |
| 7 | More on Tynan, Tristram and A'poss, including why the party must carry Tristram. | **Medium.** Zeefram (GPL 64, three), A'poss (1, two) and Tristram (170, two). Audit their local menu switches separately from the five global reads above. Check before and after both captures. |
| 17 | The Wind Druid's hook, the caravan greeting, Mehtar, Chaya, Uskuye, Egrus, a grain seeker, the Hot Springs templar, Ssovan's totem, Teaquetzl's well, Darkhold's First Folk, the Outcast, Kalinin, Demothi, two guard bluffs and a slave's directions. | **Large as a batch.** Trace the enabling local flag and entry for each, one speaker at a time. Group the visitor with 212 and review GPL 215 against the separate Blind One change to avoid doing it twice. The totem answer starts at GPL 160 decimal 6813. No new rewards required. |

**The shadow army needs a separate decision.** GPL 187 at 1CBF reads 271 before the survivor's account at 1CC6. The follow-up at 1D4F leads to the battle description at 1E48. No script sets 271. Telling this story after every victory would credit an army that may never have been promised. A dialogue-only version tied to a verified genie bargain and victory is medium. Staging an army in the battle would be a large new encounter with figures, sides, timing and a test of all victory outcomes. Leave the speech closed until that decision.

## Wake of the Ravager

| Piece | What changes in play | Work and cost |
|---|---|---|
| Danya 216 | The silt giant farmer's wife could return from hunting and explain a route up the mountain to the drakes. | **Medium for advice, large for an escort.** Her RDFF has identity and stats, but the map OJFF is missing. Borrow a compatible giant figure. GPL 118 at B8C and C7E introduces her and explains her absence. Use the otherwise unread 301 at C6D as a possible lead, then place her on a later island visit. Write the actual advice and update her husband's absence answer. A traversable new route would need separate exits and arrival tests. |
| The speaker in the Yuan-ti Tunnels, 455 | A spirit claims to be El and demands his sword and shield. The player hears 22 recorded lines and can ask how he died. | **Large.** MAS 54 at 277 binds the only talk to 455. Supply a record pair and spirit figure, choose a reachable square and story gate, use portrait 83 and GPL 235 with SPCH116–137. Verify the inventory checks, the blank 522 branch at 188, what gets taken or returned and whether a second meeting is safe. Test with and without each relic, speech on and off. No new recording needed for the existing lines. |
| El's Temple mercenaries | The three hires abandon a losing fight and have things to say as they run. | **Large.** MAS 55 at 5B–6B already handles 458–460. Pair fleeing humans 231 and 232 and dwarf 233 with the corresponding figures, keeping portraits 99, 97 and 86. GPL 253 at 36 needs the inclusive range −233 through −231 to reach CE–190. Choose a morale trigger, swap each survivor once at its actual square, clear attack orders and route it to an exit. Check XP, inventory duplication, combat ending and return visits. |

### Seven missing sounds

I found the following 15 literal sound requests. The GOG install has neither a BVOC nor a loose effect for these numbers. The proposed silence keeps the existing timing and avoids suggesting that an unrelated action succeeded. Each substitution is small, with an audition in every listed scene.

| Sound | GPL and offset | Recommendation |
|---|---|---|
| 31 | 142 at 80, 159 at BB7 and 1341 | Leave silent. The inn interaction and beggar's lines give little evidence for a shared sound. |
| 75 | 322 at CE, 268 at 97B, 1 at 5CC | Try award sound 221 once per award. Skip it if the following payment loop already plays it. |
| 88 | 39 at 1EA, 47 at 4B4 | Leave silent. A stock voice would compete with the muffled speech. |
| 89 | 102 at 4, 93 at 80D | Leave silent until a hammer blow fits both scenes. One is the reforging of El's Drinker. |
| 90 | 319 at 2D8, 58 at 564 | Leave silent. A scorpion sting and a broken strap need different effects. |
| 91 | 40 at 1925, 58 at 5C5 | Leave silent pending a short metal snap suitable for both chain and sword. |
| 136 | 1 at 166 | Leave silent. A flute driving off air drakes and shattering needs a distinctive cue. |

This report proposes no placement, loot, dialogue or sound changes in the Loader.
