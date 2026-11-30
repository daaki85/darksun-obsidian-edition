# 2026-11-30: the sequel's Templar Quarter, from the Aurumvorax to Kalaobuta's note

The walkthrough's leg after the Aurumvorax (the save `ravager-aurumvorax`, PR #455), played in DOSBox with the
Loader's patched game and the dice log (the mod at #453's merge, DSCLOG2 61f3e097), then the same steps on Dark Sun
Recompiled built for that DSCLOG2, picture by picture.

## The leg in DOSBox

- **The cupboard below the Aurumvorax's room** (thing 308, object 1015): the look pointer on it opens its window. A
  click on a cell lifts the item onto the pointer (mode 0, no pointer drawn); a click on the leader then gives it.
  A click on a full cell with an item held swaps the two; a click on the leader with nothing held opens USE. The
  window closes after a give in some cases (Kalaobuta's body: each item needed the body looked at again) and
  stays open in others (the cupboard); look again and check. The cupboard gave the journal (GPL 300: "discovers
  a book which appears to be a journal"), the Grease spellbook, a scroll, a gem, the Metal +2 Axe and 350 coins.
- **Oberhan again**: the eye on him (Templar, level 15, +1 Mace, HP 60), the look box's first icon (talk), MORE,
  "I'm looking into the Draxan plot, and....", then 1 "Yes! Here! Take a look!" (the walkthrough's "3,1" counts
  the first page differently). 10,000 XP; Ar'Anda reached 7th Psionicist and got the psionic pick window: a
  click on EXIT before a pick asks YOU HAVE MORE (EXIT / CANCEL); CANCEL goes back and a click on a power then
  picks it and closes the window.
- **The curtained cabinet is in the Aurumvorax's room**, its north wall (thing 17, object 1014, feet 1768,82), not
  east of the building: GPL 297's line "the curtained cabinet in the room to the east" means east of Oberhan's
  room. The look pointer on it brings a look box ("Cabinet") whose third icon (green, the hand) is USE: once
  opens the curtains on a starry portal, twice asks "The cabinet appears to be a portal of some kind. Do you step
  into it?" (Yes, key 1). The trigger: GPL 300 place 829 (var 32 set on the second use; then region 1120,
  place 24). The other cabinet, in the room north-east of the street door (object 2231), is a plain container
  (GPL 300 place 1: nothing more), and the arrow on it only says NO PATH FROM HERE.
- **The meeting room**: Kalaobuta ("Spies! Gripnens, kill these intruders!"), the Draxans refuse and walk out
  (GPL 299), and she fights alone (HP 60, AC 0).
  **On the first try Thy'rokh's turn came first and he cast Charm Mammal on her** (the party member's turn ran
  itself before the talk's last click was done): she failed, got Controlled, the fight ended at once with no foe
  left ("1 round, 0 kills"), and she was gone from the map with her loot and XP, leaving only her note (`img/2026-11-30-templar/kalaobuta-charmed-gone-dosbox.png`). The party is on Computer Control in
  `ravager-aurumvorax`, so its members act on their own. Reloaded
  ("oberhan done") and played again with Tab and Enter on each party turn: Gerakis killed her (8000 XP shared).
- **Her body** (look pointer, then a cell and the leader, item by item): the spellbook, a pouch (YOU GET 2000$),
  a gem, stones, the club, the fruit and a sling. **The note** (thing 228, object 30040): the look box's
  second icon takes it ("The note details Kalaobuta's plans..."), 25,000 XP twice to each member (50,000, the
  walkthrough's figure; the dice log's XP line for Gerakis shows both at once, 55,000 with his 10%). Levels for
  everyone; Ar'Anda's CHOOSE A SPELL window (preserver level 4) came up and one click picked.
- **Multiclass hit points in the dice log**: Ar'Anda's level lines show the die's share first and then the game's
  division: `max HP 49 -> 52 (+3)`, then `Ar'Anda now 3/50 HP (-2)` a moment later (the net +1 is "into the
  total shared by 3 classes" as FEATURES says). The `max HP` line reads as the full gain; a follow-up could print
  the figure after the share.

## Tools

- `ravroute.py` starts its path from the leader's top-left (+3, +5); in a doorway that square is a wall and the
  route fails ("NO ROUTE ... square 0" with an open target). Its feet (+0Ah) work. Squares of value 128 (doors
  the party walks through here) are not in its passable set. Both changed in the tool.
- The trigger records at far DS:40C0h: 13 bytes, +0 place, +2 script, +4 object (negative), +0Bh the next record's
  index. Scanning them for a script number finds every object it answers (GPL 300 here: the cupboard 1015, the
  cabinets 2231 and 1014, the key on the door, the note).

## Recompiled

Dark Sun Recompiled built for the same DSCLOG2 (61f3e097: darksun-recompiled PR #38's entry lists, `tools/build_mod.sh
<mod> ravager`, one new miss BD1A1 noted by the run), `ravload_recomp.sh ravager-aurumvorax`, the dice log attached
(`RAV=$WORK/ravr ravdice.py`, rav.pid pointed at the program), the same steps. Pictures: DOSBox (scaled to 320x240)
on the left, the program on the right, in `logs/img/2026-11-30-templar/`.

- **The same**: the Aurumvorax fight (the party is on Computer Control in this save, so it fought itself: 9000 XP
  as in DOSBox), the cupboard's journal line and its six items, Oberhan's look box, talk and evidence lines
  (`oberhan-talk.png`), 10,000 XP and Ar'Anda's 7th Psionicist level with the same HP lines, two psionic picks
  closing the window, the cabinet's look box, its starry portal (`cabinet-open.png`) and question (`portal-ask.png`:
  the top panel matches to the pixel), the meeting's lines, Kalaobuta's 8000 XP, her body's items
  (`kalaobuta-body.png`: the same six, the last two in the other order).
- **Not the same, open**:
  - **The psionic pick window's first page**: DOSBox opened on Metabolic, the program on Kinetics; paging (the
    button at 117,140) goes Kinetics, Metabolic, Telepath, and Metabolic's page then matched DOSBox's but for the
    "PICK A PSIONIC POWER" line, gone after paging (`psionic-pick.png`). Whether DOSBox also opens on another page
    from a fresh load of the save is unchecked: the DOSBox run came straight on from making the save.
  - **The party right after a load** (`party-after-load.png`: DOSBox, the program, the pixels that differ in red):
    in DOSBox (`ravload.sh`, no dice log) Ar'Anda and Gerakis are drawn in dark greys (32,32,32 and 52,52,52) where
    the program draws skin (73,36,16 and 199,113,109); everything else matches. Both read the same Loader copy
    (`<mod>/dos/OBJEX2.GFF`, written by `ravload.sh`'s prepare at 03:35, the program started at 03:41). In the
    long DOSBox play with the dice log, Gerakis was skin as on the program. Not explained: next, the same load in
    both with the dice log attached to both, and the party's picture numbers (+19h) and cache slots read in each.
  - **The key on the door**: with the key on the pointer, three clicks on the door showed nothing on screen and the
    pointer stayed mode 3; a right-click put the key back in a pack, and by the time the party had walked, the door
    was open and the Aurumvorax fight already over in the dice log. When the use took is not known.
- **Not compared**: Kalaobuta's note. In the program's fight she cast Web, and its pictures stayed over the room
  after the fight; look clicks on the note's place there found nothing. Her charm by the party's own caster
  happened only in DOSBox (in the program Terrannus's Charm Mammal was saved against).
- **Tool notes**: the program's window must be focused before a `ravclick.py` (else a look click does nothing);
  the X pointer must be over its window, or the game's pointer sits at the edge and scrolls the map away (H brings
  the view back; with the pointer still at the edge it scrolls off again). Aim a look at the middle of a figure's
  drawn body: on Oberhan, his thing's top-left plus 22, 17 worked, the top-left did not. Running `ravload.sh` with
  the program's window at 0,0 sends DOSBox's load clicks into the program: start the program after DOSBox, or move
  one window first.

## Water

No water, jugs or waterskins in the Templar Quarter's rooms seen this leg.
