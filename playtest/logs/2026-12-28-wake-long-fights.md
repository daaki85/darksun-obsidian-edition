# 28 December 2026 · Wake's long fights with 3.0.2's new rules

**Under test**: `claude/next-release` (mod 2c01a1c06, Recompiled a869caf), then the mends on `claude/mislead-double-effects`. Wake of the Ravager on Dark
Sun Recompiled at 1920x1080. The party: a preserver 13, a plain thief 27, a Shinobi 23, a dual-class cleric in plate or a druid 14, all put into copies of
a save. No lost save, no lost item, no stopped game.

| Fight | Rounds | Seen |
|---|---|---|
| Ringing Mountains, won | 7 | level-ups of preserver, thief and Shinobi; the preserver's Mislead |
| The flayers' kitchen (0x3A), foes at 110 HP, lost | 20 | Mislead by preserver and plain thief, Improved Haste on another, falling, bleeding, binding, "YOUR PARTY HAS BEEN DEFEATED", back to the title |
| The same, foes' own HP, won | 15 | two bound members woke at 1 HP; the Shinobi's level window opened at LEVEL 4, no blank page; the autosave came 12 s after the fight |
| Silt giants (0x41) at 03:13, won twice | - | the night's roll: the plain thief d20 against WIS − 2, a new one each fight; the Shinobi and a half-elf none; the preserver −1 by moonlight |
| The flayers again with the mends, three times | 20, 6, 7 | below |

Also seen working: Raise Dead by a druid (d100 against CON, CON −1, 1 HP, can't act; at CON 1 "gone for good"), F5 and F9 with raised members, the rest
that ends their weakness, "NO SPELLS IN ARMOUR" for the dual-class cleric's preserver spells while the cleric's cast.

| Found | In 3.0.1 | Mended |
|---|---|---|
| A flayer's Control Body turned Mislead's double: "Mindflayer gives Controlled to Ashara's double". From then on it could be hurt and killed, and it outlived its caster | no, Mislead is new | the double takes no effect. In play: Control Body, its save failed (d20 8, needs 10), nothing given, still on the party's side |
| Mislead cast again by the same caster: "Your summoning goes unanswered", and the first double faded as the old spell ended | no | the double stays with the new spell. Seen in play |
| "Cannot Move" under two raised or webbed members beside each other ran together | yes, with webs | "Stuck", Shattered Lands' word |
| USE showed no SPELLS LEFT for a plain thief past 20th | yes | shown (WIZ 1/1) |
| The Heal a druid casts at a rest was "from Cure Light Wounds" in the combat log | yes, by its code | named Heal |
| "Blew Con roll, permanantly dead" | yes, the game's own | "permanently" |

As designed: a second caster's Mislead while a double is out turns that caster invisible and brings no second double ("Your summoning goes unanswered"),
and a double keeps out other wizards' summons. The party can't aim a spell at the double ("NO TARGET").

**Not reached**: F5 and F9 with a double up on Recompiled (played in DOSBox, [Mislead](2026-12-28-mislead.md)); the rest's line on the rebuilt program (a
test covers it).
