# Scenes that wait for a death: a death in a lasting cloud or fire

Nothing is built yet. What follows was read from both games' programs; nothing of it has been seen in play. All numbers are places in DSUN.EXE
as installed. A segment number is the one the program's file holds.

## What happens

A blow or a spell that brings a creature down does three things in this order: the damage, the script tied to the one struck, and then the
dead are taken off the map. A lasting cloud, web, wall or fire does the first and the last, and never the script. So a quest that waits for that death
hears nothing, in a fight or outside one. Both games have this in the original.

| | Shattered Lands | Wake of the Ravager |
|---|---|---|
| One creature takes a lasting area's harm | 76175h to 761FFh | 7F6DCh to 7F77Dh |
| The script of the one struck: far call, last pushed first: attacker, victim | 0008:02CDh | 0028:02ADh |
| Where a blow or spell calls it | 58550h (blow), 755A2h (spell) | 7E833h (spell) |
| The dead taken off the map | 04E0:00B6h, called at 761F7h | 0568:00B1h, called at 7F775h |
| The creature's record | hit points at +0, status at +1Ch, 3Ah bytes each | status at +14h, 31h bytes each |

Status 1 is Okay, 3 is out cold, 5 dead, 8 gone.

## What the mend has to do

After the damage, if the victim is down (status above 2), run the script of the one struck, and only then take the dead off the map. Only for
one who is down: the same script is also how a peaceful person struck turns hostile, and a step through smoke shouldn't start that.
The area doesn't say who made it, so the party's leader (0) as the attacker is a guess to check against scripts that look at the attacker.

## Traps

- Two patches of the mod sit in the Shattered Lands routine: at 7617Dh (Whirlwind once a round; it jumps to 761FCh, which has to stay the way
  out with the same things on the stack) and at 761A9h (Wall of Thorns' damage). Wake's has one at 7F6E4h.
- Both helpers (DSCLOG, DSCLOG2) are nearly full. In Shattered Lands the mend looks possible inside the routine itself, by writing its
  code shorter (not tried).
- The program fills in segment words as it loads that part, at fixed places. A patch may not move one, and a new far call's segment is not filled in.
  The routine is in the same part as the spells' own call at 755A2h, whose segment is filled in at 755A5h, so an indirect call through 755A3h (4C3h from
  that part's start, 750E0h) reaches the script. Not checked: whether Recompiled takes that call.
- The routine also runs while somebody walks and at a round's start. A script there can show a talk box or move people. Look at the loops that call it:
  75D21h, 75F2Ah, 75F9Ah, 7602Eh.
- A fallen party member goes the same way. They have no such script as far as I know.

## How to see it

Shattered Lands, a scene that waits for a death: a quest foe with few hit points left in a Stinking Cloud, Cloudkill or wall of fire, outside a fight and
in one. The scene should start once, not twice. Then the same foe killed by a blow, and by a weapon that casts a spell on a hit: still once. Then Wake.
