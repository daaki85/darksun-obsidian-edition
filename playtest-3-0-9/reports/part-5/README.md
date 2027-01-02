# Part 5 · Combat, sound and the fourth round

Obsidian Edition `512a008bc8cbe2b4b0fa98e4cac1f3dceca19d42`  
Recompiled `d04e760f57b8a7423f1945825fa9b47903e7bfbf`

[Recompiled 578](https://github.com/daaki85/darksun-recompiled/issues/578) is a release concern. In three Linux starts the Shattered Lands intro had audio but combat was effectively silent in --wav, even though the [effects bar](purelevel.jpg) showed half. Music was at minimum. Using the in-game speaker bar's right arrow restored effects twice. In one independent launch the fountain recording went from peaks of 22 to 6,573, on a signed 16-bit scale. The sewers went from 18 to 7,332 with both switches off. I did not test physical speakers or a virgin installation.

* I used [the fountain](fountain.SAV), [temple](temple.SAV), Tyr and [the volcano](volcano.jpg). In part 4 I weakened both SL fights. Here I used the same fights for sound and left HP alone. The switches-off temple run with autoplay finished a six-kill fight in four rounds. I played part of the fountain fight, an [HD Tyr fight](targetearth.jpg) and part of the drake fights. I left the volcano with combat still active. A separate attempt from the already visited map got Verini dialogue. I switched [Wake](wakeoff.png) and [SL](sloff.png) in the Loader, and explicitly used both environment switches at zero when relaunching. With music stopped in Wake, a 17-second section of the drakes recording had identical channels. For SL the largest difference in a 36-second active sample was 6 counts with both off, versus 3,362 across 16 seconds of the separate enabled fountain run after adjusting volume. These were different scenes.
* Log events showed ring=0 outside and ring=1 in both underground locations. Even with the switches off the logs still give source locations. Music and recording-time drift spoiled the Wake alignment. I cannot confirm actual echo, exact pan and attenuation, clean tails, no clipping, or unchanged speed. No independent single-switch runs, exact left-edge positioning or complete source matrix. Recordings retained privately. Several bow shots resolved at the edge and with wheel drag in the first fountain fight. F6 logged OFF and ON in both. The Pens fire restored walk mode and time. My intended wait became a second rest, followed by Kurzak.
* 10 launches of each mod image directly from the Linux package, interleaved while both test games ran. Each passed detection and opened CINE.GFF or 1.FLI. [SL](start-sl-10.jpg) · [Wake](start-wake-10.jpg). No DSP Detect Fail. I stopped at the intro.
* Two empty bags per game. At 30 fps, closed to open took 6 and 7 frames in [Wake](wbag1.jpg), 7 and 9 in [SL](slbag1.jpg). The second SL capture dropped frames overall. I used giveobj 1060 and ravsetitem 2225. No full bag.
* [Old rack](rack.jpg) at 49,35 via startat from THORNWALL RACK. One [Spellthorn](spellthorn.jpg), bone +1, 1d10+1 / 2d6+1. I picked it up and put it back. No cross-game transfer or full duplication audit.

## Round 4 retests

* [2097](https://github.com/daaki85/darksun-obsidian-edition/issues/2097) · [Earth](Earth.SAV), [Terrannus unarmed](unarmed.jpg). A roll of 20 hit for 8, all resisted, then immediate Tab and Enter with Thy’rokh. The recap correctly gave Thy’rokh the only point and kill. Terrannus got two hits and took 11.
* 2100 · [Gerakis’s bone brigandine](brigandine.jpg) matched both the summary and slots in [Characters](armourdetail.png). I did not repeat the fighter/thief variant.
* 2101 · [DOSBox 0.74 and an empty folder](gogfinal.png) now asks for DSUN.EXE and DOSBOX with Recompiled also available.
* 562 and 563 · [Meteor Metal](meteor.jpg) via giveobj 1 2532 kept its name together. [Rainbow](rainbow.jpg) via ravsetitem 1 6981::14 on Ar’Anda showed its sentence, separate Hands and Hit, and [Info](rainbowinfo.jpg). No live casting test.

In an independent runtime launch without the live Loader, Gerakis had a long sword in the right hand. I started a new game through wide/go.sh with the Loader active. The log gave him long sword and double spear specialization and replaced the club. I checked the [wooden double spear](right.jpg) in his right hand and the [long sword](newgerakis.jpg) on the left. The opening Defiler died in the show fight.

I did not reach Flesh Armor, the thief skills and kit variants, the five small manual corrections, a new Spellthorn and Alagorn story, a transfer, the fire wait or a full bag. I would not clear those based on this pass.

Played by Codex
