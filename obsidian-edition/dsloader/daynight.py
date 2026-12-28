"""The day and the night's rules (Daaki's picks, 2026-12-06), both games, with the Options tab's Day and night.

The helpers (DSCLOG's and DSCLOG2's DAY AND NIGHT) read the high bits of the header's KIT_OUTDOORS byte, which
the Loader writes once a second (dicelog._kit_tick, header_bits), whatever the rules:

- DN_NIGHT: the game's clock is in the night's hours (stealth.night: 18:00 to 06:00, the switch on).
- DN_SUN_MAP: the map is open to the sun though roofed to the kits (stealth.SUN_ONLY: SL's slave pens,
  Gemfields and serfs' field; none in the sequel).
- DN_DARK: night, and the party under the open sky (a member's KIT_OUTDOORS bit, or DN_SUN_MAP's map).
- DN_STARLIGHT: DN_DARK in the dead of night (STARLIGHT_FROM to STARLIGHT_UNTIL, both moons down).

With them, at night undead hit 1 better (NIGHT_HIT) and count 1 hit die more against Turn Undead (NIGHT_HD);
in the dark every attack, melee or shot, by a race without infravision (NO_INFRAVISION: all but dwarves,
elves and half-elves) is worse by Player's Option: Combat & Tactics' Limited Visibility (Daaki's, 2026-12-09:
its to-hit only), MOONLIGHT (1) or with DN_STARLIGHT STARLIGHT (3), unless its target stands in a light (any:
a party member's, the map's, its own; worldlights.lit_things, the top bit of its WORLD_PROFILES byte the
helpers read); and by day a fire priest (Cleric, Druid or Ranger (fire)) under the open sky casts its priest
spells a level higher (FIRE_SUN: the duration and damage). A lit light halving a thief's hiding at night
and the drowsy guards are stealth.py's and pickpocket.py's.
"""

from typing import List, Optional, Tuple

from . import game, stealth

DN_NIGHT, DN_SUN_MAP, DN_DARK, DN_STARLIGHT = 0x10, 0x20, 0x40, 0x80
UNDEAD_HIT = 1  # an undead's to hit at night (NIGHT_HIT)
# The to hit lost in the dark without infravision (NIGHT_HIT), Combat & Tactics' Limited Visibility: moonlight
# (Athas's two moons) most of the night, starlight in its dead hours. The hours are Claude's pick, Daaki's
# approved plan: the moons' cycles are fan-made, so a fixed window.
MOONLIGHT, STARLIGHT = 1, 3
STARLIGHT_FROM, STARLIGHT_UNTIL = 0, 3
# The races without infravision, by the Dark Sun rules' race write-ups (2nd edition): only dwarves, elves and half-elves
# see heat in the dark (60 feet); humans, half-giants, halflings, muls and thri-kreen don't. (The games' own manuals
# give no race infravision.) DSCLOG's and DSCLOG2's NO_INFRAVISION, a bit a race.
NO_INFRAVISION = frozenset((1, 5, 6, 7, 8))
FIRE_PRIESTS = frozenset({3, 7, 15})  # Cleric (fire), Druid (fire), Ranger (fire): the same numbers in both games
NIGHT_HD = 1  # the hit dice an undead counts more against Turn Undead at night


def header_bits(gd, outdoor_bits: int) -> int:
    """The high bits of KIT_OUTDOORS for the hour and the map, OUTDOOR_BITS the party members' under the sky."""
    bits = 0
    sun_map = gd.region() in stealth.SUN_ONLY
    if sun_map:
        bits |= DN_SUN_MAP
    if stealth.night(gd):
        bits |= DN_NIGHT
        if outdoor_bits or sun_map:
            bits |= DN_DARK
            if STARLIGHT_FROM <= stealth.hour(gd) < STARLIGHT_UNTIL:
                bits |= DN_STARLIGHT
    return bits


def fire_bits(gd, bits: int, members: int) -> int:
    """DSCLOG's FIRE_SUNS (Shattered Lands' header +1903): bit N while party member N (of MEMBERS) is a fire
    priest with the sun on it (BITS, header_bits' with the members' open-sky bits: no DN_NIGHT, and its own bit
    or DN_SUN_MAP). DSCLOG2 works the same out itself (FIRE_SUN)."""
    if bits & DN_NIGHT:
        return 0
    return sum(1 << m for m in range(members)
               if (bits & DN_SUN_MAP or bits >> m & 1) and fire_sun(gd.sheet(m), True))


def night_to_hit(sheet: bytes, bits: int, target_lit: bool = False, sees: bool = False) -> Optional[Tuple[str, int]]:
    """What the night adds to an attacker's to hit (its sheet SHEET), BITS header_bits': ("undead at night", 1),
    ("moonlight", -1) or ("starlight", -3) for any attack by a race without infravision at a target not
    standing in a light (TARGET_LIT: worldlights.lit_things, Daaki's 2026-12-08), but by a thief with Night
    Vision (SEES: nightvision.py), else None."""
    if not bits & DN_NIGHT or len(sheet) <= game.SHEET_RACE:
        return None
    race = sheet[game.SHEET_RACE]
    if race == game.UNDEAD:
        return ("undead at night", UNDEAD_HIT)
    if bits & DN_DARK and race in NO_INFRAVISION and not target_lit and not sees:
        return ("starlight", -STARLIGHT) if bits & DN_STARLIGHT else ("moonlight", -MOONLIGHT)
    return None


DARK_BLIND = 4  # (magical darkness, the helpers' DARK_BLIND: Combat & Tactics' total darkness, p. 65)


def dark_to_hit(attacker_dark: bool, target_dark: bool) -> List[Tuple[str, int]]:
    """What a continual darkness lantern's dark adds to an attack's to hit (the user's pick, 2026-12-22): the
    attacker in it 4 less, a target in it 4 easier to hit; both in it cancel. The night's own penalty is not
    added besides (night_to_hit's, not asked then)."""
    return ([("in magical darkness", -DARK_BLIND)] if attacker_dark else []) \
        + ([("target in magical darkness", DARK_BLIND)] if target_dark else [])


def fire_sun(sheet: bytes, sunlit: bool) -> bool:
    """A fire priest (a Cleric, Druid or Ranger (fire) in any of the sheet's three classes) with the sun on it:
    its priest spells a level higher."""
    return sunlit and len(sheet) > game.SHEET_CLASSES + 2 \
        and not FIRE_PRIESTS.isdisjoint(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3])
