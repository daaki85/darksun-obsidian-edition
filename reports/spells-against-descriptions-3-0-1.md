# Spells against their descriptions · 3.0.1

**Check Wake’s Control Undead first.** The Loader says undead are immune to it. Return to the Earth may also be out of reach everywhere. Neither is a proved dead spell. The clearest discrepancies in both games are Hold Undead’s two aims and Mirror Image’s extra images.

I compared **188** entries in Shattered Lands and **284** in Wake of the Ravager on `claude/second-patch` at `931c2ab3a5905e6f3a6e5e3e6f859919615a47f6`. This is a reading of the default Loader copies, the rules and existing tests and play logs. I did not run a new fight. Confidence below concerns what a player will see. The suggested plays distinguish plausible readings of the data.

SL means Shattered Lands. A pair of numbers gives SL first, Wake second. Numbers are spell IDs, one below the description number. **Magic** is [MAGIC.md](../obsidian-edition/MAGIC.md), **Rules** is [HOW-THE-GAME-WORKS.md](../obsidian-edition/HOW-THE-GAME-WORKS.md) and **Guide** is [PLAYER-GUIDE.md](../obsidian-edition/PLAYER-GUIDE.md). Where Magic only lists a spell, its general rules are all it offers. The comparison uses printed pages from AD&D 2nd Edition, **PH** for the revised *Player’s Handbook* (Premium Edition) and **CP** for *The Complete Psionics Handbook* (PHBR5). The books help decide which side to change. A tabletop difference alone is not a finding.

## Findings in order of likely harm

### 1. Wake · Control Undead (82) · high in the Loader model, unverified in combat

**USE** offers several undead for a short time. **Magic** lists wizard 7 and says undead ignore charms. **Data** gives one aim (04h), one creature (kind 5), no area, a spell save and Controlled (20), the same effect as Charm Monster. The unit is −9999, until removed, despite the 3d4 and level fields. No dedicated case in the main switch. The immunity conflict is reproducible. I used the target stub in [test_immunity.py](../obsidian-edition/tests/test_immunity.py) with the actual patched records, their levels and Wake’s rules. On an unbuffed undead with scores of 12, [immunity.reason](../obsidian-edition/dsloader/immunity.py) returned `is undead: immune to CONTROL UNDEAD`. Hold Undead and Return to the Earth passed the same check. Control Undead has flags 4204h at +11h, including the mind flag 04h, where Hold Undead has 4200h. This is the dice log’s model of the game’s immunity check at 8451Ah. An engine exception could still change the result.

**PH p. 232** gives 1d6 undead for 3d4 rounds plus one per level. **Play required.** Put two low-level undead together, check for a second aim, distinguish immunity from a successful save and watch a controlled target beyond the rolled time. Fix the spell if it cannot control undead. If it reliably controls one for the fight, describe that limit.

### 2. Wake · Return to the Earth (186) · low confidence, possible wasted cast

**USE** promises destruction of undead in three rounds, with some stronger undead allowed a save. **Magic** lists a fourth-level earth spell. The earlier manual comparison marked it a match.

**Data.** A creature must be selected (kind 4, no area). Both the signed range at +1 and its level increment at +3 are zero. Compare Hold Undead’s 60 and the touch sentinel −2. The 120 per level is at +0B, in the other set of fields. The record offers a spell save and applies Returning to the Earth for one round per level. There is no case for 186 in the main spell switch. A separate effect routine could count the three rounds. Zero range alone cannot establish failure, particularly for a close target.

**Book and decision.** *Earth, Air, Fire and Water*, p. 86, has range zero **with a growing radius**, destruction over three rounds and a save for inhabited bodies such as liches. **Play required.** Aim at adjacent and distant skeletons, then a stronger undead. Check acceptance, save and survival through round four. If none can be aimed at, fix the spell’s reach. If the effect works but the limits differ, correct the description.

### 3. Wake · Death Fog (70) · medium

**USE** caps acid damage at 8 per round. **Magic** lists wizard 6 and caps damage scaling at caster level 10. **Data** has acid, no save and damage bytes `20 11 02`. The common formula gives two base d2 plus one d2 per level, **12d2 at level 10**, minimum 12. No special case in the main switch. Ground hazards can use their own damage logic.

**PH p. 222** gives 1, 2, 4, then 8 per round of exposure. **Play required.** Leave an unprotected creature inside for four rounds and record each roll. If the common roll is used, fix the spell’s damage progression. A single roll over eight settles the contradiction.

### 4. Both · Hold Undead (31) · high

**USE** promises up to three undead. **Magic** gives the Hit Dice limit. **Data** starts with 08h in each game, two shots after shifting right two bits. Hold Person starts with 10h for four and Magical Stone with 0Ch for three. See `spellbook.casts_text` and the multi-shot spend patches in `gamepatch.py` and `ravager.py`. The [SL](../playtest/logs/2026-11-08-hd-spells.md) and [Wake](../playtest/logs/2026-11-21-ravager-hold-undead.md) checks tested eligibility, not three successful selections.

**PH p. 193** rolls 1d3 undead with a combined Hit Dice budget. Prefer a description of two aims under the game’s existing rule. Verify by attempting a third eligible target before spending another slot.

### 5. Both · Ego Whip (163 / 260) · high on effect, medium on wording

**USE** calls the victim stunned for 1d4 rounds. **Rules**, under psionics, says it cannot attack or cast harmful spells. **Data** gives Can’t Attack (33) or No Attacks (65) for 1d4 rounds. Compare Id Insinuation immediately after it, which applies paralysis. See also `game.py` effect rules 33 and 34. A player relying on a skipped turn risks leaving an opponent free to act.

**CP p. 83** penalizes rolls and restricts higher spells for 1d4 rounds. Change the description to name the actual restrictions. Check movement and a friendly cure in play before promising either.

### 6. Both · Invisibility to Undead (74 / 120) · high

**USE** specifies six rounds. **Rules** says attacking or casting at an enemy ends it. **Data** gives one charge (`11 00 00 FF FF` at +4), effects 24 / 54. See `game.spell_charges`, effect rule 24 and Wake’s mapping in `ravlog.py`. There is no six-round timer here.

**PH p. 255** specifies six rounds. Change the description to explain the charge. Verify by waiting seven rounds without attacking and then attacking once.

### 7. Both · Mirror Image (19) · high

**USE** gives 1–4 images. **Rules** adds one per three caster levels. **Data** has 1d4, one per step, unit −1 and divisor 3 at +1D. At ninth level that is **4–7 images**. See `game._spell_amount` and `spell_charges`. Reflected Image’s one image is a separate record. The prior reports cover how images intercept hits and expire.

**PH p. 186** gives the level bonus with an eight-image ceiling. Change the description to include the bonus. No play needed for that correction. Check a high-level Wake caster before claiming a ceiling.

### 8. Both · Gaze Reflection (6) and Wake · Sanctuary (125) · medium

**USE** places the mirror around the caster and says opponents ignore the priest respectively. **Magic** lists wizard 1 and, in Wake, priest 1. **Data** has the friendly touch pattern for both (range −2, target 3, like Armor). Compare Shield’s caster-only −1 and kind 7. See `areacasts.py` and `ravhigh.py`. Neither has an entry in Wake’s main switch.

**PH pp. 174 and 257** put the reflection on the wizard and Sanctuary on a touched creature. **Play required.** Cast each on a companion, check whose effect appears and direct a gaze or attack at that companion. If it works, change each description to identify the recipient.

### 9. Both · Intellect Fortress (165 / 262) · high

**USE** covers all minds in the area. **Guide** limits the loan to party members a square away. **Implementation** uses the best affordable defence, paid by the owner. See both helpers’ `PSI_DEFEND`, `test_psionic_defence.py` and the [one- and two-square trials](../playtest/logs/2026-12-04-psionic-defence-modes.md). The empty effect field is expected. The rule change is already recorded, but the box still implies protection for bystanders.

**CP p. 86** covers every mind within three yards. Change the description to give the party limit and distance. Existing play covers the distance. Test a nearby summon separately if it is to be mentioned.

### 10. Both · Invisibility (17) · high

**USE** credits the recipient’s THAC0 with a four-point improvement to make it harder to hit. **Rules** and the earlier SL report describe the attacker’s penalty. **Data** gives Invisible (23 / 53). The armour calculation in `game.py` subtracts four from the defender’s AC against an attacker without detection. Wake maps the corresponding effects in `ravlog.py`. This concerns who gets the modifier, separate from the known ending condition.

**PH pp. 120 and 184** put the penalty on attacks against an invisible defender. Change the description. No new play needed.

### 11. Both · Magic Missile (8) · high on arithmetic, ambiguous shorthand

**USE** says one missile per two levels. Read literally that misses the first missile and each odd-level increase. **Magic** gives the damage cap. **Data** has `21 02 14` at +1C. The signed level adjustment is +1 before division by two. `game.SpellDamage.steps` gives one at levels 1–2, two at 3–4 and five from 9 onward. `test_spellbook.py` covers the common formula with a sample record.

**PH p. 176** begins at one and adds one every two further levels up to five. Clarify the description. No play needed.

## Two more timing checks, lower confidence

- **Both · Summon Shadow (66 / 65).** USE says the shadow fights until killed or dispelled. Magic lists wizard 5 and gives the general duration rule. Both records have one fixed round plus a round per level. **PH p. 218** gives that time limit as well as early dismissal. Summons have separate creation and removal code. Keep a shadow alive beyond that limit in a long fight. If it expires, add the limit to the description.
- **Wake · Delayed Blast Fireball (83).** USE says two to five rounds. Magic lists wizard 7 without a fuse time. The record’s ordinary timer is 1d3 plus twice the caster level in rounds, far longer. Area 49 may own the fuse independently. **PH p. 233** allows an immediate blast through five rounds of delay. Time several casts at two levels. If the long timer really governs the blast, change the spell. Otherwise leave it alone.

## What the records cannot prove

**Restore is the control, excluded from the findings.** [The December 22 audit](audit-2026-12-22.md) already identifies the suspected poison cure. USE calls Wake 224 Restoration and promises reversal of level drain. Magic lists Restore at priest 7. **PH p. 298** restores one lost level. The default copy still has B9h at +19h, signed −71 (remove Poisoned), exactly like Neutralize Poison 178. Life Drained is 59, as on 104 and 225. Contrary to the grouping in the [older Wake report](ravager-spells-against-the-manual.md), 224 is absent from the 81 spell numbers at file offset 66BA1h in DSUNLOG2.EXE. The adjacent 225 does have a case. This strengthens the suspicion without ruling out another path. Cast on a drained-only and a poisoned-only companion, then one with both. Compare effect IDs, remaining drain charges and saves before and after, with 178 as a control. If confirmed, fix the spell.

**No other complete failure established.** An empty record field can be misleading. Wake’s Death Spell spends Hit Dice separately ([November 28 play](../playtest/logs/2026-11-28-multishot-spend.md)). Disruption’s save bit is overridden by side in `dsclog2.asm` at `.disrupt`. Stone to Flesh’s zero-time Petrified refresh is intentional (`ravlog.py`). Restore Youth uses a Loader event. I could not determine every special handler, area pulse, summon lifetime or valid free-map target from the data. A description that omits a save is weaker evidence than one that promises no save. For example, Wake’s wizard and psionic Disintegrate both mention resistance, while the records offer different saves (spell and death respectively). **PH p. 223** allows a negating save and **CP p. 40** uses death magic. Their generic text alone does not establish a wrong save.

## Coverage and checks

| Game | Wizard | Priest | Psionic | Total |
|---|---:|---:|---:|---:|
| Shattered Lands | 75 | 79 | 34 | 188 |
| Wake of the Ravager | 129 | 121 | 34 | 284 |

One count per castable record per game, including defence modes, different books’ versions of one spell and the default additions. A spell available to several classes or spheres counts once. No monster-only powers, item-only actions or Rift (Wake 113 and 234). No change to who learns what is proposed.

| Game and book | Record IDs inclusive | Counts by level, starting at first |
|---|---|---|
| SL wizard | 0–68, 196–201 | 17, 14, 15, 16, 13 |
| SL priest | 69–137, 202–211 | 11, 10, 17, 16, 15, 10 |
| SL powers | 138–171 | 34 powers |
| Wake wizard | 0–112, 114, 320–325, 328–336 | 17, 14, 14, 17, 12, 13, 11, 16, 12, 3 |
| Wake priest | 115–233, 326–327 | 12, 16, 22, 24, 19, 10, 15, 1, 1, 1 |
| Wake powers | 235–268 | 34 powers |

1. I screened [CHANGELOG](../CHANGELOG.md), [GAME-BUGS](../obsidian-edition/GAME-BUGS.md), Magic and prior reports, including [SL against its manual](spells-against-the-manual.md), [Wake against its manual](ravager-spells-against-the-manual.md) and [the all-level review](spells-all-levels-review.md). A previous “match” to a manual does not check the current USE text. I excluded recorded differences and repairs, including Produce Fire’s d6, the known defence and damage exceptions, and old placeholder descriptions.
2. I built temporary copies with `launch.prepare_patched_game` and `ravager.prepare` at default settings. Both returned no problem. I read SPIN N+1 in RESOURCE.GFF and RESOURC2.GFF against SL’s 32-byte record at 41F70h + 20h × N or Wake’s DATA N (73 bytes). For SL 196–211 the executable alone is insufficient. I used the templates, patches and special handling in [DSCLOG](../obsidian-edition/dos/dsclog.asm) (`NS_SETUP_FAR`, `ns_templates`, `ns_patches`). For Wake I checked the patched records, [ravager.py](../obsidian-edition/dsloader/ravager.py), `ravspells.py`, `ravhigh.py` and [DSCLOG2](../obsidian-edition/dos/dsclog2.asm).
3. I compared targeting, reach, area, effect, duration or charges, damage and saves using [game.py](../obsidian-edition/dsloader/game.py), [spellbook.py](../obsidian-edition/dsloader/spellbook.py) and [ravlog.py](../obsidian-edition/dsloader/ravlog.py). I checked the book and level boundaries against SL’s seven-byte rows, Wake’s starts at 4D656h, its sphere masks and the additions’ level tables. No new class discrepancy established. Many entries in Magic give only class and level. The Rules tables and Guide supply additional details, especially for priests and powers.
4. Selected repository tests via unittest with both game folders supplied: `test_spell*.py`, `test_ravspells.py`, `test_manual_spells.py`, `test_psionic_defence.py`, `test_ravtexts.py`, `test_ravager.py` and `test_immunity.py`. **168 passed, 15 skipped**, including emulator-dependent tests. These check record construction, descriptions, rules and the Loader’s interpretation. They do not exercise every cast.
