# 2026-12-21: Grey Isles Act 1, the review's last gaps

Under test: branch `claude/grey-isles-act-1-last-gaps`. `selling-junk-celgor`, jumps with `kalprobe.py` (5Eh moves,
the night ones with `clockset.py` to 22:00 while the defiler's talk is open). Never saved.

- **The crushed guard**: tunnel, (61,61). The Look box calls it Junk; its use button gives "A sledge guard lies crushed
  under fresh rubble. His sword is snapped in two! The stones here have moved."
  ([img](img/2026-12-21-isles-last-gaps/rubble.png)).
- **M on the outdoor maps**: the Far Sands ([img](img/2026-12-21-isles-last-gaps/m-far-sands.png)) and the Cliff at
  night ([img](img/2026-12-21-isles-last-gaps/m-cliff.png)) draw their maps.
- **The floaters come back**: the Cliff at night from (75,50), walked west into the narrows: 8 floaters
  ([img](img/2026-12-21-isles-last-gaps/floaters-first.png)); `fightout.sh` killed them. Walked to the arch (103,21)
  into the tunnel, stepped back out (its exit clears Flock), walked back to the narrows: 8 floaters again
  ([img](img/2026-12-21-isles-last-gaps/floaters-again.png)). So 25h brings back dead placed foes, which the silt
  runners' raid also counts on.
- **Toma's cord (#1230)**: one cell freed in the leader's pack. First talk, through the bite: 1,000 XP (K'ratchek's
  level-up window came between, EXIT), then "Take her my tally cord" with "We'll take it to her."
  ([img](img/2026-12-21-isles-last-gaps/toma-take.png)). Talking again: "Tell Hadra not to come", with no cord on
  offer ([img](img/2026-12-21-isles-last-gaps/toma-after.png)).
- **Tunnel sound**: slot 22's RDAT is the same as stock area 23's (area 15's but for its last byte, 17h against 0Ah;
  the first three bytes 0 in all three); `musicwatch.py` reads the same latch and branch there as in the Far Sands. Not heard: no sound out here.
- Two of the jumps stopped with "The game stopped with an error" after two BAD GPL EXIT lines and "Memory is
  running low: 0 KB spare" while still in the pens: the jump, not the Isles (a reload then jumped cleanly).
- `fightout.sh` set Toma's HP to 1 too (hp.py 1 takes every creature not in the party): harmless for a test.
