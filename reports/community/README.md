# Notes for other Dark Sun projects

Reports written for the other public Dark Sun projects. OpenDS and yuan-ti read this repository, and
their own cross-reads pick these notes up. Any note can also be posted as an issue: that is the owner's
call, and each note's status line says whether it has been.

- [OpenDS](https://github.com/VirInvictus/opends) (MIT): a toolkit, bugfix patches (darkfix) and
  reverse-engineering notes for both games. It reads this repository and darksun-recompiled
  (its `docs/reports/daaki85-crossread-2026-11-23.md`).
- [yuan-ti](https://github.com/CalvinRodo/yuan-ti) (MIT, Calvin Rodo): an engine project whose
  script repairs this mod uses. Its `.github/instructions/ref_notes_from_obsidian.md` relays our
  findings.
- [Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced)
  (GPL-3.0, Arkana-Mechanika-Studios): a rewrite of DSUN.EXE 1.10 in C# that keeps the original's bugs
  on purpose and lists them (its `docs/ORIGINAL_BUGS.md`, 37 entries). One commit so far, its public
  export of 0.9.0; its README says it is not yet playable end to end (read 2026-11-29). Nine of the
  mod's fixes came from that list ([what was done with each
  entry](../enhanced-kept-bugs-2026-11-29.md)). Its README names neither this project nor the other
  two, and nothing has passed between us.

**Where the three projects talk** (as of 2026-11-25): OpenDS issue #13, "Hello from another person
attempting this", opened by Calvin Rodo (yuan-ti) on 20 October. OpenDS verified yuan-ti's
`GplRepairs.cs` there (23 fingerprints clean; seven of them darkfix's own fixes ported, seventeen of
yuan-ti's own finds), adopted its detour design, credited Calvin in darkfix-ds1 v0.1.4, and offered
its DOSBox differential harness for second opinions. Calvin answered that his code is open to anyone
("feel free to use anything I generated"), that yuan-ti aims at a playable engine more than
exactness. His newest comment there (24 November) says his work has slowed but he hopes to get back
into it, and that he has used some of the Obsidian Edition's work, talking with its author on Reddit:
treat yuan-ti as active. TimQuester's DarkSunTools adopted the
Apache-2.0 license after the same exchange (OpenDS issue #14). OpenDS's runtime QA packet is the
other open door: its sites R (the Trustee) and L (Legcrusher gone) are in the slave pens our saves
reach. Shattered Lands Enhanced is in none of this: its door is its issue tracker, whose bug form is
for faults in its own program (its `docs/REPORTING.md`), and its `CONTRIBUTING.md` asks for an issue
first ([what its pages ask](#for-shattered-lands-enhanced-2026-11-29)).

**Rules for what goes in.** Facts, file offsets and observations only, in our own words. No game data,
nothing from the private installation-files repository, no personal details. A note says which game
release it was checked against (GOG 1.10 unless it says otherwise).

Each note is a file named `YYYY-MM-DD-<project>-<subject>.md`, with a status line saying whether it
has been posted anywhere.

## Notes

| Date | For | Subject | Status |
|---|---|---|---|
| 2026-11-24 | OpenDS | [Cure Critical Wounds' dice and the GF123 flag (Alhena)](2026-11-24-opends-cure-and-alhena.md) | not posted |
| 2026-11-25 | yuan-ti | [Corrections to our 20 October notes, and the bugs found since](2026-11-25-yuan-ti-notes-corrections.md) | not posted |
| 2026-11-24 | OpenDS | [Runtime QA of darkfix-ds1 0.2.0-beta.4: the sewer grate played; notes on tracking and the halfling](2026-11-24-opends-darkfix-beta-qa.md) | not posted |
| 2026-11-29 | Shattered Lands Enhanced | [What we found on its list of the original's bugs: each of the 37 entries beside its name there, what the sequel's program says, and nine more bugs](2026-11-29-enhanced-kept-bugs.md) | not posted |
| 2026-12-21 | OpenDS | [Answers to three open contradictions in their 2026-12-19 ledger cross-check: Scare's save, Acid Arrow's rounds, ITEMS.BIN materials; and a correction: Alhena's visitor 212 has no creature record](2026-12-21-opends-ledger-contradictions.md) | not posted; its Acid Arrow answer was wrong and is corrected there |
| 2027-01-02 | OpenDS and yuan-ti | [Two corrections of ours (the Trustee's rounds, Acid Arrow), and 26 faults found since 21 December, both games](2027-01-02-opends-and-yuan-ti-finds-since-december.md) | not posted |

Older drafts for OpenDS, from before this folder: [the exchange draft](../opends-exchange-draft-2026-11-17.md)
and [six issue texts](../opends-issues-draft-2026-11-18.md).

## What else would help them (ideas, 2026-11-24)

Most useful first:

1. **Runtime QA for OpenDS's darkfix betas** (started 2026-11-24: site G played; R and L next). darkfix-ds1 0.2.0-beta.4 ships ten fixes switched off
   until someone plays them (their issue #18; `docs/qa/qa-packet-ds1-script-repairs-beta.md` asks for
   reports as `beta QA: <site> <pass/fail>`). Our DOSBox play rig (`playtest/`) and saves can run
   those checks, and several of the same repairs are already in our Loader. A pass/fail list with
   what was seen is the one thing they can't produce themselves yet.
2. **An update to our October notes for yuan-ti** (written 2026-11-25). yuan-ti carries our notes of 20 October
   (`.github/instructions/ref_notes_from_obsidian.md`, at their commit 9c1952b). Some of it has
   changed since: its section 1.3 says Hold Undead holds the living, which we later found is not so
   (the area code's sifting at 7A897h drops a living target first; DEVELOPMENT-CONTENT.md). An errata
   list plus what we have found since (thief skills, the dice log, rules) keeps them from building on
   the old claim.
3. **Things in our files that are not in OpenDS's.** The script buffer's size (our exchange draft,
   item 3; their detour repairs grow scripts), and a fresh comparison of GAME-BUGS.md and
   DEVELOPMENT-*.md against their known-bugs.md since their 23 November cross-read.
4. **Wake of the Ravager.** The Ravager port's findings (the party transfer, CHARSAVE.GFF for the
   active party, the rules of the second game) feed their DS2 work, whose headline is the mines
   elevator bug (their roadmap phase 7).
5. **The dice-log replay.** Their cross-read names the missing pieces (seed capture at DS:4124h, a
   replay, a diff). Whatever we build for it, described as facts, helps both.

## For Shattered Lands Enhanced (2026-11-29)

**What their pages ask** (`CONTRIBUTING.md` and `docs/REPORTING.md`, read 2026-11-29):

- An issue first for anything that is not trivial, and a wait for its answer. Their bug form, with a
  report file their program writes, is for faults of their own program.
- They reproduce the original's bugs on purpose and take no fix of the original's behaviour. A change
  in how their program plays needs proof of what the original does (a recorded case).
- The original is cited by its own coordinates and described in one's own words. Other
  reverse-engineering or decompilation projects are neither copied from nor mentioned. No game files,
  and no data from them.

**So the note is shaped this way.** It offers no fix and is about their list alone. Each of the 37
entries stands beside its name on their page (read 2026-11-29), with file offsets and in our own
words. Its text names no project but ours. Kept out of it, because the leads were yuan-ti's notes and
their rule is against drawing on another such project:

- that three of the four entries we had fixed before came to us that way (most PSP, yuan-ti's find,
  with its bonus tables that stop short of the top scores; the party's thief skill; Bless and Aid's
  "enemy beside"), the roster's DELETE being our own find;
- five more of the program's bugs: Scare allows no save (4222Fh, 79FEAh), Absorb Disease runs on into
  Strength's handler (79446h, 79470h), Cloak of Bravery's +4 asks for a flag no spell has (7B140h),
  Negative Plane Protection saves as against Vampiric Touch (7A7E9h), and a fight's music level is
  read with a word index (62FC0h).

They are on [GAME-BUGS.md](../../obsidian-edition/GAME-BUGS.md) with their credit. Whether to offer
them as well is the owner's call. Of the nine bugs the note does give, one touches a thing yuan-ti
noted first, the free cures at a rest. The bug itself, the Poisoned killed by what was read before
those cures, is our own find (seen in DOSBox, 2026-11-09), so it stays.

**How it would go:** a short plain issue on their repository that says what the note is and links it,
with nothing pasted. Their rule against other projects' material may well cover ours too: our
reading of the program is reverse engineering as much as anyone's. So the issue asks first and puts
nothing on their pages, and every claim in the note has a file offset they can read for themselves.
A text for it:

> **Notes on `docs/ORIGINAL_BUGS.md` from a mod of the original: reach, places and nine more bugs**
>
> We make the Obsidian Edition, a mod that patches the original DSUN.EXE 1.10. Your list of the
> original's bugs gave us the leads for nine fixes, for which thank you: the project is credited in
> our README and notes. In return we have written up what we read in the original at each of the 37
> entries: why 19 of them cannot be reached in the shipped game, where the sequel's program shows what
> was meant, three pairs of entries that are one fault each, file offsets for the routines the list
> names by `sub_...` alone, and nine bugs of the original that the list does not have. Everything is
> cited by file offset and described in our own words, from our own reading of the program, and none
> of it asks for a change in how your program plays.
>
> The note:
> https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/community/2026-11-29-enhanced-kept-bugs.md
>
> If another form would suit you better, or you would rather not have it, say so and we will leave it
> there.

**What else would help them:**

1. **The rest of the program's bugs we fix, as a checklist.** A rewrite that plays exactly like the
   original has to carry each one. `gamepatch.PATCHES` has every fix with its file offset and the bytes
   it expects; a table of the bug fixes alone, by offset, can be drawn from it if they want one (less
   the ones whose leads were another project's).
2. **What the original does, played.** Their reports ask "what the original does". Our DOSBox rig
   (`playtest/`) and saves can show it at a place they doubt, as it did for OpenDS's betas.
