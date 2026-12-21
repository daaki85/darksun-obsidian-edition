# Grey Isles Acts 3 and 4: faces in the night and the unmasking (2026-12-21)

Slices 3D and 4A of the plan, played in Shattered Lands (DOSBox, the Loader's patched game) from
`selling-junk-celgor`, with the staged maps 36, 24 and 16 copied into `areas/sl/`. Night was set
with `clockset.py 223200` (22:00), day with `180000` (10:00); the story words with `gameflags.py`
(outpost 164 = 2050: Met, Hired, Plea heard; word 178 for this slice). Fights went through
`fightout.sh` with `PT_NO_EDIT=1 HEAL=1`.

## By night on the isle

The gate guard bars the gate and asks who the party is. On the pier, a second guard knows nothing of
it, and "You tell us. What did we say?" ends in "You said... you said... Bah! Enough!": the pier
guard and two others become doppelgangers. Fight won.

![The pier guard's question](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/01-dock-guard-question.png)
![The dock masks revealed](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/02-dock-masks-revealed.png)

## By night in the village

The lane watch talks at the wade lane; the same hunter sits at the fire. Told "Your lane guard is
sitting by your fire", the shaman calls him, and he runs at her: one doppelganger, fight won.
Kivssan's spirit (gated on Plea heard until the Druid's isle exists) tells of Dirssa coming home from
the black ruins without the hunting songs, sets Kivssan spoke and gives 3,000 XP.

![The lane watch](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/03-lane-watch.png)
![Kivssan's spirit](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/04-kivssan-spirit.png)
![Kivssan: a thing with Dirssa's face](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/05-kivssan-dirssas-face.png)

## Dirssa unmasked

The shaman gathers the tribe. "Sing it, Dirssa. Every hatchling knows it." First try: only the two
guards changed and Dirssa was left half changed (two `reveal` actions in one talk: the game keeps one
arrival routine). The builder now takes a list (`{"reveal": ["self", "Chief's guard"]}`); replayed,
all three changed. Fight: Dirssa at 65 HP, his guards at 27; 3 rounds, won.

![Dirssa and his guards revealed](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/06-dirssa-and-guards-revealed.png)

The shaman's relic line first went to a full pack ("You can't carry any more!") and still set Relic
given and gave the XP. Now the flag and the 4,000 XP wait for the relic to be in a pack: replayed with
a full pack (nothing set, the line offered again), then with another member as leader (relic, flag,
4,000 XP).

## The patriarch unmasked

By day, the matriarch (Plea heard, Saw a false face) hears "We've seen faces that belong to others."
and calls the hall. The patriarch: "My wife has called the whole hall together. What is this?" -- "Ask
him, lady." The matriarch's question showed as narration under the patriarch's face; a message in a
talk now shows the emblem and puts the speaker's face back after it (replayed). "I... It was... Enough
of this!": the patriarch and his three hall guards change. Fight: 4 kills in 4 rounds, the patriarch at
65 HP. The matriarch then gives the signet and 4,000 XP.

![The hall called](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/07-hall-called.png)
![The matriarch's question, as narration](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/08-hall-question-narration.png)
![The patriarch and the hall masks](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/31f2dbf60dfa7c1f02409c8e243fcdf86ab3c3fa/pr-night-faces/09-patriarch-and-hall-masks.png)

## Not played

The cleric honoring Kivssan's stone; the Let in route through the gate by day; why the isle's dock
fight counted 2 kills of 3 in its first round (the third mask was not looked for).

## Water

No new area was reached, so nothing to add to ROUTE.md's water section.
