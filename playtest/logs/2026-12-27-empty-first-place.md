# 2026-12-27: a new party with the first place empty

One gladiator made in the second place of CREATE CHARACTERS (NEW on its ring, the first place left as INACTIVE CHARACTER), out to the
title menu, START GAME. Dark Sun Recompiled, `claude/second-patch`. The review found it in both games, and in Shattered Lands' own program in DOSBox.

| | Before | With `lone_leader` |
|---|---|---|
| Shattered Lands | The arena's top left corner (view at 0, 0), nobody there; the member's figure at (840h, 660h), off the map | In the gate, spoken to by name, the show fight, then walks into the arena, 1 of 1 |
| Wake of the Ravager | Nobody of the party on the first map | On Tyr's street, talks, and in the first fight, 1 of 1 |

Learned: whoever isn't the leader is set down off the map as they are **made**. A first mend put the right number in the leader's word as
CREATE CHARACTERS was left: the Announcer used the name, and the figure was still off the map. So after a mend to the lead, look at the figure's
place (DS:6697h + 32 x member in Shattered Lands, DS:67BEh + 37 x member in Wake), not only at the number.
