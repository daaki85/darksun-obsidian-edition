# A first read of the player's manual

I started at the start page on `5fc523702`. The short manual works best as a reference. When it fails, it is often one click in the game that the writer took for granted. A new player could find the key to empty a body and still have no idea how to open it.

## Finding the answers

These are routes through the text links before editing. I counted each followed link, including a section link. Scrolling, typing in search and clicking in the game are outside that count. A missing answer has no click count. The new start page links to each task in one click.

| Question | Route from the start page | First impression |
|---|---|---|
| Install and start | 1 to Windows or Linux, 1 to Troubleshooting | Windows was clear. Linux stopped at the first game. The warning about converting saves matters before either route into Wake. |
| First party and kits | 1 to Characters, 1 separately to Kits | The ready-made party was easy. The five jobs in Worth knowing needed a four-person example. I found no beginner kit advice. |
| Everyday actions | 1 to the keys, then scroll back up | Walk and Look were there. Talking and picking things up lacked steps. The eye was mentioned on Wake's page. I found no complete sequence for armour. |
| Fight, end a turn, cast and use powers | 1 to the keys or 1 to Magic | Tab, Enter and Q were clear. The casting steps were good once I found them. |
| Heal, cure poison, rest, save and load | 1 to Magic, 2 via Magic to Rest, 2 via Characters to poison, 1 to the keys or 2 via Playing with the mod to saves | The healing link went to camp. The poison advice omitted the character level. The save keys were easier to find than the difference between numbered saves and QUICK. |
| Death | 2 via the keys and Common questions | Clear distinction between unconscious and dead. The spell level alone didn't tell me when my druid could help. |
| Transfer | 1 to Take your party into Wake | Clear steps once I found the button. The Options section was missing. |
| Switch off a feature | 1 to Options from Every time you play | The table said when changes take effect. The instructions for opening sections were above the landing point. |

When available, link **Your first evening** immediately under **Your first game** on the start page. A player who has just installed the mod can then follow one route through the first session.

## Ten changes in context

Line numbers refer to the draft before editing. The quotations are excerpts with link formatting removed.

1. `PLAYER-GUIDE.md:86` → `PLAYER-GUIDE.md`
   Before — “For original rules start without the Loader.”
   After — “Before playing Wake without the Loader, restore or convert your saves.”
2. `RAVAGER.md:92` → `RAVAGER.md`
   Before — “Tyr to the forest takes two hours, or two days by caravan.”
   After — “The caravan from Tyr goes to the Jann Oasis. For the forest, take the road to Humbleton.”
3. `PLAYER-GUIDE.md:16` → `PLAYER-GUIDE.md`
   Before — “Use Neutralize Poison, a fourth-level spell for druids and Healers.”
   After — “Once your druid or Healer reaches level 7, look under CLERIC at spell level 4.”
4. `PLAYER-GUIDE.md:65` → `CHARACTERS.md`
   Before — “Take two front-line fighters, a druid or Healer, a preserver for spells and a thief for locks.”
   After — “Make a half-elf who is both a preserver (wizard) and a thief. They can cast spells and open locks.”
5. `KITS.md:3` → `KITS.md`
   Before — “Turn on Kits in Options.”
   After — “Kits is on by default in Options.”
6. `RAVAGER.md:73` → `PLAYER-GUIDE.md`
   Before — “Open a body with the eye.”
   After — “Open a body by standing beside it and clicking it with the eye. If your party covers it, step aside.”
7. `PLAYER-GUIDE.md:22` → `PLAYER-GUIDE.md`
   Before — “Use it to talk, pick things up or inspect enemies.”
   After — “Talk to someone by choosing Look (the eye) and clicking the person. If a box opens, click the lips.”
8. `PLAYER-GUIDE.md:144` → `PLAYER-GUIDE.md`
   Before — “Casting is safe.”
   After — “Casting a spell doesn't give enemies a free attack. A hit earlier in the round can still stop you casting.”
9. `MAGIC.md:123` → `MAGIC.md`
   Before — “Full levels disappear from level-up choices and leave scrolls intact.”
   After — “TOO MANY SPELLS OF THAT LEVEL means you keep the scroll.”
10. `PLAYER-GUIDE.md:313` → `PLAYER-GUIDE.md`
   Before — “A druid or Healer can cast fifth-level Raise Dead even long afterwards.”
   After — “At level 9 a druid or Healer can cast Raise Dead at spell level 5.”

## Coverage and word counts

I examined the 18 sources below, their links and the generated manual. I used a text scan across all pages alongside close reading of the routes, prose and selected table entries. I compared earlier instructions and screen wording against `claude/second-patch`. The counts use the project's `tools/manual_length.py` rules.

| Page | Before | After |
|---|---:|---:|
| index.html | 3,529 | 3,591 |
| engines.html | 1,737 | 1,748 |
| recompiled.html | 3,168 | 3,165 |
| loader.html | 3,334 | 3,385 |
| player-guide.html | 5,108 | 5,558 |
| characters.html | 6,309 | 6,387 |
| magic.html | 5,004 | 5,140 |
| playing-with-the-mod.html | 3,291 | 3,375 |
| features.html | 2,533 | 2,538 |
| outfits.html | 1,280 | 1,194 |
| kits.html | 5,035 | 5,172 |
| ravager.html | 1,950 | 1,980 |
| weapon-specs.html | 4,414 | 4,328 |
| items.html | 10,835 | 10,856 |
| items-ravager.html | 4,575 | 4,580 |
| creatures.html | 6,434 | 6,434 |
| people.html | 5,320 | 5,331 |
| dice-log.html | 4,643 | 4,673 |
| Total | 78,499 | 79,435 |

### Redundancy

The general controls live in the Player's Guide. Wake links there for bodies and to Playing with the mod for journey times. Its save section links to the Loader's recovery steps.

### Irrelevancy

The introductions to Outfits and Weapon specs now explain what players see and choose. I removed the comparison with unmodified attacks and the documentation preambles.

### Length

The clearest reason to grow was the missing sequence between an action and its result. I set section guidelines after rewriting. The generated creature reference stayed unchanged.

### Consistency

The route in `RAVAGER.md:92` disagreed with `dsloader/travel.py:65–76`. The road to Humbleton takes two hours. The caravan to the Jann Oasis takes 48. The rest advice in `MAGIC.md:504` also needed the exception in `dsloader/camp.py` for a wait of at least eight hours.

### Clarity and organisation

The home page now leads to actions directly. I kept the key table beside the instructions for acting in combat. The word “save” in the guide's contents now says “saving throws” where it means resisting harm.

### Patch notes

These are documentation changes. I added an unreleased changelog entry and ran the patch-note and version tests. No release or game rule changed.

### Loader

I checked `viewer.py` for the transfer button, section names and separate quick save and autosave boxes. I checked `ravtransfer.py`, `namedsaves.py`, `quicksave.py` and `savepages.py` for what happens to the files. The FAQ now directs readers to Wake's conversion procedure.

### Other player pages

I checked the log example against `ledger.py` and `palette.py`, weapon types against `specialize.py`, the gear and clothing introductions against `restrict.py`, `ravtransfer.py`, `classoutfits.py` and the outfit checks. I split the volcano timers using `ravscripts.py`. The player pages with story details have warnings, including near the travel restrictions and new content.

### Missing steps

The older guide distinguished Talk, Use and Pick Up. The earlier Characters page gave the two healing milestones. I checked the key and loot sequences against `keysscreen.py`, `loot.py`, and the recorded inventory and body checks in `playtest/PLAYTESTING.md:1812–1821,1895–1906`. I used the class and spell tables, `kits.py`, `kitpages.py`, `intlearn.py`, `elvenevenings.py`, both games' REST_PRE routines and the Wake level check at 8CDB9h for spell and poison advice. The two kit recommendations are suggestions.

### Screenshots

I inspected `save-pages.png`, `ravager-save-pages.png`, `fire-ring-menu.png` and `use-slots.png` for the controls and labels discussed here. I did not retake pictures or visually audit the entire gallery.

### Tables

The creation panel's generated index was identical before and after. The option, weapon, class, spell and kit data tables stayed intact. I changed the travel destinations and a FAQ answer. I did not independently replay every encounter or verify every unchanged item and monster statistic.

### Feature list

The warning at the start of New content now travels with the first entry. The game labels remain in place. No extra list or new feature was needed.

## What remains

The start page now covers the eight routes. A guided first session would still help with deciding what to try first. The reference lists belong on their own pages. I did not run a fresh playthrough, a Windows installation or a transfer of a player's own saves. I kept Wake's existing resurrection percentages and did not independently establish those odds.
