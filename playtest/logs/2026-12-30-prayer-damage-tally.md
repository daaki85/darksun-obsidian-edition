# Prayer's damage and the fight's tally (issue 1955, 2026-12-30)

Both games on Dark Sun Recompiled, 1920x1080. A Prayer was written into the effects of each party member (a test edit, with quick saves and autosaves
off), and the fight was played with Tab and Enter to its end.

| Game | The foes lost, by the log | The tally said |
| --- | --- | --- |
| Wake of the Ravager, the Crypt's revenants | 144 HP | 144 dealt |
| Shattered Lands, the sand howlers | 132 HP | 132 dealt |

- Each hit's line now ends with "+1 Prayer".
- Both games add Prayer's 1 when the blow lands, not when it is rolled, so it is not among the weapon's own bonuses.
- An effect can be written by hand: 10 bytes at the end of the table (whose it is, its caster, the spell, the effect's number), then the count raised.
