# Fixes for Obsidian Edition 3.0.4: the helper and the games' own program

Brief for Codex, 29 December 2026, the second of two. The first, `1-fixes.md` in this folder, has the scripts, the Loader, text and docs. **Read its sections "Where everything is" and "How to work": they hold here too.**

Dark Sun Obsidian Edition is a fan mod of two DOS role-playing games, *Dark Sun: Shattered Lands* (1993, "SL") and *Wake of the Ravager* (1994, "Wake"). Daaki owns the project and has asked for these fixes. The mod adds a small DOS helper program beside each game (`obsidian-edition/dos/dsclog.asm` for SL, `dsclog2.asm` for Wake), and small corrections to the player's own copy of the game (`dsloader/gamepatch.py` for SL, `dsloader/ravager.py` for Wake). This brief is ordinary bug fixing in those two places: quests that miss an event, a save that isn't handled well when the disk is full, a click that finds the wrong figure.

If you can't take an item, say which one and go on with the next. Claude will do what is left.

## Rules for this part

- **Tell us about every change to a helper or to the game's program.** Dark Sun Recompiled needs its lists of entry points made again for each. Claude makes them. Write "Needs Recompiled's lists" at the top of the pull request.
- **Put all helper changes on one branch**, `codex/helper-fixes-3-0-4`, one commit a fix. The assembled helpers can't be merged by git. Fixes without a helper change get their own branch.
- Both helpers are nearly full. Say how many bytes each change costs, and stay inside the margins the tests check. See `DEVELOPMENT-INTERNALS.md`, and its list of the game's bugs left alone, before you change a place near one of them.
- Prefer a mend in the Loader or a script where one does the job as well.
- Test in DOSBox by the guide in `playtest/`. If you couldn't play a fix, say so.

## The fixes, in this order

### 1. Both games: scenes that wait for a death don't start when a lasting cloud or fire makes the kill

- **Cause, read in both programs, not seen in play.** A blow or a spell that brings a creature down does three things in order: the damage, the script tied to the one struck, and then the dead are taken off the map. A lasting cloud, web, wall or fire does the first and the last, and never the script. The quest hears nothing, in a fight or outside one.
- **What the mend must do.** After the damage, if the victim is down (status above 2), run the script of the one struck, and only then take the dead off the map. Only for one who is down: the same script also turns a peaceful person hostile when struck, and a step through smoke must not start that.
- The places, the traps and how to see it are in `lasting-areas.md` in this folder. The idea for the mend there is untried.
- **Done when** a quest foe killed by a cloud starts its scene once, in a fight and outside one, and a kill by a blow, a spell or a weapon that casts a spell still starts it only once.

### 2. A second save on a full disk ends the game

With the disk full, a save fails with a message. Saving again without loading first ends the game. The older save stays good.

- Not traced. The Loader already refuses F5 and autosaves under 4 MB free (`DISK_LEAST` in `quicksave.py`), so the fault is probably in the game's own SAVE window. That is a guess.
- Find first which game or games do it, and whether the original does it without the mod.
- **Done when** a failed save can be tried again as often as the player likes, the older save is never touched, and a save works again once there is room. A check by the Loader before the SAVE window writes is as good as a mend in the program, if it is sure.
- Use a small scratch disk of your own to fill up, never the machine's.

### 3. Both games: a dead companion hides whoever stands behind them, and stands upright after a change of area

- The game doesn't draw a body for a dead companion, but clicks still find them. In Citlali's store in Draj a click on Citlali opened the dead half-giant's page. Save `citlali-behind-the-dead.SAV`: click her with the eye.
- After a change of area the dead companion stands on their feet where the party arrived, and stays behind (`dead-half-giant-stands.png`, save `dead-half-giant-stands.SAV`). The untouched original draws them the same way (`dead-half-giant-original.png`).
- **The clicks.** The search is the game's own: SL 25B52h, Wake 29DBDh. The mod already hooks it (PROBE_HIT, the patch "hit" in `gamepatch.py`; `DEVELOPMENT-SCREENS.md`, "Under the pointer"). It takes the front thing whose map record has bit 10h at +0, a picture (+0Fh is not FFFFh) and a dot under the pointer. Guess, not checked: a dead member keeps that bit and picture. Passing over dead party members there could mend it. Dead is status 5 in SL (+1Ch of the creature's record) and 7 in Wake (+14h). Check both in the code first.
- **The upright figure.** Which routine draws them on arrival isn't known.
- The clicks were seen in Recompiled and in DOSBox with the mod, and not tried in the untouched original.
- **Done when** a click goes to the living person behind, and the dead aren't drawn standing. Raise Dead and taking the dead one's things must still work, both on the map and by the portrait.

### 4. SL: the mixing bowl by Balkazar's bed gives the extract to a party member

The leader has to touch the bowl, and then a big figure's box covers it, so a click on the bowl says "GETS ITEM". From the north side, with a small leader, it works. The place in the program isn't known. A mend in the bowl's script or the Loader would do.

### 5. Wake: Curse also hits your own summoned creature

It gives -1 to the party's summoned creature and spares the party. It should spare both. Check Bless and the other spells that tell friend from foe in the same way, and SL.

### 6. SL: "FRIENDS" in capitals on the portrait line

It stands beside "Mirror Images". The mod's other new effects do the same. The `ns_name_` texts in `dsclog.asm` serve both the spell and the effect line, and the spell's name on the USE screen should stay in capitals.

### 7. Wake: Shillelagh and Flame Blade with a weapon in hand spend the slot for nothing

The slot is spent, the log says how long the spell lasts, then "Failed, weapon in hand". The original does this. Refuse the cast before the slot is spent, with the same words, and write no line about how long it lasts. If that needs more than a small change, stop and describe it. Check SL.

### 8. Wake: small things on the floor take a click only on their drawn dots

Alt draws a ring round bones and small things, but a click inside the ring often misses. One skeleton took eight tries. **Look only:** say what it would take to let the ring's area count when nothing else is under the pointer. Daaki decides after that.

### 9. Wake: Channel Stench's cloud also takes those beside the caster

Its cloud (area 43h) reaches people beside the caster, and sometimes the caster too. Known place: it needs a row of its own in `HS_AREAS` in `dsclog2.asm`. Its range is already mended on `claude/wake-spell-faults` (b528c2716), so start from a base that holds that commit. Read the spell's text for whom it should reach.

## Leave these alone

Everything under "Leave these alone" in the first brief.

## When you report

One table: item, cause, pull request, bytes used in each helper, how you tested it, whether you saw it in the game, and which games you checked. Then the items you left, each with what you found out. Sign *Codex*.
