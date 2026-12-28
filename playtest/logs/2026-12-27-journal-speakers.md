# The Journal's speakers, 2026-12-27

Daaki's picture: the Journal calls the bound prisoner with the ring of protection Semyon, who is the arena's other
prisoner, and the line of the vulture's death stands at the end of that talk.

## Played (Shattered Lands, DOSBox)

- The arena, before the first fight: the prisoner under the vulture (object 1202, no creature, map 347, 579) and
  Semyon (object 318) have one portrait, 118, and one script, 5. Untying the first kills him; his body (1258) has the ring.
- The talk, the body's search, the 50 points and the line at the vulture (script 3), looked at just after, all came at
  the same game second, 938, with a CLOSE between every two windows. So neither the clock nor the windows tell the
  vulture's line from the talk's; the script it stands in does (`dsloader/saidin.py`).

## Seen on Dark Sun Recompiled, 1920x1080, before and after

The Journals were made by hand (`pagedice.py`'s `head` page) and shown by the unchanged Loader and by this one.

| Game | Before | After |
|---|---|---|
| Shattered Lands (`pens-after-arena`) | Semyon, with the vulture's line; Semyon | The dying prisoner; Narration (the vulture); Semyon |
| Wake of the Ravager (`ravager-roost`), names learned from others with those faces | Talo x3, Zydeko x2 | Rhone, Talo, Silvan, Nortemus, Nortemus / Zydeko |

The last stays with both names: both say that line.

## Learned

- A Recompiled takes the Loader's pages only if its mailbox (`DS_CALENDAR`) held a lone `?` as it started. Started
  over an old one, it never opens a page; start it again.
- Wake of the Ravager's memory is read only to the dice log but where a feature opens it: `journal.write_head` alone
  does nothing there and says True. Go through the log's own `_journal_write`.
