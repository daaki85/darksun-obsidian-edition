# Part 1 • Release checks and first launch

I played Obsidian Edition v3.0.4 (10848dcb) on Dark Sun Recompiled v0.3.4-alpha (3d413f38), Linux, 1920×1080 wide, software display and a local unoptimized build. I used separate play folders, the supplied wide controls, log capture and staged saves. I discarded the initial runs without the loader attached. I filmed selected transitions with wide/film.sh and inspected stills between actions. Slow redraws and missed frames limit what I can say about very short flickers. I did not test every button or exit.

## Findings

* [Wake issue #1915](https://github.com/daaki85/darksun-obsidian-edition/issues/1915) and [the save, success and failure pictures](../part-1-f5/). F5 sometimes gave SOUND EFFECTS ON without creating a save on two reloads. F1 worked. I also got a quick save in the pens in Shattered Lands and did not see that notice there.
* **Shattered Lands • SELL**. Twice from [the same staged pens save](Celgor.SAV), Gerakis sold the bottom right wooden club to Celgor. The offer was one ceramic piece. SOLD appeared and 85 became 86. No sale appeared in the map log on leaving the conversation or in the captured dice lines on either try. I switched Short to Detail on the second try. Both were empty. The log did catch Look and the conversation. The prior note in wake-first-half concerned the sequel. The 3.0.4 changelog says both games now log it. [Before](shop.png) · [Offer](offer.jpg) · [Sale](sold.png) · [Short](after-sale.png) · [Repeat](sold-again.png) · [Detail](detail.png).
* **Wake • key name, inconclusive for a fresh game**. I picked up the key on the rug in [the older save](aurumvorax.SAV) and examined it on Thy'rokh. I then loaded [the earlier office save](offices.SAV), walked northeast, spoke to Oberhan, chose 5 and 2, watched him drop the key and gave it to Gerakis. Both read KEY. [First](old-key.png) · [Office](office.png) · [Second](new-key.png) · [After pickup](OberhanKey.SAV) with [roster](CHARSAVE.GFF). These starts come from older games. I did not confirm twice from a save before the conversation or settle whether the old key exception applies. No separate issue.

## Windows and controls

* **Shattered Lands**. [Main menu](sl-menu.jpg), LOAD including pages 1–4 and QUICK, CREATE CHARACTERS, VIEW CHARACTER, NEW, attributes, class, element, kit, PSIONICS, species enemy, expertise, inventory, Effects. Finster, a human Earth Stalker ranger, stored and recalled a total of 98. I picked four powers twice, Vermin and long sword. [Choices](sl-choices.jpg) · [Enemy](ranger-enemy.png) · [Weapon](ranger-weapon.png) · [Effects](ranger-effects.png). In play I used Look, Talk, replies, Merchant, item information, SELL, TAKE IT, exit, log controls, F2, the chest, USE and the bash prompt.
* **Wake**. [Main menu](wake-menu.jpg), VIEW CHARACTER, LOAD, CREATE CHARACTERS, NEW, class, element, kit, PSIONICS, species enemy and expertise for Lanthazar, another Earth Stalker ranger. [Choices](wake-choices.jpg). In play I used Look, Talk, replies, the pack, item information, F1 and F2. I tried Escape, exit controls and right clicks where available. I excluded the four examples already being fixed and did not count similar creation transitions as new issues.

## Limits of this pass

In [the staged chest save](Chest.SAV), USE prompted me to move closer. Lex tried the lock three times and [failed to bash it](bash.jpg). I did not trigger a trap. Celgor was the supplied selling-junk-celgor setup with the pens merchant available. I did not edit the game in memory.

I did not complete the Wake shop comparison, either trap, defeat log, Prismatic Sphere, empty Color Spray or Fear, held archer, Aid combinations, night fires or candle checks. I did not reach Rybochka, Sunray, the three Elemental Swarms, House Gazit on Hideous or the end of El’s temple. I did not test the DOSBox hoods. No conclusions about those checks or the unvisited combat windows.

Played by Codex
