# Shattered Lands, second half: evening playtest of 12-28

Build 3.0.2 / 0.3.2 (mod 05ab9afcb, Recompiled 91f9b52), wide view, 1920x1080. Party of four around level 11.
Areas were reached with the test tool's jumps. Most fights were played by Computer Control with the foes set to 1 hit
point and the party's hit points kept up, so nothing here says how hard a fight is.
Pictures and saves are in `sl-second-half/`.

## Finds, worst first

1. **A party member vanishes for good in Balkazar's summoning** (real loss, MENDED for 3.0.3). Join Balkazar in the Wyrm School
   ("Very well. I'll join you.", then "Let's go! Onward to the temple!"). At "Vrock, you are dismissed!" the fourth member goes with
   the vrocks, with everything they carry. Every time: three times in Recompiled, once with 3.0.2 in DOSBox, once in the untouched original.
   Cause: the script notes which vrock to take off, plays a sound and a puff of smoke, and then takes off "the noted one". A member who
   steps aside in between gets noted in its place. Mended on `claude/vrock-dismissal` (fb7ed82a1), played with four, three and two members.
   The member doesn't come back by themselves. Load a save from before; otherwise VIEW CHARACTER's ADD brings back the roster's older copy.
   Picture after the mend: `four-members-after-the-mend.png`.
2. **Thank the magera politely and all of them attack** (medium, new, MENDED on `claude/magera-thanks` cf528eae7). With Balkazar dead the
   leaders in the Wyrm's Belly say "Thank you for saving our people. How can we repay you?" Answer "You're welcome. Goodbye.", or "Goodbye."
   in the next menu: "You're going nowhere!", and the leaders, the slaves and the Blind One are all enemies (two of two). Both goodbyes point at
   the first meeting's challenge. The original's script has the same bytes. A party that had passed itself off as Balkazar's ally should
   hear "We are happy to serve Balkazar and his allies." there instead (read, not played). Mended, they say "We'll be here if you need anything in the future."
   and the party goes in peace (both menus played). Balkazar's death was set by the test tool for this.
   No other goodbye in Shattered Lands' talks leads straight to blows, but the one meant to. Picture: `magera-attack-after-the-thanks.jpg`.
3. **Goburnix can wait at the wall of flames for good** (medium, new, MENDED on `claude/noted-creatures` 5eaaf7a11). In Dagolar's tunnels,
   take Goburnix along ("Okay. Let's go see Dagolar.") and look at the wall of flames while he is more than 7 squares from it. He "motions for you to get
   out of the way", stands still for good, and "Goburnix is still waiting for you to get out of the way." comes up every 6 seconds, wherever
   the party goes. The original's script reads the same. Mended, he walks into the flames from where he stands, and so does
   one in an old save (played with the save below). Picture `goburnix-still-waiting.png`, save `goburnix-waits.SAV`.
4. **The Blind One's speech can be missed whole** (medium, new, MENDED on `claude/noted-creatures`). If he can't see the party close by (8 squares)
   when he reaches the slaves, his speech is skipped: the experience comes without a word and Balkazar's four babau attack out of nowhere.
   The original's script reads the same. Mended, it is always told: `speech-heard-from-afar.png` (from the next room, 17 squares away),
   and near him as before: `blind-ones-speech.jpg`, save `after-the-speech.SAV`.
5. **Three more scenes with the order of commands of find 1** (only read, never seen to take a member; MENDED on `claude/noted-creatures`).
   Keldar's slimes going in the brilliant light, the beasts summoned by the druid in the city, and the figure who says "Stop! Go no further! My power is
   limitless". All three were run in the game with the mend; the slimes in their real place, with the whole party left standing.
   Not looked at further: Wake of the Ravager GPL 99 at 702h has two moving effects before the same command.
6. **A long name runs over the edge of the look page** (small, new, MENDED in Recompiled, `claude/look-page-long-name` 2f6423d). Seen with the
   spider queen. Pictures `queen-name-over-the-edge.png` and `queen-name-mended.png`.
7. **68 slips in the game's talk** (small, MENDED on `claude/talk-typos` 788d06c02). All of the game's talk was read line by line: words missing or doubled,
   wrong forms, missing spaces. All are the original's. Three were then seen right in the game.
8. **Tanelyv, the temple's guardian, is "chaotic evil" on the look page** (small, new). The sheet is a shadow's. Original: the same data.
9. **The party wasn't drawn for one text box** (small, once in five tries). In the healing chamber, with green stripes on the wall below.
   Picture `party-not-drawn-once.jpg`. The next four visits were clean.
10. **The healing chamber lowers extra hit points** (note only). Rick went from 101 to 92, his own full number.
11. **The mixing bowl by Balkazar's bed gives the extract to a party member** (small, new). The leader has to touch the bowl, and then a big
   figure's box covers it: a click on the bowl, even on the part one can see, says "GETS ITEM". From the north side, with a small leader, it
   works. Farther away nothing happens and no word says why. The original in DOSBox wasn't tried. MENDED on `claude/covered-bowl` 40168ce84 (Loader only, both games, played): a click where the bowl stands uses the extract, or the dagger, on it, whoever is in front. A click elsewhere on the member still gives it to them.
12. **Dagolar speaks of his brother as destroyed while he stands in the doorway** (small, the original's, left). Goburnix must be within about 15
   squares when Dagolar speaks. If he lags behind: "he must have been destroyed by one of my creatures", and he walks on through the fight. Mow, who
   is Dagolar in disguise, also stays by his door as a second man if the party left him there. Let both catch up and the scene is right.
13. **"Blind One lies! He was transformed!" changes nothing** (small, the original's, left). The slaves cheer and he thanks the party, as for the other two answers.
14. **Two notes on words, the original's, left alone.** In the magera's thanks (GPL 215) the reply "Yes, that's enough." to "Is that all?" stays in the menu
   when the next question is another one. And "the lava fields west of the fields" (GPL 34), whose meaning isn't clear.

## Played and in order

- The Terror Blade: extract in the bowl, the Stone Dagger after it, "Your dagger looks somewhat different now...". (That Notaku had been given
  the bloom was set by the test tool.) The Light of Dawn in the treasure room.
- Tanelyv's armor, with the line for full packs. The magera's thanks: help in the war, no more raids.
- A thing held on the pointer stays through a save, a load and a new start of the game.
- Refusals and hostile answers, all as the scripts mean them:
  - Wyrm's Belly and temple: the Blind One and Tanelyv refused, the slave leaders fought.
  - Undermountain: the Outcast threatened (he never talks again), turned down and won back; the queen's offer taken and then insulted; the prince
    refused twice; the queen killed, with the prince and the spiders hostile after; the Rebel Mindhome refused.
  - Dagolar's castle: Chaero threatened, the Wyvern Master joined and haggled with, Tara fed and fought, the druid refused twice, Tara insulted
    in her tower. No reward could be taken twice.
  - The caravan: Tobrian accused before his wine works, the trial lost with a lie. Paying with an empty purse ends it in peace; "No" brings
    "How dare you!" and the guards.
- Dagolar's tunnels under the sewers (area 27h), which no list had covered: Mow's talk, Goburnix's whole talk and scroll, the wall of flames, both
  of Keldar's mad talks, Keldar and Dagolar killed (12,000 experience), the organ's light, one of the vat's worst outcomes (everything the party carries
  falls on one square: 35 things before, 35 after).
- The Door of Eyes: without the necklaces it takes about half the party's hit points; with all four worn it opens. The guards' mute talk.
- Goburnix beside his brother: Dagolar's words, Goburnix and Keldar both destroyed, then the fight. The party stayed whole.
- The organ's other end: the slimes go, eight shadows close in on Dagolar, and he becomes a cauldron of skulls with his things beside it (12,000
  experience). Picture `dagolar-and-the-shadows.png`.

- Four heavy bones on the plate: each throw's own line, the flames gone with the fourth, 1,000 experience. (Three of the bones were set down by the
  test tool.) The bone has to be used on the plate, seen above the arch; on the flames themselves nothing happens and no word says so.
- A jar of slime on the circle and Dagolar's Book: the reader loses 10 hit points, and the slime turns into a Dagolar Slime and attacks.
- The vat: too far away it says so and the powder stays in hand. A real powder that did nothing one can see; and by running their piece of the
  script, the nine tenths of everyone's hit points, the jump to the room by the Door of Eyes, a zombie, and a friendly slime. The other zombies'
  and slimes' cases weren't run one by one.

## How it was played, so you can weigh it

Foes had 1 hit point in most fights and the party's hit points were kept up. Areas were reached by jumps, so the ways between them weren't walked. The organ's light and its shadows, the vat's
outcome, the guards' fight and the three scenes of find 5 were started by running their piece of the script.
One fight was played at full strength, all four under Computer Control and starting at three quarters of their hit points or less: Dagolar, Keldar and the slimes
(35 hit points each). The party killed Dagolar and one slime, then fell to the rest; the defeat led to the main menu and a save loaded from there.
One such play doesn't show that the fight is too hard: nobody led it.

## Water, for resting one day

A bowl of water beside the big oven in Dagolar's tunnels (about 25,67), and a round basin in the room west of the flames (about 12,44),
and the fountain by the statues north of the Door of Eyes (about 96,66).
