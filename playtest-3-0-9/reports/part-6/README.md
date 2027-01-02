# Part 6 · Text and getting back to the street

Obsidian Edition `512a008bc8cbe2b4b0fa98e4cac1f3dceca19d42`  
Recompiled `d04e760f57b8a7423f1945825fa9b47903e7bfbf`

## Text

* **Shattered Lands, line 60**. [Recompiled #579](https://github.com/daaki85/darksun-recompiled/issues/579). At the arena I used scrolltest.py shinobi give. [Cermak's first](c190.jpg), [second](c263.jpg) and [third](c334.jpg) scrolls identified different spells but all described a rolled sheet in a tube. Gerakis's four did too. [After loading](reloadscroll.jpg) the [test save](Scrolls.SAV) Cermak still got the generic text. I did not compare DOS.
* **Loader, line 87**. With invalid text in areas/sl/broken.json in a disposable copy I got the [warning](broken.png) that a save made now may fail to load, the file and parse error, the fallback to original files and the instruction to restart after fixing it.
* **Wake, line 56**. I saw the exact “A loose, belted robe ... protecting spell in the cloth” sentence on [Ar’Anda's chest](robes.jpg). I used ravitemset on a disposable type 127 item with +3, slot 9, power and object cleared. The name I assigned was off by one and shows Sarcophagus. The next name [Robes +3](regular.jpg) has the woven cloth description. Object 19956 via ravsetitem gave the [Dusk Robe](robe3inspect.jpg) with its own story. This confirms the sentence can display. I did not verify a naturally acquired plain Robe +3.
* **Build both, line 94**. [First-build offer](offered.jpg) with Shattered Lands configured. After about 13 minutes Shattered Lands finished and [Wake started building](buildboth.png). The Loader log recorded the neighboring /tmp/start309/wake folder and dsun.ini had both paths by then. That invalidates the one-folder setup. I did not see the missing-folder message and cannot call it a failure.

## Wake exits in Tyr

I opened [Inventory](openi.jpg), [Use](openu.jpg), [character sheet](openv.jpg), [world map](openo.jpg), [Journal](openj.jpg), [calendar](openc.jpg) and [Keys](openk.jpg). I clicked the lower exit controls and sent a movement key after each. The corresponding street views are [I](stepi.jpg), [U](stepu.jpg), [V](stepv.jpg), [O](stepo.jpg), [J](stepj.jpg), [C](stepc.jpg) and [K](stepk.jpg). The party could still move. The gear edits for the robe were in memory only.

Esc returned to the street from I, U, V, O, J and K. The timed C capture missed its page. I also tried right-click and repeating the opening key. Some clicks selected help and some inputs reached a different page, including the overhead map. Esc got me out. I could not verify every key and click path or prove an individual step for each of those attempts. No persistent freeze observed.

I did not reach the shop, either slow-party fight, Haste expiry, the second target dying mid-swing or the lone necklace.

Played by Codex
