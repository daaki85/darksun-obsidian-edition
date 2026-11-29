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
for faults in its own program (its `docs/REPORTING.md`; it has a `CONTRIBUTING.md`, not yet read here).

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
| 2026-11-29 | Shattered Lands Enhanced | [What we found on its list of the original's bugs: each of the 37 entries, what the sequel's program says, and 14 more bugs](2026-11-29-enhanced-kept-bugs.md) | not posted |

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

## For Shattered Lands Enhanced (ideas, 2026-11-29)

1. **The note above** (written 2026-11-29): its list read against the program, entry by entry. What
   it adds to the list: why 19 of the entries can't be reached in the shipped game, where SSI's own
   sequel has a routine mended (the recent spells' panel, Extra Hit Points, the thri-kreen bite, the
   halfling's thrown test), and 14 bugs of the program that are not on the list.
2. **The rest of the program's bugs we fix, as a checklist.** A rewrite that plays exactly like the
   original has to carry each one. `gamepatch.PATCHES` has every fix with its file offset and the bytes
   it expects; a table of the bug fixes alone, by offset, can be drawn from it if they want one.
3. **What the original does, played.** Their reports ask "what the original does". Our DOSBox rig
   (`playtest/`) and saves can show it at a place they doubt, as it did for OpenDS's betas.
4. **Before anything is sent:** read their list again and set each entry of the note beside its
   heading there (the list could not be fetched on the day the note was written), and read their
   `CONTRIBUTING.md` for where such a note belongs.
