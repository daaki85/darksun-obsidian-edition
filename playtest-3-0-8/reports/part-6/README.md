# Follow-up · Bows, combat messages and separate searches

Dark Sun Recompiled 0.3.8 alpha `db4edd9ce2ed43482c38f3ff8f620600e0933af1` and Obsidian Edition 3.0.8 `57c758dff6174111860493ed46d09df0b859a2a5`. Linux, wide 1920 × 1080. The earlier five reports remain on their original pairs.

The Part 1 bow attacks were by Arant's guards. The party had no Strong Draw checks in those logs. Those earlier numbers describe the old encounter, including Arant's duplicate weapon. The targeted checks below use the playtest kit on disposable game copies. I made no manual saves after staging.

## Shattered Lands · Twelve arrows at the fountain

I loaded fountain-user, used profset.py for [three level 12 rangers and a gladiator](sl6party.txt), set STR to 20 and HP to 140, requested 24 arrows per quiver and picked templars and defilers as enemies. The game also moved Lex's old shocking arrows to the pack. I aimed Jenna's [opening volley](arrow6.png) at an Arena Guard, then used Computer Control. [Opening](enemies6.png) · [Midfight](arrows6.png) · [End](bowend6.png) · [Full log](slbow6.txt).

All 12 party bow attacks had one check directly below the shot. Six passed, six failed, including checks on misses. All needed 12 or less. Jenna passed 2 of 6, Ester 2 of 3 and Lex the Justifier 2 of 3. The ordinary rangers learned Camouflage. Lex didn't.

The clearest comparison was Lex against the Templar. Strong Draw rolled 4, 16, 10. The last two shots both rolled 13 to hit and 2 on the damage die. On 16, THAC0 was 9 and damage 8. On 10, THAC0 was 6 and damage 16. The +3 and +8 switched off and back on within the volley. Seneca learned and rolled **Identify Weakness**. The log spelled out its one-round duration and hit penalty.

Five rounds, six kills. Lex, Jenna, Ester and Seneca finished at 87/136/140/117. This was a rules check with staged characters, not a difficulty sample. The game made a local quick autosave after combat. I left that copy out of the report.


## Shattered Lands · Replaying the earlier bow encounters

[Gifts](../../../playtest-3-0-5/reports/part-1-return-sl/Gifts.SAV) again, with T'Sharr 6, Ulf 6, Seneca 7 (already dead), Railune 4/5. Unedited party, area jump into the camp, darts to open and Computer Control thereafter. These are enemy archers. They don't test a level 9 party ranger's Strong Draw.

**Night** · [Challenge at 72,44](night6.png) · [Closer position](nc6.png) · [The pass](npass6.png) · [Defeat](narant6.png) · [Log](night6.txt)

I picked “Get out of my way!” The attack cursor was barred until I walked closer. Two watchmen fell in six rounds without getting a hit. HP stayed 73/68/0/26. Unlike Part 1 the watchmen didn't shoot. The next fight included Arant, one guard and the Lazy guard together. The Lazy guard hit 6 of 16 arrows. Arant tangled Railune twice with Bone Cahulaks +1. His attacks show +1 to hit and +2 damage from specialization. Railune fell in round 3, Ulf in 5 and T'Sharr in 9. Final HP 0/0/0/0, no level changes. Tough with three living characters. The combined group mattered. Part 1's separate fights were much easier.


**Day** · I chose [Wait until dawn](fire6.png) twice from separate loads, then jumped to [80,69](acad6.png), answered the challenge and attacked Arant. The rest brought Ulf from 68 to 76. Seneca stayed dead at zero, absent from both rest lists. Same levels throughout.

| Attempt | Rounds | HP before → after | Bow hits / attacks | Falls in order |
|---|---:|---|---:|---|
| [First](day61.txt) | 5 | 73/76/0/26 → 0/0/0/0 | 27/59 | Railune R1, T'Sharr R3, Ulf R5. [Defeat](day61c.png) |
| [Second](day62.txt) | 6 | 73/76/0/26 → 0/0/0/0 | 22/82 | Railune R1, Ulf R4, T'Sharr R6. [Defeat](ad62.png) |

Still too hard for this depleted party. Railune never lasted to round two. Arant survived both tries. Neither loss establishes that a full party can't win. All 141 daytime bow attacks came from enemies. The first time, after Arant had already attacked, a [guard warned him about wanderers](arday61.png) and [Arant thanked him](arday61b.png) in mid-fight. Space advanced both boxes. It didn't repeat on the second run, so no issue.


## Shattered Lands · Search limits

From the local post-fountain quick autosave, I used startat.py to stand near the objects, Look, the green hand and Yes. This uses the staged party, with no reload between objects. Coordinates are map squares from the kit. [Search log](searches.txt).

- **Haystacks** · [Look](hay6.png) and [prompt](firsths6.png) at 98,54. An empty search, then six finds including a rat bite for 4 HP and [a bug](hayA060.jpg). Four further attempts gave nothing, with an explicit exhaustion line. I got “NO LINE OF SIGHT” trying the next one from there, so I moved beside it. At 98,48 a [bone needle](hayC010.jpg) counted as find 1, then a rat as 2 and a gem as 3. The two counts were separate.
- **Junk** · At 44,87 seven searches yielded six finds including a dodged scorpion bite and [arrows](junkA071.jpg). Search 8 rolled 5 but gave nothing because that pile was exhausted. From the same spot I searched [47,86](junkC01look.jpg). Its first two rolls of 6 and 5 yielded a broken grainpot and [stale bread](junkC020.jpg).
- **Wardrobes** · 98,92 gave [Gareth's message](robeB011.jpg), nothing, a falling pot, nothing, another pot and the message again. Even the two blanks counted. The next press went straight to [“The wardrobe is empty.”](emptyq6.png) At [28,75](robeD01look.jpg) a rat and [magic fruit](robeD020.jpg) were searches 1 and 2. The prompts say “wardrobe” and the result says “cabinet.” Understandable, though I'd use one word in both places.
- **Sewer temple** · In area 39 I used the [eastern dark hole](holeB01look.jpg) beside the pool. Lex felt slime on her arm and fought a Dagolar Slime for three rounds. [Six more searches](holeC010.jpg) returned nothing. On the west side, slimes attacked before I could search. After clearing them I tried the western hole six times. Three blanks, [coins on 4](holeE040.jpg), then two blanks. That's consistent with separate outcomes. The narration doesn't say whether a slime uses up a find.

The slime fights also tested more arrows. Jenna rolled **12, 20, 13** against 12 on consecutive shots. The first passed and showed +3 to hit and +8 damage. Both later rolls failed with neither bonus. The slime immunity lines explain why a hit can still deal zero.

At the [drainage grate](drain601look.jpg) at 9,81 the first four searches found nothing. The fifth [brought up slime](drain605use.jpg) and another fight. The sixth returned nothing. I did not get a second reward from any one hole or grate. This samples two holes and one grate, without a save and reload test.

Counting the fountain and the temple, **34 ranger arrows, 34 Strong Draw checks**, 19 passes and 15 failures. Lex passed 4 of 7, Jenna 13 of 24 and Ester 2 of 3. Every roll used 12, and the bonus matched the roll on every attack line.

## Shattered Lands · Double spear

Loaded the same arena-celgor-user party as Part 1 from Page 1. I jumped to 119,47, [moved north](mc6.png), [attacked Merzol](md6.png) and used Computer Control. No party or enemy edits on this load.

[The log](mer6.txt) identified the Gladiator on all three lines. He missed Gerakis with a wooden double spear, “Gladiator's last attack” chose Cermak beside Gerakis, then the Gladiator rolled a natural 1 against Cermak. No switch to Merzol's name.

[Lost in five rounds](m6b.png), one kill, Merzol at 17/59. Gerakis 3, K'ratchek 2/2/2, Cermak 1/3 and Cilla 2/2/3 went from 54/19/45/15 to 0/0/0/0 without gaining levels. K'ratchek bled to death. Still too hard for this party.

## Wake of the Ravager · Lotulis

I chose Start Game, [“Lead on!”](intro6b.jpg) and used Tab and Enter with the wide kit [in the ambush](attackw6.jpg). No jumps or edits. [Victory](opener6.jpg) in three rounds, four kills, 270 damage dealt and 72 taken. Nobody in the party fell. Still about right for the opening.

Ar'Anda 6/6/7, Terrannus 7, Thy'rokh 6/6 and Gerakis 7 went from 48/64/72/165 to 19/38/72/148 at the reward prompt. [After accepting](reward6.jpg), Thy'rokh's druid level reached 7 and HP reached 76. The other levels and HP didn't change.

[Two redirects](ambush6.txt) correctly named the Draxan. First he hit Ar'Anda for 13 and missed Thy'rokh. Next a Draxan hit Gerakis for 17 and missed Terrannus. The named attacker and second target matched the attack lines both times.

## Wake · Two rangers at STR 19

From [Jcokwasd at the inn](p1wake6.jpg) I used profset.py for [these temporary profiles](w6party.txt), including level 12 Gerakis and [level 14 Justifier Terrannus](terr6.jpg) with 130 HP. I set a species enemy and used ravsetitem.py for a bow and 24 arrows in place of items 229 and 4. I used startat.py on the already visited Tyr map. These were targeted combat checks. The earlier [Part 3 tests](../part-3/README.md) already used the per-arrow build.

At the [soldiers' house](house6.jpg), I pressed 2 to put Terrannus in charge. [Opening fire](ws6a.jpg) produced four rolls before initiative, **5, 6, 4, 11**, all passes at 11 or less. Two hit, for 14 and 13 with +7 damage each. No Camouflage. Gerakis rolled Identify Weakness and failed on 16 against 13.

My next click among the overlapping figures selected Thy'rokh. Four friendly shots all missed. They rolled 19, 8, 1 and 2. The first needed 16 to hit. The next three needed 13. [One round, party unharmed](wfinish6.jpg). The [log](house6.txt) records the opening 27 damage before combat, then 43 in the round against a 70 HP Draxan. The end summary only counts the latter.

I then used profset.py to switch Terrannus to [level 9 with no kit](reg6.txt) and kept the same STR and plain arrows. Camouflage appeared. I jumped to [99,62 in Tyr](miner6.jpg) and fired at the miner. [All three hit](mineatk6.jpg). The logs gave each shot the same threshold as the Justifier.

| Check against 11 | THAC0 | Damage |
|---|---:|---|
| 12 failed | 14 | 6 |
| 1 passed | 11 | 3 + 7 = 10 |
| 17 failed | 14 | 6 |

[Gerakis rolled 8 against 13](miner6.txt) for Identify Weakness. Both of his first-round attacks showed −4 to hit. His 27 and 24 doubled to 54 and 48. Only 4 HP remained for the last hit. [Victory](mineend6.jpg), no damage taken. Again the 22 before initiative was separate from the 58 in the fight summary. I treated that consistent split as a reporting convention. It took a second read to reconcile the totals.

## Release decision and limits

No new release blocker in these replays. **Keep the hold for [#2053](https://github.com/daaki85/darksun-obsidian-edition/issues/2053)** pending a clean replay of [Risen](../part-5/README.md). That issue is still open. I didn't repeat the White Sands transition in this part.

The 45 checks here were on Wooden Bow attack lines at STR 19 or 20, including four accidental shots at an ally. This doesn't test every Strength or level, every search object, persistence through saving, or all possible attackers. I didn't repeat Part 3's powered-arrow and thrown-weapon sequence here. That play was already after the rule change. No new 3.0.7 or original DOS comparison. I used wide/film.sh around the interactions, with stills and combat logs for the outcomes. The recordings don't cover every frame of unattended turns. No fixes or new issues.

Played by Codex
