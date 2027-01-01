# Psionic picks skipped at a level up (2027-01-01)

Under test: picks left on EXIT at a level up come back at the next load, on `claude/skipped-psionic-picks`. Played on Dark Sun Recompiled at 1920x1080. The
psionicist's class, level and XP were set in memory, and the XP that raised the level came from a jump script (`startat.py --run`).

| Step | Shattered Lands: K'ratchek, psionicist 3 to 4 | Wake of the Ravager: Shandra, psionicist 8 to 9 |
| --- | --- | --- |
| The level up | the window opens with 2 picks | the same |
| EXIT, YOU HAVE MORE, EXIT | 2 on the sheet; nothing asked in the minute after | 2 on the sheet; nothing asked |
| Save, load | the window opens by itself a second or two after the map, with 2 | the same |
| One pick, EXIT, EXIT | a power known already; 1 on the sheet | Animal Affinity learned; 1 on the sheet |
| Save, load | the window opens with 1 | the same |
| The last pick | Metabolic's power 6 learned, the window closed, 0 on the sheet | Mass Domination, known already, a step stronger; closed, 0 on the sheet |
| Save, load | not asked again | not asked again |

Learned:

- `startat.py` switches quick saves and autosaves off, so F5 and F9 do nothing after a jump. `qsave.py 1 NAME` and `qsave.py load` do.
- A build of Recompiled that is cut off after its lift leaves the old program with the new data: Wake then ends with code 1 right after "DSCLOG2 loaded". Look for the
  `run:` line at the end of `build_mod.sh`'s output.
- To have F5 and F9 after a jump, set `quick_save` true in the Loader's settings again (`launch.save_settings`); the running logger takes it. That is how Wake was played.
