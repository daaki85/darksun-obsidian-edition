# 2026-11-29: Helmine's Net +1, through the game's own interpreter

**Under test**: the Loader's `helmine_net` (dsloader/ravscripts.py): Helmine's talk (GPL 3), after it hands over
the Stalker Cloak (TAKE 5Ch of the cloaks from her, 1Eh making one, GPL 27 at 491 handing it to the active member
or dropping it at their feet), does the same for one Net +1 (object 735). Branch `claude/helmine-net`.

**How**: `ravload.sh ravager-roost` (the Loader's copy, with the change), then `ravprobe.py 1404cc0003`: Reyhan's
talk replaced by a CALL of GPL 3 at 4CCh, the hand-over itself, so the real, changed script runs in the game's
interpreter (reaching Helmine in play needs the Clouds and the drakes' nest). Then the look on Reyhan
(game 150,128: two right clicks, a slow press).

**Seen**: `ravitems.py 0 1 2 3` before and after: Thy'rokh (the active member) gained item 205, type 28, power 18
(the Stalker Cloak: Invisibility) and item 206, type 71, power 137, plus 1 (the Net +1), both in the pack; the
talk then went on to Helmine's next words ("My tribe will repay you handsomely...", `ravtext.py`), so the detour
came back to her script. In the inventory both show, the net with the Loader's new picture:

![Thy'rokh's pack](img/2026-11-29-helmine-net.png)

Reyhan has no cloak or net, so the TAKE of one from the talker (-1) took nothing here; with Helmine it takes one
of her two, as it takes her cloak.

**Ended** by killing DOSBox by pid, unsaved; the lock released.
