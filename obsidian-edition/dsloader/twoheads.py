"""The double spear's twirl and the lotulis' parry, what the helpers need from the Loader for them (dos/shared_routines.inc,
THE DOUBLE SPEAR'S EXTRA ATTACK AND TWIRL), and who is confused now, for the dice log and the chance to hit.

The Complete Gladiator's Handbook pp. 35-36, as Daaki chose it (2027-01-01): a double spear confuses each intelligent foe it
attacks once a fight, 1 worse to hit and to damage in that round and the next; whoever holds a lotulis with a weapon spec in
it has AC 1 better against melee attacks; so has a Swashbuckler who chose the dagger and holds one. The helper does both, for the party and its foes; the Loader keeps its two tables,
a bit for each creature: HD_DULL, those too dull to be confused, and HD_PARRY, those who parry."""

import struct
from typing import Dict, List, Optional, Tuple

from . import fasttalk, game, kits, proficiencies, specialize

MARK = b"HEADS"
MOST = 48  # (HEADS_MOST: creatures)
DULL, PARRY, SEEN = 0, MOST // 8, MOST // 4  # (after the mark: HD_DULL, HD_PARRY, HD_SEEN)
ROUNDS = 2  # (TWIRL_ROUNDS)
LESS = 1  # (to hit and to damage)
TWIRL = "the double spear's twirl"
LOTULIS = specialize.KINDS.index("lotulis")
# ... besides the ones with no wits for talk (fasttalk.NO_TALK): the Grey Isles' (Terrors of the Desert: semi or animal)
DULL_NAMES = fasttalk.NO_TALK | {"white horror", "wall walker"}


def place(guest, tsr_hdr: int) -> Optional[int]:
    """Where the helper's HD_DULL is (after PROF_TABLE's part), None in one without it."""
    at = proficiencies.place(guest, tsr_hdr)
    if at is None:
        return None
    at += proficiencies.WHOLE
    return at + len(MARK) if guest.read(at, len(MARK)) == MARK else None


def dull(gd, creature: int) -> bool:
    """Whether CREATURE is too dull for the twirl to confuse: a beast or something mindless, or INT 3 or less, as for
    fast-talk. A party member never is."""
    if creature < game.PARTY_SIZE:
        return False
    return gd.creature_name(creature).lower() in DULL_NAMES \
        or gd.creature(creature)[game.CREATURE_ABILITIES + fasttalk.INT] <= fasttalk.INTELLIGENCE[0][0]


def parries(gd, creature: int) -> str:
    """What CREATURE parries melee attacks with ("lotulis", "dagger"), as the log names it, or "": the one place that decides
    it. The lotulis: held, with a weapon spec in it (expertise isn't enough). The dagger: held, a Swashbuckler's weapon of
    choice (Daaki's card, 2027-01-01); one in each hand is no better."""
    sheet = gd.sheet(creature)
    if len(sheet) < game.SHEET_SIZE or not game.RULES_IN_FORCE & game.RULE_SPECIALIZE:
        return ""
    if specialize.kind_skill(sheet, LOTULIS) >= specialize.SPECIAL:
        kind = LOTULIS
    elif kits.SWASHBUCKLER in gd.kit_ids(creature) and kits.DAGGER + 1 in game.spec_kinds(sheet):
        kind = kits.DAGGER
    else:
        return ""
    held = any(specialize.kind_of(struct.unpack_from("<H", item, game.ITEM_TYPE)[0]) == kind
               for slot in game.WEAPON_HANDS for item in gd.worn_in(creature, slot))
    return specialize.KINDS[kind] if held else ""


def bits(creatures) -> bytes:
    out = bytearray(MOST // 8)
    for creature in creatures:
        out[creature // 8] |= 1 << creature % 8
    return bytes(out)


class TwoHeads:
    """Keeps the helper's two tables, written only as they change, and who the twirl has confused in this fight."""

    def __init__(self):
        self._tables: Optional[bytes] = None
        self._fights: Optional[int] = None
        self._parry: Dict[int, str] = {}  # creature -> what it parries with
        self.confused_in: Dict[int, int] = {}  # creature -> the round a double spear confused it

    def update(self, gd, tsr_hdr: int, allow=lambda ranges: None) -> None:
        gd.two_heads = self
        at = place(gd.guest, tsr_hdr)
        if at is None:
            self._parry = {}
            return
        creatures = {c for c in gd.combatants().values() if c < MOST}
        self._parry = {c: weapon for c in creatures if (weapon := parries(gd, c))}
        tables = bits(c for c in creatures if dull(gd, c)) + bits(self._parry)
        if tables != self._tables:
            allow([(at, len(tables))])
            gd.guest.write(at, tables)
            if self._tables is None and gd.in_combat():  # (a game attached in a fight: who has seen it already)
                self.confused_in = {c: n for c, n in enumerate(gd.guest.read(at + SEEN, MOST)) if n}
            self._tables = tables

    def fight(self, fights: Optional[int]) -> None:
        """The helper's count of fights begun: another one, and nobody is confused."""
        if self._fights is not None and fights != self._fights:
            self.confused_in.clear()
        self._fights = fights

    def confused(self, creature: Optional[int], number: Optional[int]) -> List[Tuple[str, int]]:
        """What the twirl takes from CREATURE's to hit, and the same from its damage, in round NUMBER."""
        seen = self.confused_in.get(creature)
        return [(TWIRL, -LESS)] if seen and number and 0 <= number - seen < ROUNDS else []

    def parry(self, creature: Optional[int], missile: bool) -> int:
        """How much better CREATURE's AC is against an attack."""
        return int(not missile and creature in self._parry)

    def parry_text(self, creature: Optional[int], name: str, ac: int) -> str:
        """The attack line's words for it: NAME's AC now, the parry in it."""
        return f"AC {ac + 1}, 1 better as {name} parries with the {self._parry[creature]} = {ac}"
