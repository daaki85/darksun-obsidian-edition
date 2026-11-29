# 2026-11-28: every kit and multiclass kit made in both games, compared

**Under test:** branch `claude/kits-both-games-check`, made from `obsidian-edition`. The 37 characters of
`playtest/kitspecs.py` were made on each game's creation screen by script: the 24 class kits on a mix of races,
and the 13 multiclass kits on their races. `kitsweep.py` made them in Shattered Lands and `ravkitsweep.py` in Wake
of the Ravager. For each one the script kept its creation screen, View Character, inventory and Effects shots, its
sheet and items, and the dice log's lines. Then a kit party in each game went through the first battle.

**Set-up:** a fresh container: `setup_game.sh`, `setup_ravager.sh`, `start.sh`. This session held the DOSBox lock
throughout, with one DOSBox at a time. Nothing was edited in memory and nothing was saved by hand.

**Pictures:** each `pair-NN.png` shows Shattered Lands on the left and the sequel on the right: the creation
screen, the inventory and the Effects screen (`logs/img/2026-11-28-kits-pairs/`).

## Shattered Lands

- **All 37 made.** Each kit's picture, classes, spheres, specs, gear lines and Effects line matched KITS.md.
- **The arena's first fight, won** (`PT_NO_EDIT=1 fightout.sh`). The party was Morbad th'Worst (a fighter with no
  kit), SeanBoy (a mul Arena Champion), Jaardoon (a Battle Mage) and Seneca (a dwarf Healer). Each kit's gear
  applied as the dice log says.
- **Found and fixed:** an Elementalist's second sphere stayed in its slot. The next character made there with
  another kit (or none) kept it. It is now cleared with the kit, in both games.

## Wake of the Ravager

The sequel makes 7th-level characters, while Shattered Lands makes 3rd-level ones. So some differences are by
design. The sequel's warriors get more weapon picks, and their first pick's weapon is a +1 one (`ravfirstweapon`),
where Shattered Lands' is plain. Its leather armour is "Armor" and its ring armour comes in three pieces, each
named "Ring Armor".

**Found and fixed (the sequel):**

1. **The fourth character made in one sitting closed the game** ("Failed to open window"). `dosmem.py`'s far
   heap grew by 24 KB with each character made, and the fourth had no room for the creation screen's window. Each
   time, DSCLOG2's CR_PICKS asked for the psionic powers while the creation screen was still open, and the pop-up
   kept 24 KB. CR_WEAPONS now asks for them, after DONE has closed the screen, as Shattered Lands does. After the
   fix the heap stayed at 183 KB over four characters made.
2. **An Elementalist's second sphere** can now be chosen on the creation screen, as in Shattered Lands.
3. **The Wanderer's half damage** from a spell that is all fire or all cold (DSCLOG2 site 102, WANDER_DMG). Before,
   only its saves and AC had been ported. Its first build closed DOSBox at the opening talk: the handler, in
   DSCLOG2's segment, ended with a jump to a tail routine. It now returns its flags itself, and a test fails on any
   jump between the two parts.
4. **The Shinobi's READ LANG. line** on the Effects screen (pair-24: "READ LANG. 35%"). With no thief class it
   reads 0%, not the member's number (found in review).
5. **The weapon window offered weapons the kit forbids.** A Brute picked the long sword and kept its Longsword
   +1, and a Seeker picked the long sword. DSCLOG2's WP_KINDS now asks the kit's limits and allowances, as DSCLOG's
   KINDS_ALLOWED does. The Brute now gets two-handed sword, great axe and lotulis, and its Longswords are left
   behind; the Seeker gets the dagger. While the window is up, the sweep's clicks on a barred weapon do nothing.
6. **The Myrmidon had no polearm.** The sequel's only polearm (type 80) leaves fighters and rangers off its
   class list, so no fighter could use it. The Loader's copy now ORs in Shattered Lands' polearm classes. A
   half-giant Myrmidon now starts with a plain polearm in the left hand in place of the Shield, as in Shattered
   Lands. A Myrmidon who specialized twice in its first weapon still gets the polearm.
7. **The Battle Dancer had no missile weapon.** It now starts with the sequel's bow and 24 arrows, as Shattered
   Lands gives it a bow and arrows.
8. **A weapon the kit forbids, left in the backpack**, is now left behind. This was the Seeker's Longsword, which
   stayed behind its dagger +1. Shattered Lands makes that weapon the dagger. A weapon the kit gear itself puts
   in the backpack (one the kit forbids in the off hand) stays there, as in Shattered Lands (found in review).

**Matching after the fixes:** Elementalist, Healer, Crusader, Grove Warden, Lifebinder, Wanderer, Myrmidon,
Sentinel, Ravager, Arena Champion, Twin-blade, Brute, Scholar, Battle Mage, Arcanist, the four psionicist kits,
Stalker, Justifier, Seeker, Swashbuckler, Assassin, Shinobi, and the 13 multiclass kits. A few gear lines differ
only because the sequel's gear is different: its 7th-level fighter wears ring armour, which a Ravager, Shadowblade
or Poisoner trades for leather, and its Spellarcher has no short sword.

**The first battle (the sequel):** a fresh roster held a fighter with no kit, an Arena Champion, a Battle Dancer
and a Shinobi. START GAME, the opening film, Lirissa's talk and the ambush, with the party under computer
control. See "The sequel's first battle" below.

## Water

Nothing new: the sequel's start in Tyr (no water seen in the ambush street) and Shattered Lands' arena, both
already in ROUTE.md.

## The sequel's first battle

Killer (a Shinobi), Garn (a Battle Dancer), Khamarr (a mul Arena Champion) and Ulf (a fighter with no kit), all
under computer control, against the Draxans in the street. The dice log shows each kit at work: Garn's dance ("+1
to hit, damage and AC for 2 rounds") and his "+1 Battle Dancer", Khamarr's "+1 Arena Champion" with his "+1
specialized", Ulf's "+3 mastery", and Killer casting Charm Person (a Shinobi's wizard spell) and hiding in
shadows with his cloak's +10. The XP lines split a kill as in Shattered Lands ("+100 for Thief, DEX 17").

- **With the dice log attached, the game stops mid-fight**: in round 4 or 5 the game printed "Stack overflow!" (or
  "Illegal Storage") and closed. **This is not this branch's**: the same party on `obsidian-edition` as it is
  (f48d2e5f, the Loader from that checkout) stopped the same way. Without the dice log the whole fight runs.
  Left for a thread of its own.
- **Without the dice log**, the fight ran to its end with no stop: the computer-run party lost to the Draxans in
  about 15 rounds (`rav-fight.png`, `rav-defeated.png`). The four are 7th level against the sequel's opening
  ambush, under computer control, which casts few spells.

