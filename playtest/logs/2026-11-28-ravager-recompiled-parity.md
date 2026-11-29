# Both games on Dark Sun Recompiled against DOSBox: pictures, keys, fights (2026-11-28)

**Asked** (Daaki): does Wake of the Ravager on the recompiled program show Shattered Lands' graphics; play it
with the walkthrough; recompiled and the mod under DOSBox must not differ in how they play, nor in the
mouse clicks and keys they take (both games, the mod's keys too).

**Under test**: the mod's `obsidian-edition` after #338 (the helpers' room pass) with this branch's FAR_NEAR
fix (DSCLOG2), under DOSBox 0.74; darksun-recompiled `claude/ravager-recompiled-graphics` (the clock fix,
the helper's ways back, both games' entry lists for these helpers), `build/cmake/dsun` with `ds1o` and
`ds2o`. Side by side on one display (DOSBox at 360,260), the kit's `ravload.sh` / `ravload_recomp.sh`,
`loadsave.sh` with `PT_TARGET=recomp`.

## Setup
- Fresh container: dosbox, xdotool, imagemagick, SDL2; `setup_game.sh`, `setup_ravager.sh`,
  `setup_guide.sh` (the walkthrough from the private repository); the program built by
  `tools/build_all.sh <mod>/obsidian-edition`.

## Wake of the Ravager
1. **The program would not start the sequel with today's DSCLOG2**: `no function at C08C4`, the game
   resumed again and again at BF88:1044, then a stack overflow. DSCLOG2's FAR_NEAR (the Whirlwind's tail
   sites, #331) reached its near routine by pushing its offset and a RET; the program lifts that RET as
   the routine's return. Fixed in the helper: an indirect near call through a word of its own. Mod tests
   3329 passed; `test_start_files` with both games: 3 passed.
2. **M did not close the overhead map on the program**: the BIOS clock (0:46Ch) stood at 0. The sound
   library's timer handler runs on a stack in its code segment and far-calls the chain to the BIOS timer
   (40A39h); the program dropped that address as "built on the stack". Fixed in the program
   (`note_miss` drops a stack address only when SS is DS); the tick now runs (63h after 6 s), M opens and
   closes the map, the helper's timed keys work.
3. **Pictures**: the street, all four inventories (Thy'rokh, Ar'Anda, Gerakis, Terrannus), the USE screen
   (cleric and wizard icons, spell levels 1-5), the overhead map, Uhubito's street, the thieves' fight:
   the same pixels but for the pointer. The Shattered Lands art (figures, portraits, frames, icons) shows
   on the program as in DOSBox.
   ![inventory](img/2026-11-28-parity-ravager-inventory.png) ![USE](img/2026-11-28-parity-ravager-use-aranda.png)
4. **Keys** (both, one after the other): U, I and switching between them, M, L (log panel on, off), 6
   (gather), 5 (spread), F5 (quick save written), F9 (the LOAD window on the quick saves), Tab and Enter
   in a fight: the same screens and the same log lines.
5. **Floating names after #338** (Alt held 2 s on `ravager-after-ambush`): "Scroll", "Sandals", "Body"
   with their dark edge and rings, the same in both (a passer-by's name only where one stood).
   ![names](img/2026-11-28-parity-ravager-names.png)
6. **The walkthrough**: Uhubito, the beggar, Arslan's errand (saved: `ravager-arslan`), Fayina's deal
   (`ravager-fayina`); Tyr's thieves fought in both. `ravfight.py fight` stalls the same way in both
   ("no foe on screen" while the thieves stand off screen): the tool's limit, not a difference. The
   party lost in DOSBox under it; use Computer Control there.

## Shattered Lands
1. **A fight froze on the program** (`fountain-user`): no grid crosses, L, Tab and Enter did nothing,
   `no function at C1010` (the tail's TINT_FAR) and BE9B0. DSCLOG reaches its tail by a pushed address and
   RETF (TAIL_CALL, TAIL_GO), and `converge_mod.sh` never fights, so that code was never lifted.
2. **The inventory crashed the program** (`pens-after-arena`, I): `no function at B24D2`, the `ret` after
   a `call tail_go / dw MISSILE_RATE_FAR` stub, then a jump to 00006 and signal 11.
3. Fixed in the program's lists: every TAIL_GO stub's return added, both games reconverged on the helpers
   after #338, then fights and the inventory played with the Loader attached until no miss was left.
   Lifting the code after a CALL inside a function (BCC0E, BCB62, BE9D4, B2642, B2444) sent the fountain
   fight astray at its start: the program no longer notes those as entries.
4. **Keys and screens, program against DOSBox**, `pens-after-arena`: M (map), M, I, U (inventory to USE),
   Escape, F5 (a quick save each time): the same screens, 150 to 270 pixels apart (the pointer, the
   braziers' flames), compared row by row (the two stretch 200 rows to 240 on different rows).
   ![SL screens](img/2026-11-28-parity-sl-screens-recomp.png)
5. `fountain-user`: Space through Pehtucl's lines, L (panel on), L (off), Tab (the target ring, "Needs 12+
   (45%)"), Enter (the attack, the hit chance over the foe), L: the same in both.
   ![program](img/2026-11-28-parity-sl-fight-recomp.png)
   ![DOSBox](img/2026-11-28-parity-sl-fight-dosbox.png)
   (The log panel's state carries over between runs in the Loader's settings, `combat_log_open`.)

## More controls (2026-11-29)
- **S selling** (SL, `selling-junk-user`, `openshop.sh`, now with `PT_TARGET=recomp`): on the program, "Gerakis sells 9
  things for 95 ceramic pieces: Wooden Club 1, Bone Axe 4, ...", the line DOSBox gives word for word.
- **Shift+T and T looting** (the sequel, `ravager-after-ambush`, the eye on the Draxans' bodies, container 210): both
  "Ar'Anda takes Bone Brigandine Armor (3)", "Plain weapons left: Wooden Bow, Stone Lotulis, Arrow", then T "Ar'Anda
  takes Wooden Bow, Stone Lotulis, Arrow", the window shut by itself.
- **The middle-button drag** scrolls both the same way (60 pixels of drag: the program 56 map pixels, DOSBox 48, as
  each scales the mouse's moves: the same steps of 8).
- **The look pointer on a party member** (SL, pens) opens its USE page: the same screen in both (69 pixels apart,
  the pointer).
- **Saves cross over after today's helpers** (SL): a quick save made on the program (pens) loads in DOSBox, and
  one made in DOSBox loads on the program, with no miss in its log.
- **Spells in a fight**: SL (`fountain-user`, the ambush, the log panel shut first): Lex's Reflected Image on
  himself gives the same lines on both ("Reflected Image has 1 charge (caster level 2 ...)", "Mirror Images on
  Lex: ..."). The sequel on the program (Tyr's thieves, `ravfight.py cast 175 60 0` on member 1's turn, which
  was Terrannus's): Bless, "Blessed on Terrannus: +1 to hit, +1 on saves". `ravfight.py`'s turn number is the
  member's map object, not the party's order.
- **F10** in the sequel's fight on the program: Thy'rokh walked 16 pixels, F10 put him back.
- **A false alarm**: in SL's fountain fight the party and the Templar stand where the docked combat log
  panel covers them, so with it open no figure shows; the build before #338 and DOSBox do the same. Shut the
  panel (L, or `combat_log_open` false in the settings) before a fight picture or a click by position there.
- Two games on one display: the program's pointer follows the X pointer, so driving DOSBox with it over the
  program's window's edge scrolls the program's map; press H there (the sequel) before a click by position.

## Spells, the intro and the walkthrough (2026-11-29, later)
- **Whirlwind did nothing on the program** (Tyr's thieves, Terrannus made an 18th-level air cleric by memory edit,
  `ravager-after-ambush`; no save after it). DOSBox: "Whirlwind damage: 2d8", saves, "swept off its feet". The
  program: the cast, then nothing. DSCLOG2's WW_SETUP rewrites the game at start-up to use its copy of the areas'
  table (7 `mov ax, <segment>` and the overlays' selector 3D0h); the program had both fixed at build time. Fixed in
  darksun-recompiled #16 (the lifted code reads those words from memory). After it, the same lines as DOSBox and
  the funnel drawn. ![Whirlwind](img/2026-11-29-recompiled-whirlwind.png)
- **Blade Barrier** (LEVEL 6's second icon, game 197,60): the same on both, "Blade Barrier damage: 8d8", a save
  for half, the blades drawn. A spot right beside the caster is ignored silently on both; one a few squares off
  takes. ![Blade Barrier](img/2026-11-29-recompiled-blade-barrier.png)
- **The intro**: a click skips the logos to the title menu on both (DOSBox's first click only takes the mouse).
  ![intro](img/2026-11-29-ravager-intro-click-skip.png)
- **The walkthrough from Acar** on the program, `ravager-fayina`: Acar's door (the eye on it opens it, as in
  DOSBox), Bohimur ("I'd like to speak to the owner", 3), Acar in the mansion's east room (2 Fayina, 2 forget the
  debt, 1 pay, 2 "how can I get that kind of money", 2, 1, 1, 1: talk to Boric for him), his note on the floor
  beside him (the eye picks it up, a click on the leader puts it in the pack), Boric in the north-west building's
  inner room (the look window's red mouth icon, 2 "deliver a note"), back to Acar (1: 5,000 XP each), Fayina
  (1: 5,000 XP, the knock and the storeroom key). Saved: `ravager-fayina-key`, which loads in DOSBox. Tyr's
  thieves met on the way under Computer Control: won in 4 rounds, autosave written. Fayina's key did not open the
  door at the Templars' offices' north-east corner (world ~1975, 175): "THE DOOR WON'T OPEN" with the key in
  Thy'rokh's pack and with it on the pointer; left there.
- **A street gang across town was my own doing**: `ravclick.py` sent to y 199 (or with DOSBox's mouse grab
  holding the X pointer) leaves the pointer on the bottom edge, which scrolls the map down and right in DOSBox
  too, and the scroll brought a scripted gang ("Hey, sewer-scum!") into view. The program behaves as DOSBox.
- **The long session**: the program ran 27 minutes of this play and then idled, its memory flat (128 MB at the
  start, 129 MB after 27 minutes and the same when left idle), no miss, stack fault or unhandled call in
  its log.

## Left for later
- The Templars' storeroom with Fayina's key; the walkthrough on from there.

New areas reached: Acar's mansion, Boric's office, the Templars' offices' east side. Water noted in ROUTE.md.
