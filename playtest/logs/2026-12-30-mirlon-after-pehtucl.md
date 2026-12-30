# Mirlon after Semyon's rescue and Pehtucl's death (2026-12-30)

Under test: `claude/mirlon-after-pehtucl`, on Daaki's save (`mirlon-stuck-user`: the gem given, Pehtucl's offer heard, Pehtucl killed without an
alarm, Semyon back in the pens) and `pens-after-arena`. Flags and numbers were set in memory for the variants, so nothing was saved.

**Before**

- Followed in the save, Mirlon says "Just in this room.", walks into Pehtucl's room (13, 89), then off north and stands at (2, 78) or (17, 56) for good.
- With the squares round him shut for 3 seconds he stood for 23.4.

**DOSBox, with the change**

- He goes to (13, 89) and stays. With the party in the room: "The templar.... He's gone!", no alarm, and he stays there after it.
- Talked to on the way at (37, 91): the same words, then "You set us up! Give the gem back.": "Take it! Take it!", and the gem is in Zulak's pack.
  He stands there; talked to again: "Don't look at me like that!" (then with its older words). No gem on him or Merzol: "I don't have it any more!"
- A first try cleared flag 498 (he leads the party): the nearest guard raised the alarm. It stays set.
- A first try sent him home to (86, 77), as his talk does: he lost his way in the south-west rooms. He stays where he is instead.
- No deal made (498, 512, 547, 548 and 551 cleared): "Escape? I had a friend who could have helped us, but he's dead now."
- Whose gem it was, `pens-after-arena`, Pehtucl alive: all four answers (nothing set; 6; 764; 771).
- Pehtucl alive: Mirlon says the game's lines, comes along, stays in the room, and Pehtucl makes his offer. Pehtucl killed: Mirlon beside him plays the scene.
- Dinos, Merzol, the Trustee and Semyon in Daaki's save each say the new line, and their menus go on.
- The way shut for 3 seconds as he passes the party: on again 7.3 seconds after he stopped (with 6 game seconds; it is 4 now).

**Recompiled**, 1920x1080, Daaki's save: the scene, the gem asked for and given back, and the line after it, all as in DOSBox. The way shut for 3
seconds: on again 6.0 seconds after he stopped, with the 4 game seconds.

**The lines again** (Daaki: "can the NPC know what they say?"). Nobody in the pens is told of Pehtucl's death by any script, so Dinos,
Merzol, the Trustee and Semyon have the game's words back, and Mirlon learns of the death from his eyes or the party. The lines above that
differ are gone. Recompiled, 1920x1080, Daaki's save, with the helper the program was built from (the scripts are this branch's):

- On the way, "Everything will be clear soon. Just keep going." now opens a menu: "Pehtucl is dead.", Goodbye. The first try had the reply only in his two
  menus, which he doesn't open while he leads. Told: the scene, "You set us up! Give the gem back.", and Zulak has the gem.
- Talked to again: "The templar owed me for saving his life. That's all it was!"
- "Where's the gem?" with 512, 498 and 548 cleared and number 136 at 1: "... Last I saw him, he was chained up in the arena. He may still have it on him."

- Daaki again: "He may know Semyon is back in the pens, no?" He may: Dinos and the Trustee do. Asked on the same save: "They threw him back in the pens, so
  go ask him." The news, the scene and the gem played again after it, as
  the scripts were put together anew: one copy of the news for all four menus, as four didn't fit.

**The gem and full packs** (#1951, Codex's; branch `claude/mirlon-gem-full-pack`, DOSBox, the same save, bit 29 set in memory). The gem was taken from
him first and the GIVE never looked at, so with a full pack it was gone.

- Every pack full (`giveitems.py`): "Take it! Take it! ... Your packs are full, so the gem stays with Mirlon." The gem's record is untouched (Merzol
  has it in this save) and bit 30 stays clear.
- Asked again with one cell free, the third member's (`dropcell.py`): Magramar has the gem, the only one in memory. Talked to after that: no menu.
- The gem gone from him (taken out of memory): "I don't have it any more! I swear!", and no gem in any pack.
- Two tries passed `test_mirlon.py` and lost the gem in play: **a script's local of the kind 14 keeps one bit**, so an object's number or a 2 kept there
  reads as 1. The tests' reader keeps one bit now too.

**The gem stolen, and full packs** (Codex's, of #1927; branch `claude/mirlon-stolen-gem`, DOSBox, the same save). The line said that the gem stays with
Mirlon, also when it had been stolen from him. With every pack full it is now "You can't carry any more!", in the narration's box, and Mirlon says nothing.

- The gem there: that line, and the gem's record untouched. One cell free: Magramar gets it.
- No gem anywhere (its record made another item's): the same line. One cell free: "I don't have it any more! I swear!", and no gem in any pack.
- A first try asked with the query (33h) whether Merzol or Mirlon has it: it found nothing on Merzol, who had it, though TAKE does.

Not played: "He's dead, from what I hear." (Semyon dead after his return) and the gem dropped on him once he knows (run in `test_mirlon.py`), and a person of Wake of the Ravager shut in by the party.

Learned: for a talk with somebody who walks, put the eye pointer up first (the game stands still), then read their square, then click.
- After the scene his order is 17 (the stop): a trial of his walk needs the save loaded again. d.py's `load p1` left the game as it was here; F2, then
  (660,270) and (1425,270) with 2 and 1 seconds between, loads.
