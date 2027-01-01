# Round 3: the parts of 3.0.8 that nobody has played

What Codex needs beside the prompt, 1 January 2027. The set-up, the tools and the way to load a save are in [`../README.md`](../README.md).
Its "Which build" section is out of date for this round. **Use the two commits below and no others.**

## The build

| Repository | Commit |
|---|---|
| `darksun-obsidian-edition` | `9142b96edb0ef7319c7cbf22e4dd8628fd0becc8` |
| `darksun-recompiled` | `b84f96eee7227eeaa1a3189d1caf814d263c91a6` |

It is 3.0.8 and 0.3.8 alpha as released, and the writing changes that came after them. The programs still call themselves 3.0.8 and 0.3.8.
`packaging/obsidian-edition.txt` in Recompiled names an older commit of the mod: don't use `tools/fetch_mod.sh`, build from your checkout.

```sh
git -C darksun-obsidian-edition fetch origin obsidian-edition && git -C darksun-obsidian-edition checkout --detach 9142b96edb0ef7319c7cbf22e4dd8628fd0becc8
git -C darksun-recompiled fetch origin main && git -C darksun-recompiled checkout --detach b84f96eee7227eeaa1a3189d1caf814d263c91a6
git -C darksun-recompiled submodule update --init --recursive
rm -rf darksun-recompiled/build/ds* darksun-recompiled/build/ct
(cd darksun-recompiled && tools/build_all.sh $MOD/obsidian-edition)
```

## The saves

Ours, from playtests of 3.0.2 and its first builds. Their parties were healed or strengthened by tools, so they say nothing about how hard a fight is.
Shattered Lands' goes into the game's folder as `SAVQ10.SAV`. Wake's do too, over the one that is there.

| Save | Where it stands |
|---|---|
| `sl/before-last-battle.SAV` | Korbnor, among the coffins, all four members well. The genie's bottle stands on the floor beside the party |
| `wake/before-crypt.SAV` | Tyr's north side (76, 12), just after Fermin's ambush. The Crypt has not been entered. `startat.py --rav 0x43 15 70` (with `JUMPS=1`) puts the party before Kovar, who speaks at once |
| `wake/crypt-kings-door.SAV` | the Crypt's Hall of Heroes, at the King's door |
| `wake/kings-house-portal.SAV` | the King's House, the portal open |
| `wake/cosmos-aravinda-first-talk.SAV` | the Cosmos, just arrived |
| `wake/cosmos-before-lord-warrior-west-gate.SAV` | the Cosmos, at the west gate before the last fight |
| `wake/cosmos-last-fight-won.SAV` | the last fight is won |
| `wake/ending-three-placed.SAV` | three artifacts are laid down. Ulf leads and has the lyre, which goes on the lower left statue |

We loaded all eight on this build and each opened at its place. Nothing was played from them except Kovar's first words.

Your own saves that fit: `reports/part-5/Heroes.SAV` and `Risen.SAV` (Shattered Lands), `reports/part-1/rest/Jcokwasd.SAV` (Wake).

## Ways and traps near the endings

- **Kovar** is the captive in the Crypt's south-west, at about (15, 70), chained to the wall. Promise to free him if he follows you. He takes a gift of
  armor or a weapon off whoever talks. That is the original's script.
- **Wake's last steps.** The Cosmic Scepter on a gate's cap opens it, and the last fight follows. The ruby goes on the upper left statue, the hammer on the
  upper right, the cup on the lower right (stand at 102,29), the lyre on the lower left (stand at 92,29). The wrong side says NO LINE OF SIGHT.
- **After the last artifact the pointer is the eye**, which pauses the game. Right-click it away, or the film never starts.
- A click ends a film. Escape and Space don't. So keep your hands off while it runs.
- **After Wake's credits the SAVE window is open.** A "load" by a script there saves over that row. Escape to the title first.
- **Shattered Lands' last battle**: use the genie's bottle on the floor and pick "I am ready to face Draj's army." The first wave takes minutes. F9 does nothing in a fight.
- A save copied in may open with the view on another room: press H.

## Known here: don't report these again

Besides [`../known/00-already-known.md`](../known/00-already-known.md):

- the Crypt's revenants never stop coming, and a second visit to the Crypt drops the Lord Warrior's scene (the original's way);
- the stairs out of the volcano's core show the dead templar's face;
- dead skeleton warriors lie on flat green patches in the Cosmos;
- two wall panels beside the King's door in the Hall of Heroes can be walked through;
- Arant's camp and Merzol's gladiators are hard. They stay as they are.

Seen once on older builds, so **do** look for them: Wake's ending film black from start to end (2 of 3 goes on 27 December, 0 of 3 a day later),
crossed swords lying on the Cosmos's floor, and in Shattered Lands a fight under Computer Control that stands still on a weakened member with Move 0.

## The new lines

[`new-lines.md`](new-lines.md) has all 96, with where each is said and the line before it. `read_text.py` in `../../writing-review-3-0-8/` prints a talk with its
conditions, so that you can see how to reach a line. Four were seen in the game already.
