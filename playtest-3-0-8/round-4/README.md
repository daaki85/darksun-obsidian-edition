# Round 4: what changed after 3.0.8, and what round 3 left

What Codex needs beside the prompt, 1 January 2027. The set-up, the tools and the way to load a save are in [`../README.md`](../README.md).
Its "Which build" section is out of date for this round. **Use the builds below.**

## The build for parts 1 to 6

| Repository | Commit |
|---|---|
| `darksun-obsidian-edition` | `e97bdc8092a3a337d99dc20d3323c854c93b3927` |
| `darksun-recompiled` | `e375c0d9e2c0693f34422890a3265676f117f546` |

`packaging/obsidian-edition.txt` in Recompiled names an older commit of the mod: don't use `tools/fetch_mod.sh`, build from your checkout.
The programs still call themselves 3.0.8 and 0.3.8.

```sh
git -C darksun-obsidian-edition fetch origin obsidian-edition && git -C darksun-obsidian-edition checkout --detach e97bdc8092a3a337d99dc20d3323c854c93b3927
git -C darksun-recompiled fetch origin main && git -C darksun-recompiled checkout --detach e375c0d9e2c0693f34422890a3265676f117f546
git -C darksun-recompiled submodule update --init --recursive
rm -rf darksun-recompiled/build/ds* darksun-recompiled/build/ct
(cd darksun-recompiled && tools/build_all.sh $MOD/obsidian-edition)
```

We built it from these commits. Both games start, and an old save loads in each (`before-crypt.SAV` in Wake, your `Heroes.SAV` in Shattered Lands).

## The build for part 7

The newest `obsidian-edition` and the newest `main`, once, when you get there. Three changes may be in it by then:

| Change | Mod pull request | Recompiled's |
|---|---|---|
| Juggling, Close-quarter Fighting and five thief kits | 2088 | 551 |
| Gerakis's double spear and Thornwall | 2084 | its description names it |
| Mind Warrior: one power pick a level | search the closed pull requests for "Mind Warrior" | the same |

Play only what is merged in **both** repositories. The two fit together when this prints nothing:

```sh
cd darksun-recompiled
for x in "ds1o DSCLOG.EXE" "ds2o DSCLOG2.EXE"; do set -- $x
  [ -d entries/$1-$(md5sum < $MOD/obsidian-edition/dos/$2 | cut -c1-8) ] || echo "no lists for $2 yet"; done
```

If it prints a line, the second repository is not ready. Skip part 7 and say so.

## What changed since round 3's build, and how far it has been played

| Change | Pull request | Played already | Not played |
|---|---|---|---|
| **Movement by the books.** In a fight, dwarves and halflings move 6, half-giants 15, thri-kreen 18, and many creatures changed. Old saves too | 2080 | The four races, an Air Drake, an earth elemental, a zombie, a dwarf in all of Promere's Armor | Wake's water elemental (moves 6), fire elemental (12) and the verini (15). A whole fight or a walk with a slow party. A druid who changes shape |
| **Tend Wounds** for the Rescuer, a half-elf cleric and ranger, from ranger level 6 | 2083 | One fight in each game | A Seeker and a Rescuer in one party. A dead or unhurt member. A lost fight |
| **Spellbooks** in Wake for thieves of level 21 and for Shinobi | 2082 | Learned, unread, failed and refused | A save and a load after learning. Casting the spell. A spell the thief knows already |
| **The double spear and the lotulis** work differently | 2087 | Both traits in both games | Foes with the double spear's twirl. Two members with one. What happens when the second enemy dies first |
| **Shines** of magic items made in the map editor | 2086, 2090 | Blades in a chest, one in the hand | Armor in the new colors. Shattered Lands' cloak, wand, necklace and flask. The editor's own two boxes, by hand |

What each of them should do, with the numbers, is in the pull request and in `CHANGELOG.md` at the mod's root.

**The double spear**, with a weapon spec: every attack stays, and one more goes to a *second* enemy beside the wielder, for 1 less damage. Alone with one
enemy there is nothing extra. Spec or not, an intelligent enemy it attacks has -1 to hit and damage that round and the next, once a fight.
**The lotulis**, with a weapon spec: the last attack goes to a second enemy, and AC is 1 better against melee only. The sheet doesn't show that 1.
Wake's dice are the book's now: lotulis 1d10, 1d12 to a large target, double spear 1d8.

## Ways to set it up

All of these change memory only. **Never save after them over a save you need.** They need `JUMPS=1` before `go.sh`, `PT_TARGET=recomp`, and the folder `$MOD/playtest`.

- **A creature in front of the party, in Wake.** Jump to a street in Tyr and put it there with one command:

  ```sh
  python3 startat.py --rav 0x32 COL ROW
  python3 startat.py --rav 0x32 COL ROW --run 2591HHHH8f018fXX8fYY8f068f00
  ```

  HHHH is the object's number in hex, XX and YY the square. Fire elemental 423 is `01a7`, earth 424 `01a8`, water 425 `01a9`, a verini 62 `003e`.
  Then make it an enemy and start the fight as in [the movement log](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/logs/2027-01-01-book-movement.md), "Learned".
- **Another race, class, level, kit or weapon spec**: `profset.py MEMBER race=4 cls=2,13 lv=9,7 kit=1 enemy=5` makes a half-elf Rescuer. In Wake it is
  `profset.py rav MEMBER ...`. `spec=double_spear` or `spec=lotulis` gives the weapon spec. A ranger without a species enemy gets the window for it first.
- **A Wake thief at a spellbook**: [the log](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/logs/2027-01-01-ravager-thief-spellbooks.md) has every command, and the places to click at 1920x1080.
- **Weapons**: `giveobj.py` in Shattered Lands, `ravitemset.py` in Wake. `placefoe.py THING 1 0 1` and `THING -1 0 1` put an enemy on each side of a member.
- **A Wake chest**: `playtest/saves/ravager-storeroom-done` stands in the Templars' offices, before the grey chest in the southwest room is opened.
- **Wake's world map**: in `round-3/saves/wake/before-crypt.SAV` Tyr, the Volcano and the Mines are lit, but the Mines say "No road you know leads there."
  The road goes through Humbleton (area 1), which that party has not walked. So go there once: `startat.py --rav 1 120 87`, or a square away from the road,
  where a talk and robbers wait. Then press O, and travel to Tyr or the Mines. The Volcano and the Giants' Isles are reached by tapestry alone.
  I saw the map and its refusal. I didn't finish a journey.
- **The map editor**: on Windows `Area Editor.bat`; on Linux `cd` into `obsidian-edition` and run `python3 -m dsloader.editor`. Its guide is
  `AREA-EDITOR.md`. Work in a copy of the mod's folder, so that the test map doesn't stay in the build.

## Known here: don't report these again

Besides [`../known/00-already-known.md`](../known/00-already-known.md) and the list in [`../round-3/README.md`](../round-3/README.md):

| Where | What |
|---|---|
| Recompiled 547 | Wake's last battle ends with a stack overflow after Shandra backstabs the Tarrasque |
| Recompiled 549 | One villager in Teaquetzl keeps moving after F6 |
| Mod 2077 | The combat log vanishes and Tab stops after targeting a Greater Earth Elemental near Kovar |
| Mod 2078 | Kovar offers two blank replies |
| No issue yet | Shattered Lands: a fight stands still for good on a guard's bow shot, the arrow hanging in the air, while the pointer rests at the screen's edge |

All five are being mended now, so **leave Wake's last battle and Kovar alone** in this round. Keep the pointer away from the screen's edge in fights. If a fight
stands still on a shot all the same, that is worth a lot: write down where the pointer was and whose shot it was, and keep the save and the log.

Also known: creatures on a map the party has been to keep their old movement in a saved game. A saved game that holds Thornwall as a polearm keeps it so.
DOSBox shows gold and red shines as fire, and silver as blue.

## What round 3 left

- [`lines-left.md`](lines-left.md): the 45 lines still to be seen, with a way to each.
- **Chests and bodies with a full pack**: a chest in both games, a body in Wake.
- **Wake's world map**: a journey that arrives.
- **Creatures of the Grey Isles**: the wall-walker walking in the open, the wood golem's walk, blow and fall, the obsidian golem's fall, and one silt horror's fall with nothing in front of it.
- **Leaving a window**: see part 6 of the prompt.
