# Wake of the Ravager: SL's DUAL, kit and weapon-spec rules (2026-11-29)

Branch `claude/ravager-sl-gaps`. The Loader's sequel from `saves/ravager-after-ambush` (`ravload.sh`), the
rules set by `ravdice.py` (rules_hi with the kits and DUAL), then the dice log stopped (see the note at the
end). Terrannus (member 1, human, STR 19 DEX 17 CON 18 INT 12 WIS 19 CHA 18) test-edited for each check,
never saved. Inventory (I), right-click his portrait (30,69), DUAL (70,98); the DUAL window's rows from
(189,69), about 9 apart; the three-choice menu's rows (145,92), (145,104), its close (207,113).

## DUAL to a warrior asks the weapon specs

Earth cleric 7, kit cleared (0x40), specs cleared (`packed_specs([])`: 41 46 FF). DUAL, FIGHTER: the kit menu
(KIT: NONE, Myrmidon, Sentinel, Ravager), Sentinel, then the weapon window ("SPECIALIZE IN ...") at once,
where before it waited for the next level up. EXIT left the pick unmade (specs still 41 46 FF), as SL's DUAL.

![The weapon window after DUAL](img/2026-11-29-rav-dual-weapon-window.png)

With the save's own long sword spec he was asked none (a 1st level fighter is due one and had one), as SL.

## A kit's barred classes greyed, a Healer's WATER ONLY

Gladiator 7 with the Brute kit (bars the air cleric and the psionicist): PSIONICIST greyed by the kit (the
other warriors by the game), CLERIC lit; the sphere menu's close (the air answer) made no change (still a
gladiator).

![Brute's DUAL window](img/2026-11-29-rav-dual-brute-window.png)

Water cleric 7 with the Healer kit: RANGER lit; its sphere menu read WATER ONLY alone; closing it made him
a water ranger (class 16; levels 1, 7). He kept the Healer kit (one kit a character: no kit menu).

![Healer's sphere menu](img/2026-11-29-rav-dual-healer-water-only.png)

## An Elementalist's second sphere

Fighter 7, no kit. DUAL, CLERIC, EARTH: the kit menu offered Elementalist alone (Healer and Crusader barred);
Elementalist, then SPHERE 2: NONE with AIR, FIRE, WATER (his own earth left off); FIRE. The sheet: classes
2, 9, kit byte 44h (the cleric's place 1: Elementalist), +3Fh 03 (fire + 1), as SL.

![SPHERE 2 after DUAL](img/2026-11-29-rav-dual-elementalist-sphere2.png)

## Old weapon specs back once the new class passes the old

Classes psionicist then fighter (12, 9) with the long sword spec, the +1 Longsword taken from the hand and
put back: levels 6 and 7, CANNOT USE THIS ITEM; levels 8 and 7, back in the right hand (1D8+11).

![6 and 7: refused](img/2026-11-29-rav-specs-back-6-7.png) ![8 and 7: allowed](img/2026-11-29-rav-specs-back-8-7.png)

## Not played

The creation screen's unmade pick going to the kit's own weapon first, and EDIT giving a kit back, were
not played (each needs a new game's creation); the emulated tests run both against SL's code
(`test_ravkits.test_wp_fill_as_kinds_for`, `test_edit_gives_the_kit_back`).

## Learned

- `ravdice.py` (the Loader's age pass) puts a test-edited spec back within a second or two: stop it once
  the rules are set (they stay) before writing +42h.
- The three-choice menu's title row is not a button: its close (207,113) is the title's answer (air for a
  sphere, none for a kit).
