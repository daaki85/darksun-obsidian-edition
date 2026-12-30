"""Prismatic Spray in Wake of the Ravager (wizard 7th, spell 90): its seven rays, the Player's Handbook's (Daaki's
choice, 2026-12-23).

The game's own did 1d4 points and gave Petrified for no time: the seven rays are in its Prismatic Wall's routine
(7F409h), which only a lasting area's spells reach. DSCLOG2's PRISMATIC SPRAY gives each creature in the cone a ray,
1d8 (an 8: two of the seven), by putting the ray's row in the spell's record in memory while the game's own
routine does the spell to that creature, so its saves, protections, damage and effects are the game's. RAYS is that
table (the helper's PR_ROWS: tests/test_prismatic.py holds the two together), here for the dice log's lines.

What an effect of the game stands for: stone is Petrified and insanity Confused, each until it is cured or the fight
ends (the game's end of a fight takes both off the party); another plane is Gone, as Disintegrate leaves a creature."""

import re
import struct
from typing import List, NamedTuple, Optional

SPELL = 90
MANUAL_RAY = 19  # (dicelog's KIND_MANUAL: DSCLOG2's MN_RAY)
UNTIL_CURED = -9999  # (a time's unit: the game's "until removed")
BLIND_BELOW = 8  # (hit dice, a character's highest level: PR_BLIND_HD)


class Ray(NamedTuple):
    name: str
    damage: int  # (before the save; GONE's 10000 sends the creature away)
    time: int  # the record's +04h: the time's dice, sides << 4 | count
    unit: int  # its +07h: seconds, or UNTIL_CURED
    saving: int  # its +11h word: 4000h a hostile spell, 8000h a save stops it whole, 2 of the mind
    effect: int  # its +19h
    kinds: int  # its +1Ah word: 1 poison, 200h magic, 800h death on a failed save
    save: int  # its +1Fh byte: the save's kind << 5 | 1 (0: none allowed)
    does: str  # what the dice log says of it


GONE = 10000
RAYS = (
    Ray("red", 20, 0, 0, 0x4000, 0, 0x0200, 0xA1, "20 damage, half on a save"),
    Ray("orange", 40, 0, 0, 0x4000, 0, 0x0200, 0xA1, "40 damage, half on a save"),
    Ray("yellow", 80, 0, 0, 0x4000, 0, 0x0200, 0xA1, "80 damage, half on a save"),
    Ray("green", 40, 0, 0, 0x4000, 0, 0x0A01, 0x21, "poison: death, or 20 damage on a save"),
    Ray("blue", 0, 0x10, UNTIL_CURED, 0x4000, 70, 0x0200, 0x61, "turned to stone, unless it saves"),
    Ray("indigo", 0, 0x10, UNTIL_CURED, 0x4002, 21, 0x0200, 0x41, "insane, unless it saves"),
    Ray("violet", GONE, 0, 0, 0xC000, 0, 0x0200, 0xA1, "sent to another plane, unless it saves"),
    Ray("blind", 0, 0x42, 60, 0x4000, 10, 0x0200, 0xA0, "blinded 2d4 rounds, no save"),
)
COLOURS = 7  # (RAYS' first seven; then the blindness of the weaker)
STRUCK_TWICE = 8  # (the d8's)


def ray(number: Optional[int]) -> Optional[Ray]:
    return RAYS[number] if number is not None and 0 <= number < len(RAYS) else None


def line(name: str, number: Optional[int], which: Optional[int], dice: Optional[int],
         immune: bool = False) -> List[str]:
    """The dice log's line for ray NUMBER at the creature NAME: WHICH 0 its only one, 1 or 2 the first or the
    second of two; DICE its hit dice; IMMUNE: the blindness doesn't take."""
    struck = ray(number)
    if struck is None:
        return []
    if number >= COLOURS and immune:
        return [f"Prismatic Spray can't blind {name}: {dice} hit dice, under {BLIND_BELOW}, but immune to it"]
    if number >= COLOURS:
        return [f"Prismatic Spray blinds {name} too, 2d4 rounds: {dice} hit dice, under {BLIND_BELOW} (no save)"]
    a = f"{'an' if struck.name[0] in 'aeiou' else 'a'} {struck.name} ray: {struck.does}"
    if which == 2:
        return [f"Prismatic Spray strikes {name} again: {a}"]
    return [f"Prismatic Spray strikes {name}: 1d8 = " + (f"{STRUCK_TWICE}, two rays, {a}" if which else f"{number + 1}, {a}")]


# (its lines, for the panel's shorter levels)
STRIKES = re.compile(r"Prismatic Spray strikes (?P<who>.+?)(?: again)?: (?:1d8 = \d, (?:two rays, )?)?(?P<ray>an? \w+ ray): ")
BLINDS = re.compile(r"(?P<head>Prismatic Spray (?:blinds .+?(?= too, 2d4 rounds: )|can't blind .+?(?=: \d+ hit dice)))")


def short(text: str) -> Optional[str]:
    """LINE's line for the panel in short ("A green ray strikes Kaldor"), None for any other line."""
    m = STRIKES.match(text)
    if m:
        return f"{m.group('ray').capitalize()} strikes {m.group('who')}"
    m = BLINDS.match(text)
    return m.group("head") if m else None


def record(spell_record: bytes, number: Optional[int]) -> bytes:
    """SPELL_RECORD, the Spray's, as DSCLOG2's PR_SET makes it while ray NUMBER is at work (None: its own)."""
    struck = ray(number)
    if struck is None or len(spell_record) < 0x20:
        return spell_record
    out = bytearray(spell_record)
    struct.pack_into("<BHh", out, 4, struck.time, 0, struck.unit)
    struct.pack_into("<H", out, 0x11, struck.saving)
    struct.pack_into("<BH", out, 0x19, struck.effect, struck.kinds)
    out[0x1F] = struck.save
    return bytes(out)


def result(number: Optional[int], saved: bool) -> Optional[str]:
    """What a saving throw against ray NUMBER came to, for its line; None for none of the seven."""
    struck = ray(number)
    if struck is None or number >= COLOURS:
        return None
    if struck.name == "green":
        return "saved: 20 damage" if saved else "failed: death"
    if struck.damage and struck.damage != GONE:
        return f"saved: half damage, {struck.damage // 2}" if saved else f"failed: full damage, {struck.damage}"
    if saved:
        return "saved: unharmed"
    return {"blue": "failed: turned to stone", "indigo": "failed: insane"}.get(struck.name, "failed: gone to another plane")
