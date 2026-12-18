# Round 7 creature record survey

Stock RDFF records only. SL has 291 creatures and 290 attached sheets. Wake has 352 of each. Ranges are observed **unsigned byte** minima and maxima, including padding. Offsets are hexadecimal from the start of each payload. A dash means absent. Unknown bytes are preserved.

## Creature

| Field | SL | Range | Wake | Range |
|---|---|---|---|---|
| HP byte 1 | 00 | 0–150 | 00 | 0–175 |
| HP byte 2 | 01 | 0–0 | 01 | 0–1 |
| PSP byte 1 | 02 | 0–220 | 02 | 0–200 |
| PSP byte 2 | 03 | 0–1 | 03 | 0–1 |
| Sheet index byte 1 | 04 | 0–119 | 04 | 0–105 |
| Sheet index byte 2 | 05 | 0–39 | 05 | 0–0 |
| Object byte 1 | 06 | 0–255 | 06 | 0–255 |
| Object byte 2 | 07 | 130–255 | 07 | 130–255 |
| List 1 byte 1 | 08 | 0–0 | 08 | 15–15 |
| List 1 byte 2 | 09 | 0–0 | 09 | 39–39 |
| List 2 byte 1 | 0A | 0–0 | 0A | 15–15 |
| List 2 byte 2 | 0B | 0–0 | 0B | 39–39 |
| Pack byte 1 | 0C | 0–0 | 0C | 15–15 |
| Pack byte 2 | 0D | 0–0 | 0D | 39–39 |
| Unknown | 0E | 0–0 | – | – |
| Unknown | 0F | 0–0 | – | – |
| Unknown | 10 | 0–0 | – | – |
| Unknown | 11 | 0–0 | – | – |
| Unknown | 12 | 0–0 | – | – |
| Unknown | 13 | 0–0 | – | – |
| Unknown | 14 | 0–0 | – | – |
| Unknown | 15 | 0–0 | – | – |
| Monster kind | 16 | 0–129 | 0E | 0–20 |
| Kind high byte (SL) / resistance class (Wake) | 17 | 0–0 | 0F | 0–16 |
| Figure index | 18 | 0–13 | 10 | 0–13 |
| Figure index high byte | 19 | 0–0 | 11 | 0–0 |
| AC | 1A | 0–254 | 12 | 0–254 |
| Move | 1B | 0–48 | 13 | 0–36 |
| Status | 1C | 0–1 | 14 | 0–1 |
| Side | 1D | 1–4 | 15 | 0–7 |
| Unknown | 1E | 0–10 | – | – |
| THAC0 | 1F | 0–20 | 16 | 0–251 |
| Unknown | 20 | 5–7 | 17 | 0–7 |
| Unknown | 21 | 0–32 | 18 | 0–32 |
| STR | 22 | 0–24 | 19 | 0–24 |
| DEX | 23 | 0–21 | 1A | 0–21 |
| CON | 24 | 0–22 | 1B | 0–25 |
| INT | 25 | 0–18 | 1C | 0–23 |
| WIS | 26 | 0–25 | 1D | 0–25 |
| CHA | 27 | 0–19 | 1E | 0–20 |
| Name byte 1 | 28 | 0–90 | 21 | 0–90 |
| Name byte 2 | 29 | 0–122 | 22 | 0–121 |
| Name byte 3 | 2A | 0–122 | 23 | 0–121 |
| Name byte 4 | 2B | 0–122 | 24 | 0–122 |
| Name byte 5 | 2C | 0–121 | 25 | 0–122 |
| Name byte 6 | 2D | 0–122 | 26 | 0–121 |
| Name byte 7 | 2E | 0–118 | 27 | 0–122 |
| Name byte 8 | 2F | 0–122 | 28 | 0–121 |
| Name byte 9 | 30 | 0–121 | 29 | 0–121 |
| Name byte 10 | 31 | 0–121 | 2A | 0–120 |
| Name byte 11 | 32 | 0–121 | 2B | 0–121 |
| Name byte 12 | 33 | 0–116 | 2C | 0–119 |
| Name byte 13 | 34 | 0–119 | 2D | 0–117 |
| Name byte 14 | 35 | 0–117 | 2E | 0–117 |
| Name byte 15 | 36 | 0–116 | 2F | 0–116 |
| Name byte 16 | 37 | 0–114 | 30 | 0–0 |
| Unknown | 38 | 0–4 | – | – |
| Unknown | 39 | 0–0 | – | – |
| Unknown | – | – | 1F | 0–10 |
| Unknown | – | – | 20 | 0–84 |

## Character sheet

| Field | SL | Range | Wake | Range |
|---|---|---|---|---|
| XP byte 1 | 00 | 0–244 | 00 | 0–248 |
| XP byte 2 | 01 | 0–125 | 01 | 0–250 |
| XP byte 3 | 02 | 0–0 | 02 | 0–1 |
| XP byte 4 | 03 | 0–0 | 03 | 0–0 |
| XP award byte 1 | 04 | 0–232 | 04 | 0–248 |
| XP award byte 2 | 05 | 0–166 | 05 | 0–234 |
| XP award byte 3 | 06 | 0–0 | 06 | 0–1 |
| XP award byte 4 | 07 | 0–0 | 07 | 0–0 |
| Max HP byte 1 | 08 | 4–150 | 08 | 0–175 |
| Max HP byte 2 | 09 | 0–0 | 09 | 0–1 |
| Rolled HP byte 1 | 0A | 4–150 | 0A | 0–175 |
| Rolled HP byte 2 | 0B | 0–0 | 0B | 0–1 |
| Max PSP byte 1 | 0C | 0–220 | 0C | 0–200 |
| Max PSP byte 2 | 0D | 0–1 | 0D | 0–1 |
| Unknown | 0E | 0–232 | – | – |
| Unknown | 0F | 0–31 | – | – |
| Object link byte 1 | 10 | 0–255 | 0E | 55–167 |
| Object link byte 2 | 11 | 0–255 | 0F | 228–228 |
| Class flags byte 1 | 12 | 0–201 | 10 | 0–128 |
| Class flags byte 2 | 13 | 0–16 | 11 | 0–24 |
| Unknown | 14 | 0–150 | – | – |
| Unknown | 15 | 0–0 | – | – |
| Unknown | 16 | 0–0 | – | – |
| Unknown | 17 | 0–0 | – | – |
| Race | 18 | 0–14 | 12 | 0–16 |
| Sex | 19 | 0–2 | 13 | 0–4 |
| Alignment | 1A | 0–9 | 14 | 0–9 |
| STR | 1B | 12–24 | 15 | 0–24 |
| DEX | 1C | 12–22 | 16 | 0–21 |
| CON | 1D | 12–22 | 17 | 0–25 |
| INT | 1E | 12–18 | 18 | 0–23 |
| WIS | 1F | 12–25 | 19 | 0–25 |
| CHA | 20 | 12–19 | 1A | 0–20 |
| Class 1 | 21 | 0–19 | 1B | 0–64 |
| Class 2 | 22 | 0–12 | 1C | 0–18 |
| Class 3 | 23 | 0–17 | 1D | 0–17 |
| Level 1 | 24 | 0–20 | 1E | 0–70 |
| Level 2 | 25 | 0–9 | 1F | 0–18 |
| Level 3 | 26 | 0–3 | 20 | 0–7 |
| Base AC | 27 | 0–254 | 21 | 0–254 |
| Base move | 28 | 0–48 | 22 | 0–36 |
| Magic resistance | 29 | 0–70 | 23 | 0–90 |
| Half attacks | 2A | 0–5 | 24 | 0–16 |
| Half attacks 1 | 2B | 0–8 | 25 | 0–16 |
| Half attacks 2 | 2C | 0–4 | 26 | 0–8 |
| Half attacks 3 | 2D | 0–2 | 27 | 0–2 |
| Dice 1 | 2E | 0–5 | 28 | 0–6 |
| Dice 2 | 2F | 0–6 | 29 | 0–2 |
| Dice 3 | 30 | 0–1 | 2A | 0–5 |
| Sides 1 | 31 | 0–12 | 2B | 0–12 |
| Sides 2 | 32 | 0–8 | 2C | 0–12 |
| Sides 3 | 33 | 0–6 | 2D | 0–12 |
| Bonus 1 | 34 | 0–8 | 2E | 0–14 |
| Bonus 2 | 35 | 0–7 | 2F | 0–14 |
| Bonus 3 | 36 | 0–7 | 30 | 0–1 |
| paralysis/poison/death | 37 | 4–15 | 31 | 0–15 |
| rod/staff/wand | 38 | 6–16 | 32 | 0–16 |
| petrification/polymorph | 39 | 5–18 | 33 | 0–15 |
| breath weapon | 3A | 4–17 | 34 | 0–17 |
| spell | 3B | 7–20 | 35 | 0–17 |
| Unknown | 3C | 0–19 | – | – |
| Footprint | 3D | 0–17 | 37 | 0–20 |
| Spell set | 3E | 0–9 | 38 | 0–11 |
| Prior level 1 | 3F | 0–20 | 39 | 0–70 |
| Prior level 2 | 40 | 0–9 | 3A | 0–18 |
| Prior level 3 | 41 | 0–3 | 3B | 0–7 |
| Unknown | 42 | 0–130 | 3C | 0–199 |
| Kit | 43 | 0–0 | 3D | 0–0 |
| Unknown | 44 | 0–126 | 3E | 0–231 |
| Unknown | 45 | 0–0 | 3F | 0–4 |
| Psionic set | 46 | 0–9 | 40 | 0–8 |
| Unknown | – | – | 36 | 0–7 |
| Unknown | – | – | 41 | 0–0 |


## Where the other fields live

The root creature links to the character sheet and item lists. A survey
of every child after the sheet found only items and their type/name
attributes in SL, and only items in Wake. There were no separate spell or
psionic list records in these NPC prototypes. The tables of spells known
and memorised on party members cannot simply be appended to one.

The [AI table offsets](../obsidian-edition/DEVELOPMENT-AREAS.md#npc-spell-selection)
explain the two selectors. The creature carries current PSP. Its sheet
carries maximum PSP and the percent magic resistance.

### Special properties

* SL +16h selects a shared property word pair and damage rules. The
  mapped bits in `dsloader/monsters.py` are 0 and 1 (ignore ground
  spells), 5 (charm and hold immunity), 9 (ignore entangling terrain and
  walls), 21 (Wall of Fog immunity) and 31 (fire breath). Hits can add
  cold (2), paralysis (3), acid (4), poison (13, 14, 15), armour damage
  with acid (16), corrosion (24) or disease (25). Check the Loader's
  special cases for shadow drains, tari bites and djinn turns before
  changing kind. Race 9 invokes undead rules.
* Wake +0Eh selects kind. +0Fh independently selects one of 18 damage
  classes. Routine 85052h reads immunity and required weapon enchantment
  at DS:2588h (mask B000h) and half damage at DS:25ACh for classes 0–6.
  For example a Giant Skeleton has class 2. The largest observed byte
  was 16. The reader accepts class 17 too.
* The editor exposes the selectors, race and resistance. No individually
  writable copies of the shared bits were identified in the templates.
  Timed protections belong to live game state. The kit byte holds a
  choice within a class. A kit catalogue ID would write a different bit
  pattern.

The remaining unidentified template bytes are SL creature 0E–15, 1E,
20–21, 38–39 and sheet 0E–0F, 14–17, 3C, 42, 44–45. In Wake they are
creature 17–18, 1F–20 and sheet 36, 3C, 3E–3F, 41. Preserve them when
editing a sheet. The ranges above include constant padding too.

The games use one STR byte. STR 18 gives +4 damage in the melee table,
with no exceptional percentage (game.STR_DAMAGE). The editor exposes
SL kinds 0 through 41, the entries of the shared table. Leave special
stock values 128 and 129 untouched. Class flags include 0040h for a
gladiator and 0200h for a ranger.
