"""The ready-made party, the one START GAME plays when no party has been made: made ready for
the rule changes, once, while the game is new (tools.new_game: its first hour, in the arena).

They are the game's objects (32000 to 32003, and 300, 307, 308 and 313 for their figures), a
creature record and a sheet each, already Okay, so the Loader's way with a new character
(weaponchoice.finish_new) passes them by; the game gives them their gear and spells as it
starts. Each is known by name, race and classes together.

- With weapon specialization: their weapon kinds, matching what they carry. Gerakis (a
  half-giant gladiator) the long sword and the double spear (the gythka up to 3.0.8; Daaki's ask,
  2027-01-01), with the half-giants' rule his club a double spear, in the same hand: a two-handed
  weapon beside a one-handed one (the long sword weighs 20, the double spear 60: one heavy weapon,
  as the game allows); then the double spear goes to the right hand, the weapon hand, and the long
  sword to the left (the user's ask, 2026-11-29: the game starts him with the sword in the right,
  the club in the left). K'ratchek (a fighter,
  druid and psionicist) the chatkcha, the one weapon she has. Cermak (a gladiator who became a
  preserver) the long sword and the axe, which count once his gladiator levels do again.
- With kits: Cermak an Arcanist (his preserver class's kit; none for his gladiator class), with
  no change to his gear (an Arcanist has none of its own) or to the hit points the game gave him
  (the Arcanist's d3 counts from his next level). The other three get features of their own, which
  no character made on the creation screen can have (kits.own_race: the kit byte's OWN_BIT):
  Gerakis Wild Fighting, K'ratchek a Wasteland Seer's casting and PSP and a chatkcha that comes back as if
  she had several, Cilla the Elven Shadow-walker's hiding, never halved in daylight.
- With class restrictions: Cilla (a preserver, druid and thief) can't wear armour (the druid's
  rule), so her leather armour is taken away and she knows Armor, the first wizard spell (0),
  the one Old One-Eye's scroll in the fields teaches.
- With fuller starting gear: what a new character would be given (startgear.fill_member), after
  the rest.

Cilla is an elf, but the game gives her the half-elf woman's figure (7, object 307: the human
woman's pictures in the game, the half-elf woman's in the Loader's copy, figures.py). She has
the elf woman's (5) instead: in her record and her object's picture in the Loader's copy of
SEGOBJEX (figure_chunks, for a new game), and in the running game's creature table (elf_figure, for a game begun without
it: the map shows her new figure from the next area or load on).
"""

import struct
from typing import Dict, List, NamedTuple, Optional, Set, Tuple

from . import game, kitpages, restrict, ring, specialize, weaponchoice
from .game import GameData

CILLA_OBJECT = 32003  # (her record in SEGOBJEX: the party's objects are 32000 to 32003)
RDFF_FIGURE = 0x22  # (the record's figure word: the creature's +18h)
CREATURE_FIGURE = 0x18  # (the creature record's figure: sprites.CREATURE_FIGURE)
ELF_WOMAN, HALF_ELF_WOMAN = 5, 7  # (figures: object 300 + the figure)
OBJECT_FIRST, OJFF_PICTURE = 300, 0x0C  # (an object's picture: sprites.OJFF_PICTURE)
KNOWN_SPELLS_PTR = 0x132A  # DS: far pointer to the party's known spells, a byte for each (0 to 137)
KNOWN_STRIDE = game.SPELL_COUNT + 1
ARMOR = 0  # the spell
CLUB_TYPE = 18
KIND = {k: specialize.KINDS.index(k) for k in specialize.KINDS}


class Member(NamedTuple):
    race: int
    classes: Tuple[int, int, int]
    kinds: Tuple[str, ...]


PARTY: Dict[str, Member] = {
    "Gerakis": Member(5, (10, 0, 0), ("long sword", "double spear")),  # half-giant gladiator
    "K'ratchek": Member(8, (9, 7, 12), ("chatkcha",)),  # thri-kreen fighter, druid (fire), psionicist
    "Cermak": Member(1, (11, 10, 0), ("long sword", "axe")),  # human preserver, once a gladiator
    "Cilla": Member(3, (11, 6, 17), ()),  # elf preserver, druid (earth), thief
}


def who(gd: GameData, member: int) -> str:
    """The default party's name for party member MEMBER, or "" if it isn't one of them."""
    name = gd.creature_name(member)
    want = PARTY.get(name)
    sheet = gd.sheet(member)
    if want is None or len(sheet) < game.SHEET_SIZE:
        return ""
    if sheet[game.SHEET_RACE] != want.race or tuple(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]) != want.classes:
        return ""
    return name


def figure_chunks(chunks, current=None) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of SEGOBJEX (the game's CHUNKS, and the copy's chunks so far,
    CURRENT): Cilla's record with the elf woman's figure, and her object with the elf woman's
    picture (the game's), if they are the game's, with the half-elf woman's."""
    current = chunks if current is None else current
    rec = current.get(("RDFF", CILLA_OBJECT))
    obj = current.get(("OJFF", CILLA_OBJECT))
    elf = chunks.get(("OJFF", OBJECT_FIRST + ELF_WOMAN))
    if rec is None or len(rec) < RDFF_FIGURE + 2 or b"Cilla\0" not in rec \
            or struct.unpack_from("<H", rec, RDFF_FIGURE)[0] != HALF_ELF_WOMAN:
        return {}
    out = bytearray(rec)
    struct.pack_into("<H", out, RDFF_FIGURE, ELF_WOMAN)
    fixed = {("RDFF", CILLA_OBJECT): bytes(out)}
    if obj is not None and elf is not None and len(obj) >= OJFF_PICTURE + 2:
        picture = bytearray(obj)
        picture[OJFF_PICTURE:OJFF_PICTURE + 2] = elf[OJFF_PICTURE:OJFF_PICTURE + 2]
        fixed[("OJFF", CILLA_OBJECT)] = bytes(picture)
    return fixed


def elf_figure(gd: GameData) -> List[str]:
    """Cilla (the game's own, an elf) given the elf woman's figure in a running game, if she has
    the half-elf woman's; a line for the log."""
    for member in range(game.PARTY_SIZE):
        if who(gd, member) != "Cilla":
            continue
        rec = gd.creature(member)
        if struct.unpack_from("<H", rec, CREATURE_FIGURE)[0] != HALF_ELF_WOMAN:
            continue
        creatures = game.far_pointer(gd.guest, gd.ds, game.CREATURES_PTR)
        gd.guest.write(creatures + member * game.CREATURE_SIZE + CREATURE_FIGURE, struct.pack("<H", ELF_WOMAN))
        return ["Cilla, an elf, has the elf woman's figure (from the next area on)."]
    return []


def kinds_bytes(member: Member) -> bytes:
    """The sheet's kinds (each one past the kind's number, 0 none) for MEMBER."""
    out = bytes(KIND[k] + 1 for k in member.kinds)
    return out + bytes(game.SPEC_COUNT - len(out))


def _type_record(gd: GameData, type_: int) -> bytes:
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    return gd.guest.read(types + type_ * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)


def set_kinds(gd: GameData, member: int, name: str) -> List[str]:
    sheet = gd.sheet(member)
    want = kinds_bytes(PARTY[name])
    if not PARTY[name].kinds or any(game.spec_kinds(sheet)):
        return []
    index = struct.unpack_from("<H", gd.creature(member), game.CREATURE_SHEET_INDEX)[0]
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    gd.guest.write(sheets + index * game.SHEET_SIZE + game.SPEC_SLOTS, game.respecced(sheet, want))
    kinds = " and the ".join(PARTY[name].kinds)
    return [f"{name} specializes in the {kinds}."]


def club_to_spear(gd: GameData, member: int, name: str) -> List[str]:
    """Gerakis's club, in his hand, made a plain double spear, if he has its weapon spec (a game begun
    with an older version has the gythka's)."""
    if KIND["double spear"] + 1 not in game.spec_kinds(gd.sheet(member)):
        return []
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    for index, item, _ in gd._worn(member):
        if struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == CLUB_TYPE and item[game.ITEM_PLUS] == 0 \
                and item[game.ITEM_SLOT] in game.WEAPON_HANDS:
            new, _ = weaponchoice.plain_weapon(item, KIND["double spear"])
            gd.guest.write(items + index * game.ITEM_SIZE, new)
            return [f"{name} carries a double spear in place of the club."]
    return []


def spear_hand(gd: GameData, member: int, name: str) -> List[str]:
    """Gerakis's double spear (the club made one, club_to_spear) in the right hand, the weapon hand
    (the one the attacks a round are counted for), and the long sword the game starts him with
    there in the left: the user's ask, 2026-11-29. Nothing if the double spear isn't in the left hand;
    ItemsBusy if the game's lists can't take the move (tried again next pass, as it was)."""
    from . import itemgate, pickpocket, ring, startgear
    owned = list(gd._worn(member))
    at = lambda slot: next(((i, item) for i, item, _ in owned if item[game.ITEM_SLOT] == slot), None)
    right, left = at(startgear.RIGHT), at(startgear.LEFT)
    spear = lambda found: found is not None and struct.unpack_from("<H", found[1], game.ITEM_TYPE)[0] == game.DOUBLE_SPEAR_TYPE
    if not spear(left) or spear(right):
        return []
    if right is None:
        if not pickpocket.place(gd, member, left[0], startgear.RIGHT):
            raise itemgate.ItemsBusy(f"{name}'s double spear: the game's item lists moved")
        return [f"{name}'s double spear goes to the right hand, the weapon hand."]
    cell = pickpocket.free_cell(gd, ring.Items(gd), member)
    if cell is None:
        return []
    if not pickpocket.place(gd, member, right[0], cell):
        raise itemgate.ItemsBusy(f"{name}'s weapons: the game's item lists moved")
    if not pickpocket.place(gd, member, left[0], startgear.RIGHT):
        pickpocket.place(gd, member, right[0], startgear.RIGHT)  # (as it was)
        raise itemgate.ItemsBusy(f"{name}'s weapons: the game's item lists moved")
    if not pickpocket.place(gd, member, right[0], startgear.LEFT):
        pickpocket.place(gd, member, left[0], startgear.LEFT)  # (as it was)
        pickpocket.place(gd, member, right[0], startgear.RIGHT)
        raise itemgate.ItemsBusy(f"{name}'s weapons: the game's item lists moved")
    other = gd.item_name(struct.unpack_from("<H", right[1], game.ITEM_NAME)[0])
    return [f"{name}'s double spear goes to the right hand, the weapon hand, and the {other} to the left."]


def take_armour(gd: GameData, member: int, name: str) -> List[str]:
    """Plain armour (not a shield) taken from MEMBER, as many pieces as there are. ItemsBusy if
    the game's lists moved under a piece (the step tried again, for what is left, next pass)."""
    from . import itemgate
    it = ring.Items(gd)
    taken = missed = 0
    for index, item, _ in list(gd._worn(member)):
        type_ = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
        if item[game.ITEM_PLUS] == 0 and restrict.is_armour(_type_record(gd, type_)):
            if ring.unlink(gd, it, index, f"{name}'s armour, taken away", empty=True):
                taken += 1
            else:
                missed += 1
    if missed:
        raise itemgate.ItemsBusy(f"{name}'s armour: the game's item lists moved")
    return [f"{name} has no armour: a druid wears none."] if taken else []


def set_kit(gd: GameData, member: int, name: str) -> List[str]:
    """Cermak an Arcanist: the kit of his preserver class (the one he has now, place 0), if he
    has none yet."""
    from . import kitpages
    sheet = gd.sheet(member)
    if sheet[kitpages.KIT_BYTE] not in (0, 0xFF) or kitpages.kit_place(sheet) is None:
        return []
    kit = kitpages.KITS[5].index("Arcanist") + 1
    index = struct.unpack_from("<H", gd.creature(member), game.CREATURE_SHEET_INDEX)[0]
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    before = _most_slots(gd, member)
    gd.guest.write(sheets + index * game.SHEET_SIZE + kitpages.KIT_BYTE, bytes([kitpages.kit_byte(sheet, 0, kit)]))
    _add_slots(gd, member, before)
    return [f"{name} is an Arcanist."]


def _most_slots(gd: GameData, member: int) -> Dict[str, List[int]]:
    """MEMBER's most spell slots of each kind, by spell level (1 to 9)."""
    return {kind: [gd.max_spell_slots(member, bit, level) for level in range(1, game.SPELL_LEVELS + 1)]
            for kind, bit in game.MAGIC_KINDS}


def _add_slots(gd: GameData, member: int, before: Dict[str, List[int]]) -> None:
    """The slots a kit just given adds, put in what MEMBER has left: the game filled them as the
    game began, before the kit was there (Cermak's WIZ 1/2 until his first rest)."""
    after = _most_slots(gd, member)
    for kind, _bit in game.MAGIC_KINDS:
        at = gd.ds * 16 + game.SLOTS_LEFT[kind] + member * game.SLOTS_STRIDE + 1
        left = gd.guest.read(at, game.SPELL_LEVELS)
        new = bytes(max(0, min(255, n + a - b)) for n, a, b in zip(left, after[kind], before[kind]))
        if new != left:
            gd.guest.write(at, new)


OWN_LINES = {"Gerakis": "Gerakis uses Wild Fighting when a fight starts.",
             "K'ratchek": "K'ratchek's spells and powers work like a Wasteland Seer's.",
             "Cilla": "Cilla is an Elven Shadow-walker: her hiding is never halved in daylight."}


def set_own(gd: GameData, member: int, name: str) -> List[str]:
    """Gerakis, K'ratchek and Cilla given their features of their own (kits.own_race): the kit
    byte's OWN_BIT, which no character made on the creation screen has."""
    from . import kits, kitpages
    sheet = gd.sheet(member)
    byte = sheet[kitpages.KIT_BYTE]
    if byte != kits.KIT_OPEN and byte & kits.OWN_BIT:
        return []
    byte = (0 if byte == kits.KIT_OPEN else byte) | kits.OWN_BIT
    index = struct.unpack_from("<H", gd.creature(member), game.CREATURE_SHEET_INDEX)[0]
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    gd.guest.write(sheets + index * game.SHEET_SIZE + kitpages.KIT_BYTE, bytes([byte]))
    return [OWN_LINES[name]]


def learn(gd: GameData, member: int, name: str, spell: int = ARMOR) -> List[str]:
    known = game.table_pointer(gd.guest, gd.ds, KNOWN_SPELLS_PTR) + member * KNOWN_STRIDE + spell
    if gd.guest.read(known, 1) == b"\x01":
        return []
    gd.guest.write(known, b"\x01")
    return [f"{name} knows {gd.spell_name(spell)}."]


def gear(gd: GameData, member: int, name: str) -> List[str]:
    """MEMBER's starting gear filled out, as a new character's (startgear.py)."""
    from . import startgear
    return startgear.fill_member(gd, member)


def ready(gd: GameData, rules: int, done: Set[Tuple[str, str]], starting_gear: bool = False) -> List[str]:
    """The default party's changes, each once (DONE: what has been done, in this session), while
    the game is new; with STARTING_GEAR, their starting gear filled out too (after the others);
    lines for the log."""
    from . import tools
    if not tools.new_game(gd):
        return []
    out: List[str] = []
    for member in range(game.PARTY_SIZE):
        name = who(gd, member)
        if not name:
            continue
        steps = []
        steps.append(("kinds", set_kinds))
        if name == "Gerakis" and rules & game.RULE_HALF_GIANT:
            steps += [("spear", club_to_spear), ("spear hand", spear_hand)]
        if name == "Cermak" and rules & game.RULE_KITS:
            steps.append(("kit", set_kit))
        if name in OWN_LINES and rules & game.RULE_KITS:
            steps.append(("own", set_own))
        if name == "Cilla":
            steps += [("armour", take_armour), ("armor spell", learn)]
        if starting_gear:
            steps.append(("gear", gear))
        for key, step in steps:
            if (name, key) in done:
                continue
            out += step(gd, member, name)
            done.add((name, key))  # (after: a step the game's busy lists put off is tried again)
    return out


# Wake of the Ravager's own party (the owner's choices, 2026-11-26), made ready once the Loader finds them
# with no weapon specs and no kit (RavDiceLog's _party_pass; a saved game begun before, too): each weapon
# spec its weapons' (the level up's weapon window would ask otherwise; Gerakis's double spear as in Shattered
# Lands, Daaki's choice, 2027-01-01: he carries two long swords), Terrannus a Crusader, and each a
# feature of its own (kits.own_features): Gerakis Wild Fighting, as in Shattered Lands; Thy'rokh a Grove
# Warden's AC by his druid level; Terrannus none (a Crusader at the kit's full cost, one fewer priest slot at
# each spell level, DSCLOG2's ADND_SLOTS); Ar'Anda the Elven Shadow-walker's hiding and casting in light armour.
RAV_PARTY: Dict[str, Member] = {
    "Gerakis": Member(5, (10, 0, 0), ("long sword", "double spear", "trikal")),  # half-giant gladiator (the gythka up to 3.0.8)
    "Thy'rokh": Member(8, (9, 7, 0), ("gythka",)),  # thri-kreen fighter, druid (fire)
    "Terrannus": Member(1, (2, 0, 0), ("long sword",)),  # human cleric (earth): his Crusader's weapon spec
    "Ar'Anda": Member(3, (11, 12, 17), ()),  # elf preserver, psionicist, thief
}
RAV_LINES = {"Gerakis": "Gerakis uses Wild Fighting when a fight starts.",
             "Thy'rokh": "Thy'rokh has a Grove Warden's AC: 1 better for every 3 druid levels.",
             "Terrannus": "Terrannus is a Crusader.",
             "Ar'Anda": "Ar'Anda is an Elven Shadow-walker who casts in light armour."}


def rav_who(gd: GameData, member: int) -> str:
    """The sequel's own party's name for party member MEMBER (by name, race and classes), or ""."""
    name = gd.creature_name(member)
    want = next((m for n, m in RAV_PARTY.items() if n.lower() == name.lower()), None)
    sheet = gd.sheet(member)
    if want is None or len(sheet) <= kitpages.KIT_BYTE:
        return ""
    if sheet[game.SHEET_RACE] != want.race or tuple(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]) != want.classes:
        return ""
    return next(n for n in RAV_PARTY if n.lower() == name.lower())


def rav_sheet_at(gd: GameData, member: int) -> int:
    """The address of party member MEMBER's sheet."""
    index = struct.unpack_from("<H", gd.creature(member), game.CREATURE_SHEET_INDEX)[0]
    return game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR) + index * game.SHEET_SIZE


def rav_ready(gd: GameData, rules: int) -> List[str]:
    """The sequel's own party made ready: for each member found (rav_who) with no weapon spec, its
    kinds (with weapon specialization); with no kit or feature, Terrannus's Crusader and each one's
    OWN_BIT (with kits). A member made ready so in a game just begun (rav_new_game) starts with every
    spell slot (rav_fill_slots), as Shattered Lands' party does: the sequel's opening data has some spent
    (Thy'rokh's PRI 1/2 at the 4th level, Ar'Anda's WIZ 3/4: the user's report, 2026-11-29). In a saved
    game further on (the rules switched on since) the slots stay as they are, as SL's party's do
    (defaultparty.ready works only while the game is new): no rest for nothing. Lines for the log."""
    from . import kits
    out: List[str] = []
    new_game = rav_new_game(gd)
    for member in range(game.PARTY_SIZE):
        name = rav_who(gd, member)
        if not name:
            continue
        want, at, sheet = RAV_PARTY[name], rav_sheet_at(gd, member), gd.sheet(member)
        fresh = False
        if want.kinds and rules & game.RULE_SPECIALIZE and not any(game.spec_kinds(sheet)):
            new = game.respecced(sheet, [KIND[k] + 1 for k in want.kinds])
            gd.guest.write(at + game.SPEC_SLOTS, new[:3])
            has = "has weapon expertise with" if name == "Terrannus" else "specializes in"  # (his Crusader's)
            out.append(f"{name} {has} the {' and the '.join(want.kinds)}.")
            fresh = True
        byte = sheet[kitpages.KIT_BYTE]
        if rules & game.RULE_KITS and (byte == 0 or game.kit_open(sheet)):
            byte = 0
            if name == "Terrannus":
                byte = kitpages.kit_byte(sheet, 0, kitpages.KITS[1].index("Crusader") + 1)
            gd.guest.write(at + kitpages.KIT_BYTE, bytes([byte | kits.OWN_BIT]))
            out.append(RAV_LINES[name])
            fresh = True
        if fresh and new_game:
            rav_fill_slots(gd, member)
    return out


RAV_START_REGION = 0x32  # Tyr: where the sequel's new game begins (its clock 48 s at the opening talk)


def rav_new_game(gd: GameData) -> bool:
    """The sequel's game just begun: in Tyr, its clock under tools.NEW_GAME (SL's tools.new_game, the arena)."""
    from . import tools
    now = gd.game_time()
    return gd.region() == RAV_START_REGION and now is not None and now < tools.NEW_GAME


def rav_fill_slots(gd: GameData, member: int) -> None:
    """MEMBER's spell slots left made the most it has (_most_slots: its kit's and the rules' counted), as a
    rest leaves them."""
    most = _most_slots(gd, member)
    for kind, _bit in game.MAGIC_KINDS:
        at = gd.ds * 16 + game.SLOTS_LEFT[kind] + member * game.SLOTS_STRIDE + 1
        full = bytes(min(255, n) for n in most[kind])
        if gd.guest.read(at, game.SPELL_LEVELS) != full:
            gd.guest.write(at, full)


def rav_hands_due(gd: GameData) -> List[int]:
    """The sequel's own party's members (rav_who) whose shield is in the weapon hand: the game starts Terrannus
    with his Shield +1 in the right hand, his Longsword +1 in the left, one swing a round (2026-11-28). Looked at
    once each time a game is loaded or begun (RavDiceLog's _party_pass), so a game saved before is mended too.
    Shattered Lands' own party starts with the weapons in the right hand already."""
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    right = game.WEAPON_HANDS[0]
    out = []
    for member in range(game.PARTY_SIZE):
        if not rav_who(gd, member):
            continue
        for _, item, _ in gd._worn(member):
            kind = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
            if item[game.ITEM_SLOT] == right and kind < game.NO_ITEM \
                    and gd.guest.read(types + kind * game.ITEM_TYPE_SIZE, 1)[0] & restrict.SHIELD:
                out.append(member)
    return out


def rav_hands(gd: GameData, members: List[int]) -> List[str]:
    """MEMBERS' (rav_hands_due's) weapons put in the weapon hand, their shields in the other
    (startgear.weapon_hand). Lines for the log."""
    from . import startgear
    out: List[str] = []
    for member in members:
        out += startgear.weapon_hand(gd, member)
    return out


# Ar'Anda (a preserver, psionicist and thief) starts the sequel with a Longsword +1 (object 633) in hand, which her
# psionicist class may not use (restrict.allowed: no long sword is a psionicist's), so once she put it down she
# could never take it up again. The user's choice (2026-12-04): she has Shattered Lands' Shadowseeker instead, a
# short sword +1 of Detect Invisibility (ravgear.SHADOWSEEKER, with the mod's new items: its picture is theirs).
# RAV_BLADE's record is ravgear.item_record's (test_ravgear checks it against the player's files).
# The game puts a readied item's power on its wielder as it is readied (an effect record, 10 bytes: the owner, the
# caster, the spell, the effect at +6, the handle +7 0, +8 9999's low byte, 15) and takes it off as it is put away;
# a load doesn't put it on (2026-12-04: seen in the sequel, Ar'Anda's Detect Invisible, effect 25, only once she
# took Shadowseeker up and put it back). So the swap writes the record the game writes then: RAV_BLADE_EFFECT.
RAV_LONGSWORD = 633  # (the sequel's Longsword +1: OBJEX.GFF's object, its item records' picture word negated)
RAV_BLADE = bytes.fromhex("50a80e000f27f0550f276600000000000e0004ff050101")  # (Shadowseeker, 22448)
RAV_BLADE_SPELL, RAV_BLADE_EFFECT, RAV_POWER_CHARGES = 13, 25, 15  # (Detect Invisible; the sequel's effect)
EFFECT_SIZE = 10


def rav_blades_due(gd: GameData) -> List[Tuple[int, int, bytes]]:
    """(member, item index, item) for each of the sequel's own party (rav_who) holding in a hand the Longsword
    +1 (RAV_LONGSWORD) that its classes may not use (restrict.usable): Ar'Anda's, the game's start. Looked at
    once each time a game is loaded or begun (RavDiceLog's _party_pass), so a game saved before is mended too."""
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    out = []
    for member in range(game.PARTY_SIZE):
        if not rav_who(gd, member):
            continue
        sheet = gd.sheet(member)
        for index, item, _ in gd._worn(member):
            if item[game.ITEM_SLOT] not in game.WEAPON_HANDS or struct.unpack_from("<h", item, 0)[0] != -RAV_LONGSWORD:
                continue
            kind = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
            if not restrict.usable(sheet, kind, gd.guest.read(types + kind * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)):
                out.append((member, index, item))
    return out


def rav_blades(gd: GameData, due: List[Tuple[int, int, bytes]]) -> List[str]:
    """DUE's (rav_blades_due's) Longswords made Shadowseeker (RAV_BLADE), in the same hand, each with its power
    (rav_blade_power); one whose power has no room is left for the next load. Lines for the log."""
    from . import ravfirstweapon
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    out = []
    for member, index, item in due:
        if rav_blade_power(gd, member) is None:  # (the sword kept until its power fits: the next load tries again)
            out.append(f"{gd.creature_name(member)} keeps the Longsword +1 for now: no room for Shadowseeker's "
                       "Detect Invisible among the game's effects")
            continue
        blade = ravfirstweapon.Weapon(struct.unpack_from("<H", RAV_BLADE, game.ITEM_TYPE)[0], RAV_BLADE)
        gd.guest.write(items + index * game.ITEM_SIZE, ravfirstweapon.made_over(item, blade))
        out.append(f"{gd.creature_name(member)} has Shadowseeker in place of the Longsword +1: "
                   "a psionicist may not use a long sword")
    return out


def rav_effects_at(gd: GameData) -> Tuple[int, int]:
    """The address of the game's effect records and of their count (a DS word)."""
    return (gd.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF, gd.ds * 16 + game.EFFECT_COUNT


def rav_blade_ranges(gd: GameData) -> List[Tuple[int, int]]:
    """The bytes rav_blade_power writes: the effects' count and the record after the last (none when the table
    is full: game.EFFECTS_MAX)."""
    table, count_at = rav_effects_at(gd)
    count = struct.unpack("<h", gd.guest.read(count_at, 2))[0]
    if not 0 <= count < game.EFFECTS_MAX:
        return []
    return [(count_at, 2), (table + count * EFFECT_SIZE, EFFECT_SIZE)]


def rav_blade_power(gd: GameData, member: int) -> Optional[bool]:
    """Shadowseeker's Detect Invisible put on MEMBER as the game puts it on as it is readied (RAV_BLADE_EFFECT's
    record after the last), unless the member has it from the sword already. True if it was put on, False if
    the member had it, None if it can't be: the count is out of the game's range or the table is full (the game
    adds an effect only below game.EFFECTS_MAX; past the table is other data: issue #577)."""
    table, count_at = rav_effects_at(gd)
    count = struct.unpack("<h", gd.guest.read(count_at, 2))[0]
    if not 0 <= count <= game.EFFECTS_MAX:
        return None
    data = gd.guest.read(table, count * EFFECT_SIZE)
    for i in range(count):
        owner, _, spell = struct.unpack_from("<hhh", data, i * EFFECT_SIZE)
        if owner == member and spell == RAV_BLADE_SPELL and data[i * EFFECT_SIZE + 6] == RAV_BLADE_EFFECT:
            return False
    if count == game.EFFECTS_MAX:
        return None
    gd.guest.write(table + count * EFFECT_SIZE, struct.pack("<hhhBBBB", member, member, RAV_BLADE_SPELL,
                                                            RAV_BLADE_EFFECT, 0, RAV_POWER_CHARGES, 0))
    gd.guest.write(count_at, struct.pack("<h", count + 1))
    return True


def rav_ranges(gd: GameData) -> List[Tuple[int, int]]:
    """The bytes rav_ready writes: each party member's sheet's packed specs and kit byte, and its spell
    slots left (rav_fill_slots)."""
    out = []
    for member in range(game.PARTY_SIZE):
        if rav_who(gd, member):
            at = rav_sheet_at(gd, member)
            out += [(at + game.SPEC_SLOTS, 3), (at + kitpages.KIT_BYTE, 1)]
            out += [(gd.ds * 16 + game.SLOTS_LEFT[kind] + member * game.SLOTS_STRIDE + 1, game.SPELL_LEVELS)
                    for kind, _bit in game.MAGIC_KINDS]
    return out
