# Part 3 · Changed rules, places and controls

Obsidian Edition 3.0.8 `9aede58384077619f46affe23532d5bee0a03117` and Recompiled 0.3.8 alpha `4c52c535e49f7ec256a975e58a498b3eab173cfa`, Linux, 1920 × 1080 wide.

I used the wide kit and separate copies of both games. Wide statistics enabled from the second Shattered Lands launch after the new README arrived. Only the rules under test were staged. Staged fights are unsuitable for a balance verdict on the ordinary party.

## Shattered Lands

### Keys and shadows

From [the gate save](../part-2/sl/Garn.SAV), J opened the journal. [Talks](sl/sjour0.jpg) held the announcer's call and Celgor's words, [Quests](sl/sjour1.jpg) was empty and [J closed it](sl/sjour2.jpg). Pressing keys rapidly during startup was less reliable than waiting for each page. [Calendar](sl/sck0.jpg), [world map](sl/sck2.jpg) and [Keys](sl/sck4.jpg) opened and closed with C, O and K. The first two games accepted Jcokwasd as a save name in Part 2.

I set the clock with gameclock.py at the arena gate. [08:00](sl/bone8.jpg), [noon](sl/bone12.jpg), [17:00](sl/bone17.jpg) and [21:00](sl/bone21.jpg). Short shadows at midday. The separate spikes made long shadows across the sand in late afternoon. At night the arena was dark blue. No break in the fence visible. I sampled four times instead of watching continuously.

### Proficiencies and Arant on the new build

New area 4 from Garn. I jumped to 79,71 and then next to Arant at 82,67. For this test I used profset.py to set [classes, levels, one specialization, a ranger kit and species enemy, HP and PSP](sl/profiles.txt). Aticus was briefly a Stalker before I made him a Justifier. No save. I attacked Arant and used Computer Control. WASD didn't walk in battle. A toggled animations and W waited. W and D walked outside combat.

[Arant's card](sl/arlook.png) now shows the bow and +1 cahulaks. [At melee distance](sl/arclose.png) he received +1 to hit and +2 damage for specialization and tangled Garn. With Greenbright gone, the numbers are clearer. The tangle line names the save threshold and says that the next turn is lost.

The Justifier's learned list omits Camouflage. Alertness rolled 11. Aticus got +2 initiative in rounds one and two and lost it in round three. Seasoned Hunter showed +2 in the damage calculation. Garn rolled 4 for Armor Skill, failed Arena Acting on 18, passed Identify Weakness on 1 and Tactics on 6. The log explains the round limit and cost before the first attack. The dice log changes from the skill announcement to the arithmetic on each hit.

I opened the connected Loader's Options, Rules and characters, and switched [Proficiencies](sl/rules2.jpg) [off](sl/optoff.jpg) and [on](sl/opton.jpg) during the fight. The check mark changed and combat continued. I couldn't verify every active modifier was removed and restored.

Seneca passed Tumble on 13 against 15. The −4 was visible and the natural 20 still hit. [The staged party lost](sl/arfinal.png) in 11 rounds, with one kill, 44 damage dealt and 600 taken. [Combat log](sl/arant.txt).

### Grey Isles and the lantern

From the Outpost save I used area jumps and set the clock to noon. Khamarr, Alura, Finster and Zertus started at 66, 122, 36 and 67 HP. I used Computer Control.

* [Red horror](sl/redyard.png) at the yard. [The fight](sl/fredend2.jpg) cost 80 HP for 102 dealt. The kill came in round five, then an initiative roll without an enemy. The summary counted six rounds. [Finster had 4 HP](sl/redend2.png). Dangerous and winnable. The red body stood out clearly without a cast shadow.
* [Silt spawn](sl/spawnbegin.png) further west on the same outing. [Six kills in two rounds](sl/fspawn3.jpg), 54 dealt and 7 taken. Finster went down and came back at 1. Alura took five with the +2 trikal. [After](sl/spawn3.png).
* I set the cliff lantern save to 22:00. [Before](sl/lit3.jpg) and [after holding Right](sl/slmove4.jpg). [Movement samples](sl/fslmove.jpg). The pool of light followed the party past the cactus without leaving a bright patch behind. The capture shows discrete steps. I can't judge small frame delays reliably on this software display.
* [White horror at the cove](sl/fcove7.jpg). I jumped from the cliff to the cove at night and walked east until the silt boiled. The pale tentacles were distinct on the darker ground but very close in color to the silt. [The party got surrounded](sl/cove7.png). T'Sharr, Ulf and Railune with one companion already down [lost in four rounds](sl/whiteend.png). Two kills, 79 dealt, 163 taken. I would warn a wounded party off. Two sections went down, and this loss with three active characters doesn't establish that a full party can't win. [Log](sl/isles.txt).

### The slave pens

[First visit](sl/penskur.png) via a jump from arena-celgor-user with the original party and HP. Gerakis attacked Legcrusher below the banners before initiative, taking 21 of his 50 HP. The long sword changed from 1d8 to 1d12 for a large target. [A guard sounded the alarm](sl/legturn.png). I used Computer Control from [Cilla's turn](sl/legfirst.png). Kurzak hit Cilla for 5 with Shadowseeker and 12 with his offhand long sword in one turn. The +1 Ravager bonuses and +3 mastery were easy to follow. Cilla fell and got back up at 1. K'ratchek killed both enemies. [Another alarm](sl/legfight.png) after four rounds, 88 dealt in combat, 22 taken. Fair for this party with the first blow. I wouldn't put a 15 HP character next to Kurzak again.

[The return fight](sl/legguard.png) was much worse. I accepted the alarm and let Computer Control continue. Guards with specialized clubs, archers shooting down the corridor, a templar with Crusader on his lotulis and paralysis on Cermak. One kill, 52 dealt, all 112 remaining HP lost in three rounds. [Defeat](sl/legclose.png), [log](sl/pens.txt), [source save before the jump](sl/Arena.SAV). Overwhelming head on. This was an attack on the prison staff in full view of reinforcements, so I wouldn't tune down Kurzak or Legcrusher on this evidence.

From [the rack save](sl/Rack.SAV) the Trustee was at 112,51. I moved the party to [96,46](sl/sem1.png), set flags 758, 32 and 52, and saw him at 91,61 and then 111,87. Flag 53 was still zero. No remote opening message. I jumped to 111,86 and got [his announcement](sl/dinos1.png) and [200 XP for Gerakis](sl/atdinos.png), 220 with his bonus. [Cermak's spell screen](sl/dinopen.png) appeared during level up. I sampled the route and saw him wait. I didn't continuously track every corner.

I clicked Exit without choosing a spell, saw [the confirmation](sl/dindo.png) and confirmed. [The bars were gone](sl/dinoenter.png). The route helper didn't get the party across the threshold from 111,86 with the party bunched up. I verified the opening visually.

On [semyon-rack-user](sl/Semyon.SAV) I jumped to 97,47 and set the two find flags 758 and 32. [The crate answer was present](sl/semtalk.png), the old shipment question and the gem question absent. “Have you heard anything useful?” is still there and reads very much like the removed “Seen anything useful?”. I chose 3, got [the answer](sl/semans.png), [250 XP each](sl/semxp.png) and [the new menu](sl/semafter.png). The log gives 137 on each of the four two-class sheets. [Repeat talk](sl/semtwice.png) and [log](sl/talk.txt). No second reward.

### Pick installer

Clean local Recompiled configuration in a separate display. Linux source build, with the matched mod, the project's unpacking tool, Python and innoextract made available beside the executable. I used Linux's Zenity chooser. Without it [Pick installer](picker/pick1.jpg) returned to the picker as documented. I also saw the missing-tool warning before putting the release helpers in place. These were local setup problems.

[Shattered Lands chooser](picker/pick7.jpg), [folder remembered](picker/slfolderok.jpg), [unmodded menu](picker/slpicked4.jpg), [Start Game](picker/slpicked5.jpg). For Wake I used the private repository's joined installer. Cancel returned to the list. After correcting a mistyped destination, extraction reached 100% and [both Launch entries appeared](picker/wakepathok.jpg). The installer dialogs use their own size. I used 1920 × 1080 for play. I didn't test a downloaded binary release or Windows.

### The tunnel bend

From the Semyon party I jumped to area 0x16 and walked toward 63,59. [Earth elemental](sl/wallstep.png), [after several exchanges](sl/wall2.png), [defeat](sl/elemend.png). [Seven rounds](sl/earth.txt), 176 taken, ten dealt. Even a 44 damage roll counted for nothing. The log explained that +2 or better was needed. Balthbeorn's +1 cahulaks could hit but couldn't hurt it. Cenna's poison did ten on a failed save. Effectively hopeless for this equipment on automatic combat, even though a party with stronger weapons or spells may be fine.

### Two great axes

[Gerakis from the arena](sl/Arena.SAV), using kitset.py for level 9 Brute and giveobj.py for objects 2659 and 229. I moved the weapons by clicking each item and then its new slot. With the gythka still in place I got [CANNOT USE TWO HEAVY WEAPONS](sl/brhands3.jpg), including the final S. Removed the gythka. [Bone axe alone](sl/breq3.jpg) in the left hand, then [metal right and bone left](sl/brpair0.jpg). THAC0 16 and 19. The single axe's +13 damage became +11 with two. The playtest procedure excludes saving after a kit or item edit.

I jumped to the pyramid, approached an [Elite Guard](sl/brwalk.png), and attacked. Gerakis used a sling at range, then [swung both axes](sl/brfight.png) in melee. Rolls 13 and 4 missed. [The log](sl/axes.txt) showed −5 and −7 for two weapons plus the bone penalty. A Flame Strike and two sword blows left him on 8/54. I stopped during the fight. The obsidian golem wasn't present on arrival.

## Wake

I played a private copy of the files extracted by Pick installer, with the same matched mod on a separate display. [Load menu](wake/w3slot.jpg), [back in the inn](wake/roost3.jpg) on the Part 1 save. [Journal](wake/wjour.jpg), [calendar](wake/wcal.jpg), [world map](wake/wmap.jpg) and [Keys](wake/wkeys.jpg) opened on J, C, O, K. Each closed on the second press. The calendar showed Octavus 16, matching the log panel.

Set ravclock.py to 22. [Inside the Roost](wake/wrmove0.jpg) the walls, rugs and beds remained warm colored. [Street after a jump](wake/woutside.jpg). The street was dark blue, the same rug and bed still lit. The party was hard to see in the far right room under the log panel. I closed the panel. Short presses in that room produced little visible movement. In the street I held [A](wake/wstreet0.jpg), [W](wake/wstreet1.jpg), [S](wake/wstreet2.jpg), [D](wake/wstreet3.jpg) and [Left](wake/wstreet4.jpg). The party moved along the street. No obvious trail at the lit wall. I walked from 88,79 [east to 98,79](wake/wfeyst.jpg) without seeing the Great Feyr.

### Wake proficiencies and the Brute

I used profset.py on the inn party to make [these four profiles](wake/party.txt) including higher levels and HP. I used ravsetitem.py to put the great axes in Gerakis's pack, and to give Terrannus a bow and 24 arrows. [Pack](wake/waxinv.jpg), [bone axe](wake/waxeq0.jpg), [metal refused in the left hand](wake/waxeq1.jpg) with the full message readable, [pair accepted after swapping](wake/waxfix2.jpg). No save after the edits.

I jumped into the [soldiers' house](wake/wguard.jpg) on an already visited Tyr map. Attacking from a distance with the axes produced a barred pointer. I switched leaders and fired. Terrannus the Justifier got separate Strong Draw checks on three successive arrows, all against 11 (19 − 8). An 8 added +3 to hit and +7 to damage for 15 total. A 20 failed and he dealt 2. A 4 passed, but the arrow missed. Camouflage wasn't on his list.

In [combat](wake/wcombatkeys.jpg) A switched animations on, W waited and no key in WASD took me walking down the hall.

[Two Draxans fell](wake/wopt2.jpg) in two rounds via Tab and Enter, 123 dealt and 71 taken after the opening shots. [Log](wake/draxans.txt). Tab offered both axes. The right axe rolled 15 and killed the wounded target before the left was needed. Ar'Anda hid successfully, moved silently and backstabbed for 30. In close quarters the next turn she couldn't hide, and Tumbling rolled 7 and improved her AC by 4 for an attack. Alertness added 2 to Terrannus's initiative twice. I opened Loader Options as the fight ended and switched Proficiencies [off](wake/wopt0.jpg) and [back on](wake/wopt1.jpg). This verifies the control while playing, with no claim that every active bonus was cleared.

**Player thri-kreen** counted as large in both games. Kurzak hit K'ratchek with Shadowseeker for 1d8 instead of 1d6 in [the pens](sl/pens.txt). A Draxan hit Thy'rokh for 1d12 instead of 1d8 here.

### Spike Growth

I gave Thy'rokh five level-three priest slots, opened Use and cycled to [Spike Growth](wake/wthorn0.jpg). I clicked [two ends of the line](wake/wspikecast0.jpg) across the corridor, [cast it](wake/wspikecast1.jpg) and [walked the party through it](wake/wspiked.jpg). [The log](wake/spikes.txt) separates each 2d4 roll and save. Thy'rokh and Ar'Anda saved but took 8 and 5. Terrannus and Gerakis failed, took 7 and 4, and got Lowered Movement. Both effects ended. I didn't measure the move allowance on a combat turn. The repeated “lasts” lines name three different durations before the fourth roll. It was hard to tell which was the duration of the patch on the ground.

### The missed magic arrow

At 99,62 in Tyr I made Terrannus less accurate (STR 9, DEX 4) and gave his stack of arrows power 189. I replaced Ar'Anda's sling with throwing daggers +5. [Two hits then two misses on a miner](wake/wmiss0.jpg). [End Turn](wake/throwturn0.jpg) let me pass to Ar'Anda. [She closed in for a backstab](wake/throwhit0.jpg) instead of throwing. I moved hand weapons into the packs with the scene tools, raised the miner to 400 HP to prolong the fight and stepped back. The log still called a close hit a Longsword +1 after the change to the pack, so I wouldn't draw conclusions about ordinary play from that equipment swap. Alertness was gone in round three.

A [thrown dagger](wake/wthrow4.jpg) rolled 16, dealt 6 (1 + 5) and produced no Thorns of Binding save. The subsequent [volley that hit](wake/miss4.jpg) did bind the miner. There were intervening melee attacks between the misses and the throw, so this doesn't settle the immediate handoff.

[First test log](wake/miner.txt). I then reloaded the after-ambush save and staged the miner encounter again. In preliminary attempts I got a bare-handed attack at close range and an arrow hit from farther off. For the decisive roll I gave Gerakis a bow and one arrow with power 189, set STR 9 and DEX 3, and used the playtest memory interface to set his THAC0 to 31 so that only a 20 could hit. Ar'Anda had throwing daggers ready but didn't need them. [Aim](wake/bowforce.jpg), [miss on 4](wake/finalarrow.jpg), [Thy'rokh's target](wake/wtarget2.jpg), [after](wake/wcatch.jpg). The miner missed an opportunity attack when Thy'rokh moved back. The next party attack was the thrown obsidian chatchka +1. It hit on 8 for 6 (3 + 3). No binding save, paralysis or spell damage. [Last sequence](wake/throw.txt). No save after any of these edits.

## Additional Shattered Lands scenes

For figure checks I used a separate export of the Part 3 commit and the same Recompiled binary. The changes in this disposable setup were to guarantee the black horrors at the street pack nearest 62,62 and the wall-walkers in the tunnel, and to let the pyramid's existing escape prompt start without finishing the basin. No change to enemy stats or art. Two earlier versions of the pyramid setup were rejected at launch with the missing maps warning. I discarded those runs and kept the normal fight actions and loot. This warning was specific to my setup. No game files or altered maps are in this report.

[Six black horrors](sl/blackgo.png) on the street. Their blue highlights trace a distinct outline against the brick. They closed on us in a group, which made individuals hard to count against one another. Balthbeorn went down in round four. By [round six](sl/blackscene.png) we'd killed three. [Rolls](sl/black.txt).

[Victory](sl/blfinish.png) in nine rounds. Finster got all six kills. The party dealt 270 and took 120. Paralysis ended and Balthbeorn recovered at 1 HP. Hard but fair in this setup.

In the pyramid, [I chose No](sl/obsstart.png) after the tremor warning. The [obsidian golem](sl/obsfight.png) advanced with two elite guards. The dark body is easy to pick out against the sand, harder at the very top edge of the view. Its first hit took 23 from Finster. Cromwell took rolls of 31 and 23 from it. The guards' long sword specialization was visible on the opportunity attacks. [Defeat](sl/obsdeath.png) in four rounds with no kills, 50 dealt and 193 taken. [Log after the street fight](sl/pyramid.txt). I'd run if offered that choice with this equipment.

From [Arena](sl/Arena.SAV) I set 22:00 and jumped to the cliff, 63,50. [Four razorwings and four floaters](sl/flock.png). Pale curved wings against the dark ground, easy to track until several were over one another. The first Psychic Crush did 5 to K'ratchek. The double strikes took Cermak down. Gerakis held out until round seven. [Defeat](sl/flockend.png), six kills, 178 dealt, 133 taken. [Log](sl/cliff.txt). Bad odds for the arena party. I wouldn't call it hopeless with a party that has made its way to the cliff.

I didn't get the two wall-walkers to appear in the tunnel. I tried both an ordinary entry by jump and staging n177=96 before a jump to 33,52. Only the elemental and watcher showed on the nearby list.

[First film at 30.13 seconds](sl/fflock.jpg) shows a patch of daylight with stepped square edges around the group during K'ratchek's turn. The ground then darkened in blocks. Bright in at least four frames. I reloaded Arena, set 22:00, jumped to the same square and walked east again. I didn't find the same flash in the [second opening minute](sl/fcliffrepeat.jpg). Unconfirmed. I kept the wide statistics locally.

The second fight went the other way. K'ratchek killed the last floater with a thrown chatkcha in round eight while Cermak was bleeding at −9. [The level-up screen](sl/flockagain.png) came up with the party at 1/5/1/1. [Exit without learning a spell](sl/fconfirm.png) gave a confirmation. [Replay log](sl/repeat.txt). Very close, winnable even at these levels.
The summary counts the initiative after the last kill as round nine, with 208 dealt, 128 taken and eight kills.

[The hedge moves](sl/wood3a.png). After an unsuccessful placement in the hedge I reloaded Garn and used 0x19 at 63,49. [Wood golem against the green](sl/wood3b.png). The pale branches and red-brown trunk were easy to distinguish even where the crown met the hedge. Garn hit with his bone long sword. The first line said he hit for 2. The next explanation said it took none because a +1 weapon was needed. The second line is especially important here. A group with only ordinary swords has a reason to leave immediately.

[In melee](sl/wood3.png), [defeat](sl/woodend.jpg). Five rounds, zero dealt, 118 taken and Aticus charmed. [Log](sl/wood.txt). Hopeless for this group using those weapons. An arena party jumped here is a poor proxy for a group that has actually made the crossing.

Additional stills from the controls, inventory and movement sequences

* [boil7](sl/boil7.png) · [brhit](sl/brhit.png) · [fwhiteend](sl/fwhiteend.jpg) · [midar3](sl/midar3.jpg) · [redend](sl/redend.png) · [sck1](sl/sck1.jpg) · [sck3](sl/sck3.jpg) · [sck5](sl/sck5.jpg) · [slmove0](sl/slmove0.jpg) · [slmove1](sl/slmove1.jpg) · [slmove2](sl/slmove2.jpg) · [slmove3](sl/slmove3.jpg) · [swasdf](sl/swasdf.png)
* [warch](wake/warch.jpg) · [warch1](wake/warch1.jpg) · [waxfix0](wake/waxfix0.jpg) · [waxfix1](wake/waxfix1.jpg) · [wcalb](wake/wcalb.jpg) · [wjourb](wake/wjourb.jpg) · [wkeysout](wake/wkeysout.jpg) · [wlight0](wake/wlight0.jpg) · [wmapb](wake/wmapb.jpg) · [wrmove5](wake/wrmove5.jpg)

## Coverage against the request

A tick means I tried the line. The notes identify the limits of each check.

- [x] Proficiencies and Options in both. Sampled five classes including multiclass characters. Only some fights ran long enough to watch expiration. I didn't verify every class in a separate long encounter.
- [x] Kits and specializations. First visit to the pens and Arant, plus Wake Draxans. Missing a separate first-visit defiler and a full Wake guard and templar comparison.
- [x] Sizes. Verified the party thri-kreen by damage dice. Didn't isolate spiders, Great Feyr or both maneuver outcomes on the requested targets.
- [x] Grey Isles encounters. Sampled animation in the field. No complete stand, walk, attack and death sequence for every creature.
- [x] Keys in both. Sampled continuous movement, combat bindings and typing into a save.
- [x] Brute with two great axes in both. No persistence verdict. I didn't save edited parties.
- [x] Wide view. Night lighting from inside and outside in Wake, moving light and bone fence in Shattered Lands. No frame-time measurement.
- [x] Installer picker in both, including joined Wake installer.
- [x] Trustee, Dinos and Semyon with staged flags.
- [x] Spike Growth and the attack after a missed arrow in Wake.

I used wide/film.sh for click sequences. Samples and stills show portions of the runs. I didn't inspect every frame, button or way out of every window. I found no new fault confirmed twice from a clean save in this part.

Played by Codex
