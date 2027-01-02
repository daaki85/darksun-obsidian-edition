# The playtest of 3.0.9 and 0.3.9 alpha, before their release

What Codex needs beside the prompt, 2 January 2027. The set-up of a Linux computer, the tools and the way to load a save are in
[`../playtest-3-0-8/README.md`](../playtest-3-0-8/README.md): "Set up", "Play in the wide view". Its builds are out of date. **Use the two commits below.**

## The build

| Repository | Commit |
|---|---|
| `darksun-obsidian-edition` | `512a008bc8cbe2b4b0fa98e4cac1f3dceca19d42` |
| `darksun-recompiled` | `d04e760f57b8a7423f1945825fa9b47903e7bfbf` |

Build from your checkouts:

```sh
git -C darksun-obsidian-edition fetch origin claude/release-3-0-9 && git -C darksun-obsidian-edition checkout --detach 512a008bc8cbe2b4b0fa98e4cac1f3dceca19d42
git -C darksun-recompiled fetch origin claude/release-3-0-9 && git -C darksun-recompiled checkout --detach d04e760f57b8a7423f1945825fa9b47903e7bfbf
git -C darksun-recompiled submodule update --init --recursive
rm -rf darksun-recompiled/build/ds* darksun-recompiled/build/ct
(cd darksun-recompiled && tools/build_all.sh $MOD/obsidian-edition)
```

We built this pair on Linux on 2 January 2027. With HD-2D on, both games started and loaded an old save: `Heroes.SAV` in Shattered Lands and `before-crypt.SAV` in Wake. Nobody has played
much of the joined build yet. If the branch is gone by the time you fetch, it has been merged: fetch `obsidian-edition` and `main` in its place, and check out the same two commits.

**The downloads as a player gets them** are needed for part 2, and for the HD-2D view's first start:

`gh run download 53240886081 --repo daaki85/darksun-recompiled --name darksun-recompiled-linux-x64 --dir new-download` brings the `.tar.gz` and the AppImage that GitHub built
from this commit. If you can't download it, pack it from your Recompiled checkout, in this order:

```sh
tools/pack_gcc_linux.sh build/builder-tools/linux/gcc
tools/setup_builder_tools_linux.sh
tools/package_linux.sh          # leaves the .tar.gz in build/release/
```

What players are told of this version is in `release-notes/v3.0.9.md` in the mod and `docs/releases/v0.3.9-alpha.md` in Recompiled. Anything there that isn't so in
the game is a fault to report.

## Part 2: an old version and the new one, side by side

Work on copies of both games' folders, so that each try starts clean.

1. Take the released Linux download of 0.3.8 alpha from the Recompiled repository's releases page (`darksun-recompiled-linux-x64.tar.gz`, it brings the mod 3.0.8) and unpack
   it into `old/`. Start it, show it the two games, build both, and play as the prompt says.
2. Unpack the new download into `new/`, beside `old/`. Start it. It finds the old version and asks.
3. Keep a copy of `old/`, `new/` and the games' folders from before the question, and put them back for each try. Compare `old/` before and after with `diff -r`.

What each answer should do is in `docs/PLAYING.md`, "Bringing your files from an older version", "Starting fresh" and "Staying with the old version".
Without a data folder both versions read the same saves in the games' folders, so **Start fresh** still shows those saves. That is meant.

## Part 4: the HD-2D view

- Tick **HD-2D view** on the Loader's Options tab, or `export DS_HD2D=2` before `wide/go.sh`. F7 goes through five angles and the normal view.
- It needs OpenGL 3.3. Without a graphics card, Mesa's software driver does it slowly, so don't judge the speed there, and say which one you had.
- The first start with it cuts the 3D maps, with a progress window before the game's window. `wide/go.sh` enlarges that first window and not the game's, so your clicks would
  miss. Start the game once, wait for its title, then run `go.sh` again. From then on it starts as before.
- On a computer with no graphics card we got about one picture a second at 1920x1080. Wait two seconds after a key before you take a picture.
- `DS_HD2D=0` turns the option off, and a number from 1 to 5 starts in that angle: 1 original angle with depth, 2 diorama, 3 diorama without perspective, 4 tactical, 5 original angle without perspective.
- Seen once here and not again: a half-giant drawn as a solid orange shape, in Wake, just after a load and F7 from angle 2 to 3
  ([picture](before/hd2d-orange-figure.png)). Say so if you meet it, with what you did just before.
- A party member behind a wall, a banner or another tall thing shows through it as a flat light-blue shape. That is meant. Any other color, or a shape with nothing in front of it, is a fault.
- Play with `DS_HD2D_STATS=1`, so that the log says what was drawn. If the orange figure comes back, keep the log, and write down the time since the load and whether it went away
  by itself.
- Without a graphics card a party member can be missing for some seconds after a load. It is worth a report if it lasts longer, or if you have a card.
- `DS_HD2D_STATS=1` prints what it does, and with it F8 switches the night for a look.

## Part 5: stereo sound and the echo

[The play log](https://github.com/daaki85/darksun-obsidian-edition/blob/512a008bc8cbe2b4b0fa98e4cac1f3dceca19d42/playtest/logs/2027-01-02-stereo-and-echo.md) has the places we used and what we measured
there. The program's `--wav` option records what it plays. With `DS_SOUND_STATS=1` its log says where each sound should be, and `soundsides.py` in `$MOD/playtest` reads how loud each side is. `DS_SOUND_STEREO=0` and `DS_SOUND_ECHO=0` do the
same as the two switches on the Options tab, but use the switches themselves at least once in each game.

## Ways to set things up

Memory edits are for a test only. **Never save after them over a save you need.** They need `JUMPS=1` before `go.sh`, `PT_TARGET=recomp`, and the folder `$MOD/playtest`.
The ways of round 4 still hold: [`../playtest-3-0-8/round-4/README.md`](../playtest-3-0-8/round-4/README.md), "Ways to set it up".

| For | How |
|---|---|
| The last battle | `../playtest-3-0-8/round-3/saves/wake/cosmos-before-lord-warrior-west-gate.SAV`. The ways after it are in `../playtest-3-0-8/round-3/README.md`, "Ways and traps near the endings". In `cosmos-last-fight-won.SAV` the party has only the lyre, so go on from the fight with that save's neighbour `ending-three-placed.SAV` if an artifact is missing |
| Kovar | `before-crypt.SAV`, then `startat.py --rav 0x43 15 70` |
| The Elder Brain | `../playtest-3-0-5/saves/wake/elder-brain/SAVQ10.SAV`: take that folder from `pr-assets` too |
| Skipped picks | [the play log](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/logs/2027-01-01-skipped-psionic-picks.md): the class, level and XP set in memory, then XP by a script. `startat.py` switches quick saves off: use `qsave.py 1 NAME` and `qsave.py load` |
| Mind Warrior | [the play log](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/logs/2027-01-01-mind-warrior-one-pick.md) |
| Thief skills | [the play log](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/logs/2027-01-01-juggling-close-quarter.md): how to give the foes slings, and who can't juggle |
| Flesh Armor | [the play log](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/logs/2027-01-01-flesh-armor-psionicists.md) |
| Archers | `fountain-user` in the mod's `playtest/saves/`: the guards there have bows |
| A robe's line | a plain magic robe, such as Wake's Robe +3, worn on the chest. The Veiled Robe has a story of its own |
| A spell scroll's line | Shattered Lands: a scroll that a preserver can learn from. `scrolltest.py shinobi give` hands some out |
| The Loader's "couldn't be made" line | put a damaged map in a **copy** of the mod: any text in `areas/sl/broken.json`. Then start the game |
| The line after **Build both** | the new download with no build yet and only one game's folder known to it. Start that game and choose **Build both** |

The thief kits in short:

| Kit | Juggling | Close-quarter Fighting | And |
|---|---|---|---|
| Assassin | never | as others | |
| Shinobi | check 2 easier | check 2 harder | |
| Ghetto Fighter | as others | check 2 easier, daggers only | |
| Military Scout | as others | never | backstabs under the open sky |
| Swashbuckler | as others | as others | who chose the dagger has AC 1 better in melee while holding one |

## Known here: don't report these again

Besides [`../playtest-3-0-8/known/00-already-known.md`](../playtest-3-0-8/known/00-already-known.md) and the list in [`../playtest-3-0-8/round-3/README.md`](../playtest-3-0-8/round-3/README.md):

- HD-2D: thin lines between some pieces of wall, and F7 has no button on a controller yet.
- Thornwall reads Spellthorn at once in every saved game. One from 3.0.8 or earlier stays a bone polearm +1 under that name.
- Picks that were skipped in a version before this one don't come back.
- Creatures on a map the party has been to keep their old movement in a saved game.

Everything else that you reported in rounds 3 and 4 should be gone. If one of those faults is still there, open its issue again with a comment.
