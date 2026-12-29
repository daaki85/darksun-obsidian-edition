# 3.0.4's plays: a full disk, deaths in a cloud, S, T and El's temple (2026-12-29)

For 3.0.4. DOSBox, the mod's branch `claude/release-3-0-4`; the cloud on a trial join with pull request #1890.

## Saving on a full disk (`save_needs_room`)

Each game's folder on a tmpfs of its own (60 MB for Shattered Lands, 400 MB for the sequel), filled with `dd`
once the game was loaded; saved with F1 in slot 1, over the save loaded.

| | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Disk full, saved twice or more | NO ROOM ON DISK, then FAILED TO SAVE THE GAME!, the game going on | The same |
| SAVE01.SAV and DARKRUN.GFF | The same bytes after each try | The same bytes after each try |
| Room again, saved | GAME SAVED, a new file | GAME SAVED, a new file |

The control: with no Loader attached the sequel's small save still fitted its files' last pages and was written.

## Deaths in a lasting cloud (#1890)

Memory edited for each, nothing saved. The scene came once each time, and the experience once.

| | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Outside a fight | A prisoner given Keldar's death script, in Cloudkill's cloud: "As Keldar falls" | A Sundew given Yiss's: "For killing Gamemaster Yiss", 8,000 XP each |
| In a fight | Keldar himself at 1 HP: the scene at the round's turn, the fight ended as it should | A miner given Yiss's: the same |
| Without the fix | The same death, no scene | Not run |

Party members killed by the cloud set off nothing.

## S, T and El's temple

- **S in a shop** (Shattered Lands, `selling-junk-celgor`): 9 things sold for 119; pressed again, "NO PLAIN GEAR TO SELL" fits its box.
- **T on a body with coins** (Shattered Lands, `mikquetzl-dead`, a club made object 1386 and an armour made 1393 in memory): the coins went
  into the purse, 250 ceramic pieces, and object 1393 into the pack as an item.
- **El's temple pays once** (the sequel): the five foes put off the map and the payment's routine (GPL 245 at 1730) called by script: 125,000
  for each member; called again, nothing. The fight itself was not played.

## Dark Sun Recompiled, wide screen (640 by 360)

- **The first click on the map ended Shattered Lands.** The clicks on small things called the game's finder from its middle, and Recompiled
  calls whole functions. Mended in the helpers (it is called from its start); both games' test runs are clean since.
- **Shattered Lands**, `pens-after-arena`, the bag and the chest in the pens' room: a click in the bag's ring, off its picture, opens the bag;
  just outside it nothing opens. The chest opens on its picture. The walk arrow walks.
- **Wake of the Ravager**, `ravager-templar-offices`, two bodies beside the party: clicks in their rings open each one; two clicks outside, nothing.
- **Citlali behind a dead companion** (the evening playtest's save): clicked with the eye, her own page opens.

The rest at 320 by 240 (`DS_WIDE=0`, for the kit's clicks), the Loader's dice log attached after the load:

- **A dead companion** after a change of area, the half-giant (Shattered Lands, area 10) and Gerakis (Wake, area 3Ch, two changes): three figures,
  not four. The party walks on without him.
- **Blade Barrier and Wall of Thorns** (Shattered Lands, `fountain-user`, Ester at 15th): 2,901 and 9,201 seconds in the event queue, as in DOSBox.
- **Reverse Winds** (Wake, Terrannus made an air cleric of the 30th): 180,021 seconds, as in DOSBox.
- **Channel Stench** (Wake, the same cleric, on the map): the friends in it roll their saves, some fail, and the priest is never asked. A dead
  companion rolls too, though it does nothing to him: the game's own, left.
- **S in a shop** (Shattered Lands, `selling-junk-celgor`): with a 45-piece thing of Gerakis's made the Stone Pick (1381) in memory, the offer falls
  from 119 to 74, eight things are sold and the pick stays; pressed again, NO PLAIN GEAR TO SELL.
- **El's temple** (Wake), his death's own scene run by script (GPL 246 at 1550): his cries, 75,000, the call into the payment, and back to
  Surrakina's "Now that El is dead", with her still there and nothing paid for the whole fight. With all five off the map the payment
  (GPL 245 at 1730) pays 125,000 each (the second call, which pays nothing, was seen in DOSBox alone). The fight itself, blow by blow, was not played.

## The small fixes in talk, loot and light, on Dark Sun Recompiled

Memory edits and scripts run by `startat.py --run`; nothing saved.

- **Kurzak at the arena's gate** (Shattered Lands): "You got here fast!..." without Mirlon, "Come on then, don't stand around." with him.
- **The stalker's pen** (GPL 137) with its button pressed (flag 518): nothing said. The search without it (519 alone) was not run beside it.
- **The Skull Elder** (GPL 122): "Thank you for sharing your wisdom." brings "Is there nothing more you would ask?" once. Reached through "Where is
  Dagolar?", not the staff.
- **T in Wake of the Ravager**: the offices' gray chest (region 32h, square 88,22), opened just after its scroll was given, with the leader's status
  set to 8 (Gone). The next member took the four kinds of things and the coins went to the purse. The log told it once, with no "receives" lines after.
- **Night in Tyr's offices** (Wake, 23:00): in the street the header's byte is 5Dh (night, dark, three under the sky), inside the offices 10h (night
  alone), so nobody there has the moonlight's -1. Read from the running game; no blow was struck.
- **Prosser** (GPL 227) says "Goodbye, Prosser." Not played: the other corrected lines, the names of the keys and the lemon, and Devouring Brain.

## The final build, on Dark Sun Recompiled

The mod at 43fb2743c, Recompiled at 1dffb85's entry lists, 320x240, nothing saved.

- **Shattered Lands** (`legcrusher-fountain-user`): Legcrusher's speech, the fight by Tab and Enter to its end (the log's hits, kill and experience
  right), and the look pointer opens a body beside the party, empty.
- **Wake** (`ravager-aurumvorax`): Oberhan's key picked up, the party put at his door, a click on the door opens it, with the Aurumvorax behind it.

## Learned

- On Recompiled the ring clicks need the Loader attached after the load, as Alt's names do: without them a click off the picture finds nothing.
- Call a talk script at its first line that is not a check (`startat.py --run`): begun inside a part that is called and returns, the talk
  ends in a busy game that shows nothing more. The Skull Elder: flag 431 set, then GPL 122 at 809. Prosser: GPL 227 at 12.
- `ravload_recomp.sh` takes its program from `$DSUN`: an old one with a new `DSUN_BUILD` ends at once with code 1.
- `ravdice.py` prints no talk; `RAV_JOURNAL=1` writes it to `$PLAYTEST_WORK/journal.jsonl`.
- `ravclick.py` moved no pointer in the 330x273 window on Recompiled: `xdotool` at the game's point plus 5,28 did.
- On a busy computer the title screens take longer than `loadsave.sh` waits: click LOAD SAVED GAME by hand once the menu is up.
- Wake's 8th-level priest spells for a test: `ravlevel.py set 1 40000 1 1,0,0 30,0,0`, then `ravmem.py slots=1:8:3`; C, then LEVEL to 8.

- `ravdice.py` found no saves' folder any more (quick saves read it from the Loader's lock file): it says its own now.
- `ravload.sh` attaches no Loader: what the Loader writes in the game's memory needs `ravdice.py` beside it.
- A person's death script can be hung on anyone near with `startat.py AREA COL ROW --run` and a 65h registration.
- `startat.py --run` takes about two dozen bytes: split a longer script over several jumps.
- A running play keeps a lock file in its mod folder, and `test_calendar_mailbox` and the journal's tests then fail there: play from
  another worktree than the one under test.
