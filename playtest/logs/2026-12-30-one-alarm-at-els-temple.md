# One "Intruders!" at El's temple (2026-12-30, issue 1978)

Wake of the Ravager, `ravager-after-ambush`, the party put on the temple's steps (area 0x37, square 65,32) and walked north. Every
window dismissed, then the fight fought on. No game saved.

| What ran | "Intruders!" |
| --- | --- |
| The unmodified game in DOSBox (its scripts and program as shipped, but for the jump) | Once before the fight, again as soon as the fight was on |
| Recompiled with the mod before the mend | Once before the fight, again in the second round |
| Recompiled with the mend | Once before the fight, and not again: three rounds in one play, two in another |

The same eleven yuan-ti fought before and after: all of the kind turn on the party at the first shout, by the script's own order.

What was learned:

- **Why it came back**: ten guards (object 467) each hold a sight order of 8 squares (GPL 251 at 60h, to 245:322h). A sight order given to a
  kind goes to each creature of it, and `1Dh` with the one who saw clears only that one's. Shattered Lands' two "Intruders!" (6:B4Bh, 195:1FBh) clear
  the whole kind, or belong to one creature. Its zombies in Dagolar's rooms announce themselves once a group, three groups far apart.
- **Sight orders run in a fight too**: test local number 32 (1 in a fight) before a script says anything.
- **In memory** each sight order is 19 bytes: place (4 bytes), script (2), range (1), the next one's number (1).
- **The original game at any square**: `startat.py`'s scripts put in a copy of GPLDATA.GFF (set `RAV.copy` to that file's full path), the game started
  with `RAV_MENU=1 sh ravstart.sh FOLDER`, the save loaded by hand. The mod's saves load in it.
- **At 1920x1080 the view doesn't follow the walk**: rest the pointer on the top edge a second before the next click further north.
