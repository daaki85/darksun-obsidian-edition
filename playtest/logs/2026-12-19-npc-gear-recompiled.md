# NPC weapons (PR 1137) on Dark Sun Recompiled, 19 December 2026

Under test: mod PR 1137 (`claude/npc-gear` at ceacaec9): the NPCs' own pictures with the weapons and shields
they carry. Daaki asked for it on the recompiled program before the merge. The program is darksun-recompiled
main 6df8690 (0.2.6 alpha), built here with `tools/build_all.sh` and this mod's folder (exit 0). The games are
the owner's GOG installers from the private repository, extracted with innoextract (`setup_game.sh`,
`setup_ravager.sh`). Autosave and quick save were off, and nothing was saved.

## Shattered Lands

- `PT_TARGET=recomp sh loadsave.sh kraxis`, `walkto.py 24 616`, Yes. Kraxis's speech, Wyrmias's line and the
  battle all ran. `dsun.log` had no "no function" line.
- The battlefield: the Elite Guards carry their swords. Kraxis (combatant 32) shows the Great Axe on the
  screen's left and Dragonsbane on its right ([the battle](npc-gear-recompiled/sl-battle.png),
  [close](npc-gear-recompiled/sl-kraxis-zoom.png)).
- With the full wave the party fell in round 1 before Kraxis reached it, as in Codex's DOSBox log. On his
  first turn he shot his bow twice, and the bow frames drew.
- A second run with test-only memory edits: the other foes killed in memory, Kraxis put beside the leader
  (`placefoe.py 32 1 0`). On his turn the dice log has Dragonsbane at K'ratchek (hit), Dragonsbane at Cilla
  (hit) and the Great Axe +3 at Cermak (hit, "-1 two weapons, off hand at DEX 19"). 81 grabs of his turn:
  [his attack](npc-gear-recompiled/kraxis-attack.gif). The program kept running.

## Wake of the Ravager

- `RAV_MENU=1 sh ravload_recomp.sh ravager-after-ambush` to the title menu, START GAME, the intro, the talk (3,
  Return x4), the ambush in Tyr.
- The Draxans stand in the building west of the street with their stone lotulis, and the Templar with the mace
  ([the street](npc-gear-recompiled/wake-street.png), [close](npc-gear-recompiled/wake-draxans-zoom.png)).
- The dice log (attached after the fight began): a Draxan attacked Terrannus four times with the Stone Lotulis
  (two hits), then twice more; [the Draxans at Terrannus](npc-gear-recompiled/wake-fight-zoom.png). No "no
  function" line, and the program kept running.

Result: no problems on the recompiled program in either game. PR 1137 merged (9c4de4ee).
No new area, so no water notes.
