"""The mod's 9th- and 10th-level priest spells, new to Wake of the Ravager (Daaki's picks, 2026-12-28): the game's own
give those levels to the clerics of the air alone. Their records, icons and descriptions in the Loader's copy of
RESOURCE.GFF (RESOURC2.GFF), with the new spells' switch (ravspells.SKIP), numbered past the wizards' (ravhigh.PRIESTS).
Shattered Lands' priests stop at 6th level, so they are the sequel's alone.

- **Shooting Stars** (fire, 9th; the Tome of Magic p. 119, a quest spell): 6d10 to each creature in the area, a save at
  4 worse for half, then a star, 48 points and no save, on each of up to four foes in it.
- **Storm of Vengeance** (water, 9th; p. 121, a quest spell): a cloud that stays ten rounds, each round's start a stage
  (STAGES): acid rain, lightning, hail, then winds in which no spell is cast and no missile hits.
- **Mountainous Barrier** (earth, 9th; Dragon Kings p. 130): Wall of Stone's wall, whose rock strikes who stands where it
  rises.
- **Elemental Swarm** (every element, 10th; the Tome of Magic p. 113): one elemental of the caster's own element, 20 hit
  dice of at least 5 points each.

A priest knows every spell of its spheres, so none has a known bit: SPHERES and LEVELS are DSCLOG2's NP_TABLE. What a
record can't say is DSCLOG2's THE HIGH PRIEST SPELLS."""

from typing import Dict, List, NamedTuple, Optional, Tuple

from . import art, gff, priestart, ravhigh
from .ravhigh import (AREA, CATEGORY, DAMAGE, EFFECT, KINDS, LANDING, NO_SAVE, PER_LEVEL, SAVE, SAVE_HALVES, SAVE_NEGATES,
                      SAVE_SPELL, TIME_DICE, TIME_UNIT, damage)

STARS, STORM, BARRIER, SWARM = ravhigh.PRIESTS
SPELLS: Dict[int, str] = {STARS: "Shooting Stars", STORM: "Storm of Vengeance", BARRIER: "Mountainous Barrier",
                          SWARM: "Elemental Swarm"}
LEVELS: Dict[int, int] = {STARS: 9, STORM: 9, BARRIER: 9, SWARM: 10}
AIR, EARTH, FIRE, WATER = 1, 2, 4, 8  # (a spell's sphere byte, as the game's table's)
SPHERES: Dict[int, int] = {STARS: FIRE, STORM: WATER, BARRIER: EARTH, SWARM: AIR | EARTH | FIRE | WATER}
SHORT_NAMES: Dict[int, bytes] = {STARS: b"SHOOTSTR", STORM: b"STORMVEN", BARRIER: b"MNTNBARR", SWARM: b"ELEMSWRM"}

FLAME_STRIKE, WALL_OF_STONE, STINKING_CLOUD, GREATER_EARTH = 198, 67, 22, 219
TEMPLATES: Dict[int, int] = {STARS: FLAME_STRIKE, STORM: STINKING_CLOUD, BARRIER: WALL_OF_STONE, SWARM: GREATER_EARTH}
# Their areas: DSCLOG2's HS_AREAS, (the template's area, the place), three more places none of the game's records names
AREAS: Dict[int, Tuple[int, int]] = {STARS: (0x3A, 0x13), STORM: (0x08, 0x3C), BARRIER: (0x1C, 0x54)}
SAVE_PARALYSIS = 0x21
FIRE_KIND, HAIL_KIND, BLOW_KIND, ACID_KIND, SHOCK_KIND, MAGIC_KIND = 0x02, 0x08, 0x10, 0x40, 0x80, 0x200
REACH, SQUARE = 0x09, 16  # (the record's: how far a round area acts from its middle, in map pixels, 16 a square)
ROUND, TURN = 60, 600  # (seconds)
CANT_CAST = 0x44  # (the game's effect, Disruption's and Insect Host's)
STAR_DAMAGE, STARS_MOST, STARS_SAVE = 48, 4, -4
STORM_BOLTS = 6
SWARM_DICE, SWARM_LEAST = 20, 5


def _word(value: int) -> bytes:
    return value.to_bytes(2, "little")


def _lasts(dice: int, unit: int) -> Tuple[Tuple[int, bytes], ...]:
    """DICE (at most 15) times UNIT seconds, whatever the caster's level."""
    return (TIME_DICE, bytes((0x10 | dice,))), (PER_LEVEL, _word(0)), (TIME_UNIT, _word(unit))


PATCHES: Dict[int, Tuple[Tuple[int, bytes], ...]] = {
    STARS: ((KINDS, _word(FIRE_KIND | SHOCK_KIND | MAGIC_KIND)), (DAMAGE, damage(6, 10)), (CATEGORY, _word(SAVE_HALVES)),
            (SAVE, bytes((SAVE_SPELL,))), (REACH, _word(5 * SQUARE))),  # (Flame Strike's own is 1 square)
    # (its damage and effect are its stages', DSCLOG2's; the cloud itself does nothing as it is cast)
    STORM: (*_lasts(10, ROUND), (CATEGORY, _word(SAVE_HALVES)), (EFFECT, b"\0"), (KINDS, _word(MAGIC_KIND)),
            (DAMAGE, damage(0, 0)), (SAVE, bytes((NO_SAVE,))), (REACH, _word(3 * SQUARE))),
    BARRIER: ((CATEGORY, _word(SAVE_NEGATES)), (EFFECT, b"\0"), (KINDS, _word(BLOW_KIND | MAGIC_KIND)),
              (DAMAGE, damage(10, 6)), (SAVE, bytes((SAVE_PARALYSIS,)))),
    SWARM: _lasts(6, TURN),
}
FROM: Dict[int, Tuple[int, int]] = {STARS: (LANDING, ravhigh.FIREBALL), STORM: (LANDING, ravhigh.LIGHTNING_BOLT)}


class Stage(NamedTuple):
    """What the storm does at a round's start: DSCLOG2's ST_ROWS' row, the record's bytes at STAGE_FIELDS."""
    name: str
    dice: bytes  # +1Ch..+1Eh
    kinds: int
    save: int
    effect: int = 0
    rounds: int = 0
    does: str = ""

    def row(self) -> bytes:
        time = bytes((0x10 | self.rounds, 0, 0, ROUND, 0)) if self.rounds else bytes(5)
        return time + _word(SAVE_HALVES) + bytes((self.effect,)) + _word(self.kinds | MAGIC_KIND) + self.dice + bytes((self.save,))


STAGE_FIELDS = (0x04, 0x05, 0x06, 0x07, 0x08, 0x11, 0x12, 0x19, 0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F)
STAGES: Tuple[Stage, ...] = (
    Stage("acid rain", bytes((1, 1 << 3 | 7, 4)), ACID_KIND, NO_SAVE, does="1d4+1 damage, no save"),
    Stage("lightning", damage(8, 8), SHOCK_KIND, SAVE_SPELL, does=f"8d8 damage, half on a save, to up to {STORM_BOLTS} foes"),
    Stage("hail", damage(3, 10), HAIL_KIND, NO_SAVE, does="3d10 damage, no save"),
    # (2 rounds: the game's clock takes one off as soon as the storm's pass at the round's start is done)
    Stage("wind", bytes(3), 0, NO_SAVE, CANT_CAST, 2, "no spells or missiles"),
)

STAR_ROW, STAGE_ROW = 9, 10  # (the numbers DSCLOG2's MN_RAY records them by, past prismatic.RAYS and their blank row)


def staged(spell_record: bytes, stage: Optional[int]) -> bytes:
    """SPELL_RECORD, the storm's, as DSCLOG2's ST_LOAD makes it while stage STAGE of STAGES is at work (None: its own)."""
    if stage is None or len(spell_record) < 0x20:
        return spell_record
    out = bytearray(spell_record)
    for at, value in zip(STAGE_FIELDS, STAGES[stage].row()):
        out[at] = value
    return bytes(out)


# (the USE screen's box holds 7 lines of about 26 letters)
TEXTS: Dict[int, str] = {
    STARS: "SHOOTING STARS:  Stars rain on a wide area for 6 to 60 pts of damage to all. A saving throw halves it. "
           "Up to 4 enemies take 48 pts more.",
    STORM: "STORM OF VENGEANCE:  A storm rages for 10 rounds. Acid falls, then lightning on enemies, then hail. "
           "Last come winds that stop all spells and missiles.",
    BARRIER: "MOUNTAINOUS BARRIER:  A wall of rock bursts from the ground. Anyone there takes 10 to 60 pts of damage, "
             "or none with a saving throw. The wall lasts 1 day.",
    SWARM: "ELEMENTAL SWARM:  Calls a mighty elemental of the caster's element to fight for the party. It has at "
           "least 100 hit points. It leaves when the fight ends.",
}
# Their icons: Codex's drawings in priestart.GRAPHICS, Daaki's picks of three ideas each (2026-12-28)
ICONS: Dict[int, str] = {STARS: "icon-shooting-stars", STORM: "icon-storm-of-vengeance", BARRIER: "icon-mountainous-barrier",
                         SWARM: "icon-elemental-swarm"}


def record(chunks: gff.Chunks, spell: int) -> bytes:
    """Spell SPELL's 73-byte record, from the sequel's own records (CHUNKS, its RESOURCE.GFF's)."""
    out = bytearray(ravhigh.stock_record(chunks, TEMPLATES[spell])[:ravhigh.RECORD])
    if spell in FROM:
        at, other = FROM[spell]
        out[at] = ravhigh.stock_record(chunks, other)[at]
    for at, value in PATCHES[spell]:
        out[at:at + len(value)] = value
    if spell in AREAS:
        out[AREA] = AREAS[spell][1]
    name = SPELLS[spell].upper().encode("ascii")
    return bytes(out) + name.ljust(ravhigh.NAME, b"\0") + SHORT_NAMES[spell].ljust(ravhigh.SHORT, b"\0")


def chunks(resource: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """The chunks the copy gains for them: DATA 338-341, their icons and their descriptions."""
    out: Dict[Tuple[str, int], bytes] = {("DATA", spell): record(resource, spell) for spell in SPELLS}
    out.update({("ICON", ravhigh.ICON_BASE + spell): art.plnr_frames(list(priestart.frames(name))) for spell, name in ICONS.items()})
    out.update({("SPIN", spell + ravhigh.TEXT_BASE): text.encode("ascii") + b"\r\n" for spell, text in TEXTS.items()})
    return out


def table() -> List[Tuple[int, int, int]]:
    """DSCLOG2's NP_TABLE's rows for them: (spell, sphere byte, level)."""
    return [(spell, SPHERES[spell], LEVELS[spell]) for spell in SPELLS]
