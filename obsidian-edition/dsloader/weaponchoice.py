"""New characters' weapon kinds and starting weapon (weapon specialization).

A new character picks its kinds on the weapon window after the creation screen's DONE (DSCLOG's
CR_WEAPONS; weaponpages.py draws it); once the window is closed, and before it is first played
(its status New), the Loader makes them whole (kinds_for), the picks left unmade given defaults:

- a fighter or ranger has one kind, its kit's weapon, a thri-kreen's chatkcha, else the long
  sword (a Myrmidon, kits.py, the polearm its second; a Battle Mage, kits.py, one of its own); a
  gladiator two, the long sword and the club if none were picked; any other class none;
- the game's starting weapon, the bone long sword in the right hand, becomes a plain weapon of
  the first kind, of bone or obsidian where the game has one, in a material the character can use
  (a fire cleric's long sword obsidian), with its picture and name; the short sword and the axe
  are the Loader's own, of bone (the game has no short sword but Kurzak's, Shadowseeker, and only
  a metal axe). A bow, sling or staff sling goes to the missile slot, and a bow comes with
  arrows; a weapon in both hands sends the starting shield to the backpack;
- a thri-kreen, whom the game gives a chatkcha and nothing else, whatever its class (DSUN 67213h), gets
  the same plain weapon beside it (Daaki's card, 2027-01-02; the sequel's ravfirstweapon.py does so too):
  in the right hand, or in the missile slot with the chatkcha moved to the backpack.

With kits (kit_gear), the game's starting gear fitted to the kit, whatever the weapon rules: a
weapon the kit forbids becomes one it allows (a Shinobi's long sword a short sword, a Brute's a
great axe, a Seeker's of its sphere's material), a shield it forbids is taken away (a Ravager's),
an off-hand or missile weapon it forbids goes to the backpack (a Brute's club, a fire Seeker's
bow), an Arena Champion's off-hand club becomes a
shield, a Battle Mage's quarterstaff its chosen weapon spec's weapon, and a Spellarcher has its
Fine Bow and arrows (spellarrows.starting_gear).
"""

import struct
from typing import List, Optional, Tuple

from . import game, kits, restrict, specialize

FIGHTER, GLADIATOR = 9, 10
RANGERS = range(13, 17)
START_TYPE, START_NAME = 81, 0x1C  # the bone long sword the game starts warriors with
MISSILE_SLOT = game.EQUIP_SLOTS.index("missile")
AMMO_SLOT = game.EQUIP_SLOTS.index("ammo")
LEFT_HAND = game.EQUIP_SLOTS.index("left hand")
RIGHT_HAND = game.EQUIP_SLOTS.index("right hand")
MATERIALS = {0x00: "wooden ", 0x01: "bone ", 0x02: "stone ", 0x03: "obsidian ", 0x04: "metal ", 0x05: "leather "}  # (type +8)
TWO_HANDED = 0x40  # a weapon type's +0Fh: it takes both hands (the inventory screen's test)
ITEM_PICTURE, ITEM_COUNT, ITEM_VALUE = 0x00, 0x02, 0x06
ARROWS = (0xFBD2, 62, 0x36, 1, 20)  # (picture, type, name, price, how many)

# By kind (specialize.KINDS): the plain weapon's type, name entry, picture (an item's +0: the
# object's number negated) and price (itemprices.py has the scale they are on)
PLAIN: Tuple[Tuple[int, int, int, int], ...] = (
    (81, 0x1C, 0xFC0C, 45),    # long sword (bone)
    (18, 0x11, 0xFB5F, 1),     # club
    (17, 0x10, 0xFB60, 10),     # dagger (obsidian)
    (game.BONE_SHORT_SWORD_TYPE, 0x144, 0x10000 - 2419, 30),  # short sword (the Loader's, of bone)
    (20, 0x13, 0xFB5D, 24),     # mace (bone)
    (game.BONE_AXE_TYPE, 0x1A, 0x10000 - 2421, 15),  # axe (the Loader's, of bone: the game's is metal)
    (game.BONE_GREAT_AXE_TYPE, 0x03, 0x10000 - 2574, 30),  # great axe (the Loader's, of bone: the game's only one is +3)
    (112, 0xAD, 0x10000 - 2746, 35),  # pick (stone; icons.STONE_PICK, not the game's own two, which its scripts dig with)
    (3, 0x04, 0xFC05, 1),      # quarterstaff
    (19, 0x12, 0xFB5E, 30),     # polearm (bone)
    (44, 0x3A, 0xFC0D, 6),     # gythka (bone)
    (21, 0x14, 0xFB5C, 12),    # cahulaks (bone; the 1995 boxed set's price, p. 187)
    (48, 0x39, 0xFC0E, 2),     # chatkcha (obsidian)
    (1, 0x02, 0xFC07, 30),     # bow
    (64, 0x00, 0xFC09, 1),     # sling
    (0, 0x01, 0xFC08, 2),      # staff sling
    # Wake of the Ravager's kinds (DSCLOG's types, worldgear.py's names and prices)
    (game.TWOHAND_SWORD_TYPE, 0x174, 0x10000 - 2680, 250),  # two-handed sword (obsidian)
    (game.LOTULIS_TYPE, 0x175, 0x10000 - 2682, 20),  # lotulis (stone)
    (game.DOUBLE_SPEAR_TYPE, 0x176, 0x10000 - 2684, 25),  # double spear (a gladiator's)
    (game.TRIKAL_TYPE, 0x177, 0x10000 - 2686, 24),  # trikal (a gladiator's)
    (game.JAVELIN_TYPE, 0x178, 0x10000 - 2688, 50),  # javelin (obsidian)
    (game.DARTS_TYPE, 0x179, 0x10000 - 2690, 1),  # darts
)
# Other plain weapons of a kind in the game, for a character who can't use PLAIN's (a fire cleric's
# long sword obsidian, an earth cleric's metal or obsidian; SEGOBJEX's templates)
OTHERS = {
    specialize.KINDS.index("long sword"): ((45, 0x1C, 0xFC0B, 75), (63, 0x1C, 0xFC0A, 500)),  # obsidian, metal
    specialize.KINDS.index("dagger"): ((33, 0x10, 0xFB5A, 10), (game.BONE_DAGGER_TYPE, 0x10, 0x10000 - 2578, 6)),  # stone; bone (water)
    specialize.KINDS.index("mace"): ((46, 0x13, 0x10000 - 2486, 40),),  # obsidian (the game's type: Blackmace's)
    specialize.KINDS.index("short sword"): ((game.OBSIDIAN_SHORT_SWORD_TYPE, 0x144, 0x10000 - 2488, 50),),
    specialize.KINDS.index("axe"): ((game.OBSIDIAN_AXE_TYPE, 0x1A, 0x10000 - 2490, 25),
                                    (22, 0x1A, 0xFB61, 100)),  # obsidian (a fire cleric's), metal
    # the Loader's obsidian great axe (a fire or earth cleric's), and its metal ones (worldgear.py)
    specialize.KINDS.index("great axe"): ((game.OBSIDIAN_GREAT_AXE_TYPE, 0x03, 0x10000 - 2576, 50),
                                          (game.METAL_GREAT_AXE_TYPE, 0x03, 0x10000 - 2508, 300)),
    specialize.KINDS.index("polearm"): ((game.METAL_POLEARM_TYPE, 0x12, 0x10000 - 2512, 250),),
    # the Loader's obsidian cahulaks (an earth or fire cleric's start; the game's are bone, water's, and
    # an air cleric, who may use either, starts with them)
    specialize.KINDS.index("cahulaks"): ((game.OBSIDIAN_CAHULAKS_TYPE, 0x14, 0x10000 - 2674, 15),),
    # the Loader's bone two-handed sword (a water cleric's) and obsidian lotulis (a fire cleric's;
    # worldgear.py sells them; the user's, 2026-11-25)
    specialize.KINDS.index("two-handed sword"): ((game.BONE_GREAT_SWORD_TYPE, 0x174, 0x10000 - 2720, 150),),
    specialize.KINDS.index("lotulis"): ((game.OBSIDIAN_LOTULIS_TYPE, 0x175, 0x10000 - 2718, 30),),
}
MISSILE_KINDS = frozenset(specialize.KINDS.index(k) for k in ("bow", "sling", "staff sling", "javelin", "darts"))
BOW = specialize.KINDS.index("bow")


def pick_word(sheet: bytes, kind: int) -> str:
    """The weapon window's first line for a kind pointed at, as DSCLOG's PK_WORD: "EXPERT IN" when
    the character would have expertise with it once picked (into its first empty slot: a ranger,
    a Battle Mage, a fighter's second kind), "WEAPON OF CHOICE" when no skill at all (a
    Swashbuckler's: a warrior's THAC0 alone; the user's, 2026-11-29), else "SPECIALIZE IN"."""
    kinds = list(game.spec_kinds(sheet))
    for i in range(game.SPEC_COUNT):
        if not kinds[i]:
            kinds[i] = kind + 1
            skill = specialize.kind_skill(game.with_specs(sheet, kinds), kind)
            if skill == specialize.EXPERT:
                return "EXPERT IN"
            if skill == specialize.PLAIN:
                return "WEAPON OF CHOICE"
            break
    return "SPECIALIZE IN"


def kinds_for(sheet: bytes, allowed: Optional[List[int]] = None) -> List[int]:
    """The kinds (+1 each, as in the sheet) a new character ends up with: those picked on the
    weapon window after DONE (DSCLOG's CR_WEAPONS), and defaults for the picks it was left with
    unmade. ALLOWED: the kinds its classes let it choose (restrict.allowed_kinds; None: all). The
    default is its kit's weapon (kits.default_kind: a Ghetto Fighter's dagger), a thri-kreen's the
    chatkcha, else the long sword (a gladiator's second the club), else the first allowed."""
    from . import kitpages, kits
    allowed = list(range(len(PLAIN))) if allowed is None else allowed
    ok = [k + 1 for k in allowed]
    classes = set(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3])
    chosen = [k if k in ok else 0 for k in game.spec_kinds(sheet)]
    if not ok:
        return [0, 0, 0, 0]
    own = [kits.default_kind(kid) for kid in kitpages.kit_ids(sheet)] if game.RULES_IN_FORCE & game.RULE_KITS else []
    if sheet[game.SHEET_RACE] == kits.THRI_KREEN:
        own.append(kits.CHATKCHA)
    first = [k + 1 for k in own if k is not None and k + 1 in ok]
    defaults = first + [k for k in (1, 2) if k in ok and k not in first] + [k for k in ok if k not in (1, 2) + tuple(first)]
    if GLADIATOR in classes:
        first = chosen[0] or defaults[0]
        seconds = [k for k in (2, 1) if k in ok] + defaults  # (the club, as the panel puts in)
        second = chosen[1] if chosen[1] and chosen[1] != first else next((k for k in seconds if k != first), 0)
        return [first, second, 0, 0]
    if FIGHTER in classes and specialize.myrmidon(sheet):  # (its second kind the polearm, given)
        from . import kits
        first = next((k for k in chosen if k and k != kits.POLEARM + 1), 0) or defaults[0]
        return [first, kits.POLEARM + 1, 0, 0]
    if FIGHTER in classes or classes & set(RANGERS) or specialize.battle_mage(sheet) \
            or specialize.war_kit(sheet) is not None \
            or specialize.swashbuckler(sheet):
        return [chosen[0] or defaults[0], 0, 0, 0]
    return [0, 0, 0, 0]


def chosen_as(sheet: bytes, kind: int) -> str:
    """The dice log's words for what KIND was chosen as: "the weapon spec chosen", "the weapon expertise
    chosen" or a Swashbuckler's "the weapon of choice" (specialize.term)."""
    word = specialize.term(sheet, kind)
    return f"the {word}" if word == specialize.CHOICE else f"the {word} chosen"


def start_weapon(sheet: bytes, kinds: List[int], type_record) -> Optional[Tuple[int, Tuple[int, int, int, int]]]:
    """(kind, plain weapon) a new character starts with: of its first kind (KINDS as the sheet has
    them), in a material it can use, else of the first of its kinds (then of any kind its classes
    allow) that has one; None for none. TYPE_RECORD(type) gives an item type's record."""
    from . import restrict
    order = [k - 1 for k in kinds if k] + restrict.allowed_kinds(sheet, type_record)
    for kind in order:
        for weapon in restrict.fitting_first(sheet, (PLAIN[kind],) + OTHERS.get(kind, ()), lambda w: w[0], type_record):
            if restrict.usable(sheet, weapon[0], type_record(weapon[0])):
                return kind, weapon
    return None


def plain_weapon(start: bytes, kind: int, weapon: Optional[Tuple[int, int, int, int]] = None) -> Tuple[bytes, Optional[int]]:
    """The starting weapon's record made the kind's plain weapon (WEAPON, else PLAIN's), and the
    slot it goes to (None: where it is)."""
    type_, name, picture, price = weapon or PLAIN[kind]
    rec = bytearray(start)
    struct.pack_into("<H", rec, ITEM_PICTURE, picture)
    struct.pack_into("<H", rec, ITEM_VALUE, price)
    struct.pack_into("<H", rec, game.ITEM_TYPE, type_)
    struct.pack_into("<H", rec, game.ITEM_NAME, name)
    struct.pack_into("<H", rec, 0x0C, 0)  # (the game's cache of the item's icon: loaded anew)
    rec[game.ITEM_PLUS] = 0
    slot = MISSILE_SLOT if kind in MISSILE_KINDS else None
    if slot is not None:
        rec[game.ITEM_SLOT] = slot
    return bytes(rec), slot


def bow_ahead(gd, member: int) -> None:
    """A party member's missile weapon put ahead of its ammunition in its item list, where the
    ammunition came first (given after it: an item is added at the list's head): the game's weapon
    lines (the inventory screen) show the first of the two it meets, so the bow was listed as its
    arrows ("Arrows 1D6") until it was taken off and put on again. The two records' contents are
    swapped, each keeping its place in the list. Only where both are in one list: a party member
    keeps the bow in its held list and the arrows in its worn one (pickpocket.list_for), and a
    swap across the two put the bow where the game doesn't look for a missile weapon (it couldn't
    shoot until the bow was taken off and put on again)."""
    found = _arrows_first(gd, member)
    if found is None:
        return
    (ammo, ammo_rec), (bow, bow_rec) = found
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    link = slice(game.ITEM_NEXT, game.ITEM_NEXT + 2)
    first, second = bytearray(bow_rec), bytearray(ammo_rec)
    first[link], second[link] = ammo_rec[link], bow_rec[link]
    gd.guest.write(items + ammo * game.ITEM_SIZE, bytes(first))
    gd.guest.write(items + bow * game.ITEM_SIZE, bytes(second))


def _arrows_first(gd, member: int):
    """The member's ammunition and missile weapon, (item number, record) each, where one of its item
    lists has the ammunition before the weapon; None where none does."""
    for field in game.CREATURE_ITEM_LISTS:
        worn = [(index, item) for index, item, _ in gd._worn(member, (field,))]
        order = [item[game.ITEM_SLOT] for _, item in worn]
        if AMMO_SLOT in order and MISSILE_SLOT in order and order.index(AMMO_SLOT) < order.index(MISSILE_SLOT):
            return worn[order.index(AMMO_SLOT)], worn[order.index(MISSILE_SLOT)]
    return None


def bows_ahead(gd, screen_up) -> None:
    """bow_ahead for each of the party in play: one made before a new bow went ahead of its arrows, or
    whose arrows were readied after the bow. The game shot such a bow as its arrows (1d6, half as
    often). Out of fights and with no screen up that writes the items back (SCREEN_UP(gd))."""
    if gd.in_combat() or screen_up(gd):
        return
    behind = lambda: [m for m in range(game.PARTY_SIZE) if len(gd.creature(m)) >= game.CREATURE_SIZE and _arrows_first(gd, m)]
    if not behind():  # (looked for without the gate: most passes, none)
        return
    from . import ring
    ring.held(gd)  # (then the gate held, and the lists read again)
    for member in behind():
        bow_ahead(gd, member)


def arrows(template: bytes) -> bytes:
    picture, type_, name, price, count = ARROWS
    rec = bytearray(template)
    struct.pack_into("<HH", rec, ITEM_PICTURE, picture, count)
    struct.pack_into("<H", rec, ITEM_VALUE, price)
    struct.pack_into("<H", rec, game.ITEM_TYPE, type_)
    struct.pack_into("<H", rec, game.ITEM_NAME, name)
    struct.pack_into("<H", rec, 0x0C, 0)
    rec[game.ITEM_PLUS] = 0
    return bytes(rec)


def two_handed(gd, sheet: bytes, type_: int) -> bool:
    """Whether a weapon type takes both hands (its type's +0Fh, 40h), as the game has it, for this
    character: not for a half-giant with RULE_HALF_GIANT."""
    if sheet[game.SHEET_RACE] == game.RACE_HALF_GIANT and gd.rules & game.RULE_HALF_GIANT:
        return False
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    return bool(gd.guest.read(types + type_ * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)[0x0F] & TWO_HANDED)


def _shield_off(gd, member: int, owned, items: int) -> Optional[List[str]]:
    """What the left hand holds (the game's starting shield) into a backpack cell, for a weapon
    in both hands. None if it couldn't be moved (no free cell, or no backpack list to be had past
    the game's reserve): the left hand as it was, for the caller to leave the weapon too (#852)."""
    from . import pickpocket, ring
    for item_index, item, _ in owned:
        if item[game.ITEM_SLOT] == LEFT_HAND:
            cell = pickpocket.free_cell(gd, ring.Items(gd), member)
            if cell is None or not pickpocket.place(gd, member, item_index, cell):
                return None
            name = gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
            return [f"    {gd.creature_name(member)}'s {name} goes into the backpack: "
                    f"the weapon takes both hands"]
    return []


def _packed_start(item: bytes, owned) -> bool:
    """The game's starting long sword in a backpack cell, the right hand empty: the game puts it
    there for a character whose kit forbids it (a Brute's), to be made the weapon it may use."""
    return game.worn_slot_name(item[game.ITEM_SLOT]) is None and item[game.ITEM_PLUS] == 0 \
        and struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == START_TYPE \
        and struct.unpack_from("<H", item, game.ITEM_NAME)[0] == START_NAME \
        and not any(other[game.ITEM_SLOT] == RIGHT_HAND for _, other, _ in owned)


def _beside_chatkcha(gd, member: int, sheet: bytes, kinds: List[int], owned, start, read) -> List[str]:
    """A thri-kreen's plain weapon of its first kind (START, start_weapon's) given beside the game's chatkcha:
    lines for the log. Made once: not while it has one of that type, nor one in that slot."""
    from . import npcitems, pickpocket, ring, startgear
    kind, weapon = start
    type_of = lambda item: struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
    types = [type_of(item) for _, item, _ in owned]
    if PLAIN[kits.CHATKCHA][0] not in types or weapon[0] in types:
        return []
    new, slot = plain_weapon(startgear.WEAPON, kind, weapon)
    slot = RIGHT_HAND if slot is None else slot
    who, out = gd.creature_name(member), []
    there = next(((i, item) for i, item, _ in owned if item[game.ITEM_SLOT] == slot), None)
    if there is not None:
        if type_of(there[1]) != PLAIN[kits.CHATKCHA][0]:
            return []
        cell = pickpocket.free_cell(gd, ring.Items(gd), member)
        if cell is None or not pickpocket.place(gd, member, there[0], cell):
            return []
        out.append(f"    {who}'s {gd.item_name(struct.unpack_from('<H', there[1], game.ITEM_NAME)[0])} goes into the backpack")
    if not npcitems.add_to(gd, member, new, slot):
        if there is not None:  # (as it was)
            pickpocket.place(gd, member, there[0], slot)
        return []
    if kind == BOW:
        npcitems.add_to(gd, member, arrows(new), AMMO_SLOT)
        bow_ahead(gd, member)
    material = MATERIALS.get(read(weapon[0])[8] & 0x4F, "")
    return [f"{who} starts with a plain {material}{specialize.KINDS[kind]} for "
            f"{chosen_as(game.with_specs(sheet, kinds), kinds[0] - 1)}, beside the chatkcha"] + out


def finish_new(gd) -> List[str]:
    """The party's New characters' kinds made whole, and their starting weapons changed (the
    game's long sword in the hand, or in the backpack with the hand empty: then into the hand):
    lines for the log."""
    from . import npcitems, pickpocket
    out: List[str] = []
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or not game.being_new(gd, rec):
            continue
        index = struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0]
        sheet = gd.guest.read(sheets + index * game.SHEET_SIZE, game.SHEET_SIZE)
        if len(sheet) < game.SHEET_SIZE:
            continue
        types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
        kinds = kinds_for(sheet, restrict.allowed_kinds(
            sheet, lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)))
        if bytes(kinds) != game.spec_kinds(sheet):
            gd.guest.write(sheets + index * game.SHEET_SIZE + game.SPEC_SLOTS,
                           game.respecced(sheet, kinds))
        read = lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
        start = start_weapon(sheet, kinds, read) if kinds[0] else None
        if start is None:
            continue
        owned = list(gd._worn(member))
        if sheet[game.SHEET_RACE] == kits.THRI_KREEN:
            out += _beside_chatkcha(gd, member, sheet, kinds, owned, start, read)
            continue
        if start[1][0] == START_TYPE:
            continue  # (the game's bone long sword is the one)
        kind, weapon = start
        if any(struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == weapon[0] for _, item, _ in owned):
            continue  # (made already: a long sword handed over later stays one)
        for item_index, item, _ in owned:
            packed = _packed_start(item, owned)
            if struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == START_TYPE \
                    and struct.unpack_from("<H", item, game.ITEM_NAME)[0] == START_NAME \
                    and (item[game.ITEM_SLOT] in game.WEAPON_HANDS or packed) and item[game.ITEM_PLUS] == 0:
                new, slot = plain_weapon(item, kind, weapon)
                # (a two-handed weapon in a hand needs the other free; the game asks nothing of a
                # bow or a staff sling in the missile slot: the shield stays. The shield moved
                # first: if it can't be, the long sword stays, made in a later pass, #852)
                moved: List[str] = []
                if slot is None and two_handed(gd, sheet, weapon[0]):
                    moved = _shield_off(gd, member, owned, items)
                    if moved is None:
                        break
                    # (the record read again: taking the shield out of the list may have changed its link)
                    new = plain_weapon(gd.guest.read(items + item_index * game.ITEM_SIZE, game.ITEM_SIZE),
                                       kind, weapon)[0]
                gd.guest.write(items + item_index * game.ITEM_SIZE, new)
                if packed:  # (out of the backpack's list too: darts left in it couldn't be thrown, and a turn
                    # the computer played with them never ended)
                    pickpocket.place(gd, member, item_index, RIGHT_HAND if slot is None else slot)
                if kind == BOW:
                    npcitems.add_to(gd, member, arrows(new), AMMO_SLOT)
                    bow_ahead(gd, member)
                out += moved
                material = MATERIALS.get(read(weapon[0])[8] & 0x4F, "")
                why = "" if kind == kinds[0] - 1 else f" (there is no starting {specialize.KINDS[kinds[0] - 1]} they can use)"
                out.append(f"{gd.creature_name(member)} starts with a plain {material}{specialize.KINDS[kind]} "
                           f"for {chosen_as(game.with_specs(sheet, kinds), kinds[0] - 1)}, in place of the bone long sword{why}")
                break
    return out


def archers_due(gd) -> List[Tuple[int, int, bytes]]:
    """The party's Spellarchers with a weapon spec other than the bow: (member, the sheet's address, the
    sheet). None with no spec at all: its weapon window may be up."""
    from . import kitpages, kits
    out = []
    if gd.rules & (game.RULE_KITS | game.RULE_SPECIALIZE) != game.RULE_KITS | game.RULE_SPECIALIZE:
        return out
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME]:
            continue
        at = sheets + struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0] * game.SHEET_SIZE
        sheet = gd.guest.read(at, game.SHEET_SIZE)
        if len(sheet) == game.SHEET_SIZE and kits.SPELLARCHER in kitpages.kit_ids(sheet) \
                and {k for k in game.spec_kinds(sheet) if k} - {BOW + 1}:
            out.append((member, at, sheet))
    return out


def archers_bow(gd) -> List[str]:
    """A Spellarcher's weapon spec made the bow again, its only one, where it has another: Dark Sun
    Recompiled's creation screen offered it every weapon up to 3.0.0 (Daaki, 2026-12-27). Its gear is left
    as it is. Lines for the log."""
    out = []
    for member, at, sheet in archers_due(gd):
        had = [specialize.KINDS[k - 1] for k in game.spec_kinds(sheet) if k and k != BOW + 1]
        gd.guest.write(at + game.SPEC_SLOTS, game.respecced(sheet, [BOW + 1]))
        if game.SPEC_MORE:  # (the sequel's four more)
            gd.guest.write(at + game.SPEC_MORE, bytes(3))
        out.append(f"{gd.creature_name(member)} is a Spellarcher: specialized only in the bow, and no longer in the "
                   f"{' and the '.join(had)}.")
    return out


def class_gear(gd) -> List[str]:
    """The party's New characters' starting weapons, armour and shields that their classes can't
    use (restrict.usable: a druid's leather armour, given for its fighter class) left behind:
    lines for the log; armour its kit forbids too (a Shadowblade's that isn't light). A weapon or
    shield only the kit forbids is kit_gear's, fitted to the kit (a Brute's long sword made a
    two-handed weapon). The game gives a character of several classes the gear of each and puts
    what it may not wear in the backpack, where it would only weigh."""
    from . import kitpages, ring
    out: List[str] = []
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    read = lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or not game.being_new(gd, rec):
            continue
        index = struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0]
        sheet = gd.guest.read(sheets + index * game.SHEET_SIZE, game.SHEET_SIZE)
        if len(sheet) < game.SHEET_SIZE:
            continue
        for item_index, item, _ in list(gd._worn(member)):
            type_ = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
            typ = read(type_)
            if len(typ) < game.ITEM_TYPE_SIZE or not (restrict.is_weapon(typ) or restrict.is_armour(typ)
                                                      or restrict.is_shield(typ)):
                continue
            classes_let = restrict.usable(sheet, type_, typ, kit=False)
            if restrict.usable(sheet, type_, typ) or classes_let and not restrict.is_armour(typ):
                continue  # (a weapon or shield only the kit forbids: kit_gear's)
            if not ring.unlink(gd, ring.Items(gd), item_index, "class gear", empty=True):
                continue
            name = gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
            kid = restrict.forbidding_kit(sheet, type_, typ) if classes_let else None
            why = f"a {kitpages.name_of(kid)} can't wear it" if kid is not None else "their classes can't use it"
            out.append(f"{gd.creature_name(member)}'s {name} is left behind: {why}")
    return out


SHIELD = (4, 0x05, 0xFC04, 10)  # the game's starting (leather) shield: type, name, picture, price
# the kinds a forbidden starting weapon becomes, the nearest to the long sword first (a Shinobi's
# short sword, a Brute's great axe); then any other kind, in KINDS' order
REPLACE_ORDER = tuple(specialize.KINDS.index(k) for k in ("long sword", "short sword", "axe", "mace", "great axe",
                                                          "gythka", "polearm"))


# The kits with a weapon spec of their own whose class starts with another weapon (_spec_in_hand)
SPEC_IN_HAND = frozenset((kits.BATTLE_MAGE, kits.CRUSADER, kits.MIND_WARRIOR))


def _replacement(sheet: bytes, kinds: List[int], read) -> Optional[Tuple[int, Tuple[int, int, int, int]]]:
    """(kind, plain weapon) for a hand's weapon its kit forbids: of the first of KINDS (else any
    kind its classes allow) with a melee weapon, in a material it may use, that the kit allows."""
    allowed = restrict.allowed_kinds(sheet, read)
    order = sorted(allowed, key=lambda k: REPLACE_ORDER.index(k) if k in REPLACE_ORDER else len(REPLACE_ORDER) + k)
    for kind in kinds + order:
        if kind in MISSILE_KINDS:
            continue
        for weapon in (PLAIN[kind],) + OTHERS.get(kind, ()):
            typ = read(weapon[0])
            if typ[0] & 0x01 and restrict.usable(sheet, weapon[0], typ) \
                    and not restrict.kit_forbids(sheet, weapon[0], typ):
                return kind, weapon
    return None


def _spec_in_hand(gd, member: int, sheet: bytes, kit: str, kind: int, read) -> List[str]:
    """The plain weapon of a SPEC_IN_HAND kit's weapon spec (KIND) in the weapon hand, in place of the class's (a
    preserver's or psionicist's quarterstaff or club, a cleric's club): lines for the log. Made once: not while it
    has one of that kind."""
    from . import npcitems
    kind_of = lambda item: specialize.kind_of(struct.unpack_from("<H", item, game.ITEM_TYPE)[0])
    owned = list(gd._worn(member))
    new = start_weapon(sheet, [kind + 1], read)
    if not owned or any(kind_of(item) == kind for _, item, _ in owned) or new is None or new[0] != kind:
        return []
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    held = next(((i, item) for i, item, _ in owned if item[game.ITEM_SLOT] == RIGHT_HAND), None)
    moved: Optional[List[str]] = []
    if two_handed(gd, sheet, new[1][0]):  # (the shield off first: else the weapon left as it is, #852)
        moved = _shield_off(gd, member, owned, items)
        if moved is None:
            return []
    who = f"{gd.creature_name(member)} starts with a plain {MATERIALS.get(read(new[1][0])[8] & 0x4F, '')}" \
          f"{specialize.KINDS[kind]} for the {kit}'s {specialize.term(sheet, kind)}"
    if held is None:  # (its classes left the game's weapon behind)
        return [who] + moved if npcitems.add_to(gd, member, plain_weapon(owned[0][1], *new)[0], RIGHT_HAND) else moved
    at = items + held[0] * game.ITEM_SIZE
    # (the record as it is now: taking the shield out of the list may have changed its link)
    gd.guest.write(at, plain_weapon(gd.guest.read(at, game.ITEM_SIZE), *new)[0])
    was = gd.item_name(struct.unpack_from("<H", held[1], game.ITEM_NAME)[0])
    return [f"{who}, in place of the {was}"] + moved


def pack_reason(sheet: bytes, kit: str, type_: int, typ: bytes) -> str:
    """Both games: a kit can rule out just the off hand."""
    if restrict.usable(sheet, type_, typ):
        return f"a {kit} needs the off hand free of weapons"
    return f"a {kit} can't use it"


def kit_gear(gd) -> List[str]:
    """The party's New characters' starting gear fitted to their kits (the module's notes): lines
    for the log. A change is made where the gear doesn't fit, so made once."""
    from . import kitpages, kits, pickpocket, ring
    out: List[str] = []
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    read = lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
    right, left = game.WEAPON_HANDS
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or not game.being_new(gd, rec):
            continue
        index = struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0]
        sheet = gd.guest.read(sheets + index * game.SHEET_SIZE, game.SHEET_SIZE)
        kid = kitpages.kit_at(sheet, 0) if len(sheet) >= game.SHEET_SIZE else 0  # (a new character's one)
        if not kid:
            continue
        who, kit = gd.creature_name(member), kitpages.name_of(kid)
        chosen = [k - 1 for k in game.spec_kinds(sheet) if k]
        owned = list(gd._worn(member))
        name = lambda item: gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
        for item_index, item, _ in owned:
            slot, type_ = item[game.ITEM_SLOT], struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
            typ = read(type_)
            packed = _packed_start(item, owned)  # (the game's long sword in the backpack: the kit forbids it)
            shield = bool(typ[0] & kits.SHIELD)  # (in a hand or the backpack: left behind if forbidden)
            armour = bool(typ[0x0F] & kits.ARMOUR) and not shield  # (armour or a helm: a Spellarcher wears none)
            if slot not in (right, left, MISSILE_SLOT) and not packed and not shield and not armour \
                    or not restrict.kit_forbids(sheet, type_, typ, off_hand=slot == left):
                continue
            at = items + item_index * game.ITEM_SIZE
            new = _replacement(sheet, chosen, read) if (slot == right or packed) and typ[0] & 0x01 else None
            if new is None and packed:
                continue
            if new is None:
                if shield and ring.unlink(gd, ring.Items(gd), item_index, "kit gear", empty=True):
                    out.append(f"{who}'s {name(item)} is left behind: a {kit} fights without a shield")
                    continue  # (a shield the kit forbids: no use in the backpack)
                if armour and ring.unlink(gd, ring.Items(gd), item_index, "kit gear", empty=True):
                    out.append(f"{who}'s {name(item)} is left behind: a {kit} wears no armour")
                    continue  # (armour the kit forbids: no use in the backpack either)
                cell = pickpocket.free_cell(gd, ring.Items(gd), member)
                if cell is not None and pickpocket.place(gd, member, item_index, cell):
                    out.append(f"{who}'s {name(item)} goes into the backpack: {pack_reason(sheet, kit, type_, typ)}")
                continue
            kind, weapon = new
            moved: List[str] = []
            if two_handed(gd, sheet, weapon[0]):  # (the shield off first: else the weapon left as it is, #852)
                moved = _shield_off(gd, member, list(gd._worn(member)), items)
                if moved is None:
                    continue
            # (the record as it is now: taking the shield out of the list may have changed its link)
            gd.guest.write(at, plain_weapon(gd.guest.read(at, game.ITEM_SIZE), kind, weapon)[0])
            if packed:
                pickpocket.place(gd, member, item_index, right)
            material = MATERIALS.get(read(weapon[0])[8] & 0x4F, "")
            out.append(f"{who} starts with a plain {material}{specialize.KINDS[kind]} in place of the "
                       f"{name(item)}: a {kit} can't use it")
            out += moved
        owned = list(gd._worn(member))
        if kid == kits.CHAMPION and not any(read(struct.unpack_from("<H", i, game.ITEM_TYPE)[0])[0] & kits.SHIELD
                                            for _, i, _ in owned):
            for item_index, item, _ in owned:
                if item[game.ITEM_SLOT] == left:  # (the gladiator's club)
                    rec_ = bytearray(item)
                    type_, name_, picture, price = SHIELD
                    struct.pack_into("<H", rec_, ITEM_PICTURE, picture)
                    struct.pack_into("<H", rec_, ITEM_VALUE, price)
                    struct.pack_into("<H", rec_, game.ITEM_TYPE, type_)
                    struct.pack_into("<H", rec_, game.ITEM_NAME, name_)
                    struct.pack_into("<H", rec_, 0x0C, 0)
                    rec_[game.ITEM_PLUS] = 0
                    gd.guest.write(items + item_index * game.ITEM_SIZE, bytes(rec_))
                    out.append(f"{who} starts with a shield in place of the {name(item)}: an Arena Champion "
                               f"fights with one")
                    break
        if kid == kits.BRUTE:  # (the gladiator's club: no use to it, in the backpack or a hand)
            for item_index, item, _ in list(gd._worn(member)):
                type_ = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
                typ = read(type_)
                if typ[0] & 0x01 and restrict.kit_forbids(sheet, type_, typ) \
                        and ring.unlink(gd, ring.Items(gd), item_index, "kit gear", empty=True):
                    out.append(f"{who}'s {name(item)} is left behind: a Brute fights with two-handed weapons only")
        if kid == kits.SPELLARCHER:  # (its Fine Bow, and arrows by the touch spells it picked)
            from . import spellarrows
            out += spellarrows.starting_gear(gd, member, sheet, read)
        owned = list(gd._worn(member))
        out += _kit_second_weapon(gd, member, sheet, kid, chosen, owned, read)
        if kid == kits.POISONER:
            out += _poisoner_daggers(gd, member, sheet, read, chosen)
        if kid == kits.GHETTO:
            out += _ghetto_dagger(gd, member, sheet, read)
        if kid in SPEC_IN_HAND and chosen:
            out += _spec_in_hand(gd, member, sheet, kit, chosen[0], read)
    return out


def _kit_second_weapon(gd, member: int, sheet: bytes, kid: int, chosen: List[int], owned, read) -> List[str]:
    """A Myrmidon's plain weapon of its second weapon spec (in the left hand in place of the shield,
    for a one-handed melee weapon; else the missile slot, a bow with arrows, or the backpack), and a
    Ravager's or Battle Dancer's second weapon for the left hand (a plain one of its right hand's
    kind, unless that takes both hands; a Battle Dancer's in place of its shield): lines for the
    log. Given once: not while the character has a weapon of that kind (the Myrmidon's), or a
    weapon in the left hand or two of its right hand's kind (the Ravager's and the Battle Dancer's)."""
    from . import kits, npcitems
    right, left = game.WEAPON_HANDS
    kind_of = lambda item: specialize.kind_of(struct.unpack_from("<H", item, game.ITEM_TYPE)[0])
    hand = next((item for _, item, _ in owned if item[game.ITEM_SLOT] == right), None)
    who = gd.creature_name(member)
    if kid == kits.MYRMIDON and len(chosen) > 1 and hand is not None:
        if any(kind_of(item) == chosen[1] for _, item, _ in owned):
            return []
        new = start_weapon(sheet, [chosen[1] + 1], read)
        if new is None or new[0] != chosen[1]:
            return []
        rec, slot = plain_weapon(hand, *new)
        material = MATERIALS.get(read(new[1][0])[8] & 0x4F, "")
        if slot is None and not two_handed(gd, sheet, new[1][0]) and not two_handed(
                gd, sheet, struct.unpack_from("<H", hand, game.ITEM_TYPE)[0]):
            shield = _shield_away(gd, owned)
            if not any(item[game.ITEM_SLOT] == left for _, item, _ in list(gd._worn(member))) \
                    and npcitems.add_to(gd, member, rec, left):
                instead = f", in place of the {shield}" if shield else ""
                return [f"{who} starts with a plain {material}{specialize.KINDS[new[0]]} in the left hand"
                        f"{instead}: a Myrmidon's second weapon spec"]
        if not npcitems.add_to(gd, member, rec, slot):
            return []
        if new[0] == BOW:
            npcitems.add_to(gd, member, arrows(rec), AMMO_SLOT)
            bow_ahead(gd, member)
        where = "" if slot is not None else " in the backpack"
        return [f"{who} starts with a plain {material}{specialize.KINDS[new[0]]}{where} too: a Myrmidon's "
                f"second weapon spec"]
    if kid in (kits.RAVAGER, kits.BATTLE_DANCER) and hand is not None:
        kind, type_ = kind_of(hand), struct.unpack_from("<H", hand, game.ITEM_TYPE)[0]
        if kind is None or kind in MISSILE_KINDS or two_handed(gd, sheet, type_) \
                or any(item[game.ITEM_SLOT] == left and kind_of(item) is not None for _, item, _ in owned) \
                or sum(kind_of(item) == kind for _, item, _ in owned) > 1:
            return []  # (a weapon in the left hand already, or two of the kind anywhere: given, or its own)
        shield = _shield_away(gd, owned) if kid == kits.BATTLE_DANCER else None
        if any(item[game.ITEM_SLOT] == left for _, item, _ in list(gd._worn(member))) \
                or not npcitems.add_to(gd, member, hand, left):
            return []
        name = gd.item_name(struct.unpack_from("<H", hand, game.ITEM_NAME)[0])
        if kid == kits.RAVAGER:
            return [f"{who} starts with a second {name} in the left hand: a Ravager fights without a shield"]
        instead = f", in place of the {shield}" if shield else ""
        return [f"{who} starts with a second {name} in the left hand{instead}: a Battle Dancer fights with two"]
    return []


def _poisoner_daggers(gd, member: int, sheet: bytes, read, chosen: List[int]) -> List[str]:
    """A Poisoner's two blades of its weapon spec (the dagger or the short sword; the dagger if none
    is picked), one in each hand: the right hand's weapon made a plain one (of a material it can
    use), and a second in the left hand, in place of its shield (or of the other blade, given before
    its spec was changed): lines for the log. Made once: not while it holds one of that kind in the
    left hand."""
    from . import kits, npcitems, ring
    right, left = game.WEAPON_HANDS
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    kind_of = lambda item: specialize.kind_of(struct.unpack_from("<H", item, game.ITEM_TYPE)[0])
    name = lambda item: gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
    owned = list(gd._worn(member))
    kind = chosen[0] if chosen and chosen[0] in kits.POISONER_KINDS else kits.DAGGER
    if any(item[game.ITEM_SLOT] == left and kind_of(item) == kind for _, item, _ in owned):
        return []
    new = start_weapon(sheet, [kind + 1], read)
    if new is None or new[0] != kind:
        return []
    who, out, blade = gd.creature_name(member), [], specialize.KINDS[kind]
    material = MATERIALS.get(read(new[1][0])[8] & 0x4F, "")
    hand = next(((i, item) for i, item, _ in owned if item[game.ITEM_SLOT] == right), None)
    if hand is None:
        return []  # (no weapon to make a dagger of: the starting gear's fill gives one)
    if kind_of(hand[1]) != kind:
        gd.guest.write(items + hand[0] * game.ITEM_SIZE, plain_weapon(hand[1], *new)[0])
        out.append(f"{who} starts with a plain {material}{blade} in place of the {name(hand[1])}: a "
                   f"Poisoner fights with two of the weapon it specializes in")
    dagger = next(item for _, item, _ in gd._worn(member) if item[game.ITEM_SLOT] == right)
    for item_index, item, _ in gd._worn(member):  # (the other blade, given before its spec was changed)
        if item[game.ITEM_SLOT] == left and kind_of(item) in kits.POISONER_KINDS:
            gd.guest.write(items + item_index * game.ITEM_SIZE, plain_weapon(item, *new)[0])
            return out + [f"{who} starts with a plain {material}{blade} in the left hand in place of the "
                          f"{name(item)}: a Poisoner fights with two of the weapon it specializes in"]
    shield = None
    for item_index, item, _ in list(gd._worn(member)):  # (its shield left behind)
        if item[game.ITEM_SLOT] == left and read(struct.unpack_from("<H", item, game.ITEM_TYPE)[0])[0] & kits.SHIELD \
                and ring.unlink(gd, ring.Items(gd), item_index, "kit gear", empty=True):
            shield = name(item)
    if any(item[game.ITEM_SLOT] == left for _, item, _ in gd._worn(member)) \
            or not npcitems.add_to(gd, member, dagger, left):
        return out
    instead = f", in place of the {shield}" if shield else ""
    return out + [f"{who} starts with a second {name(dagger)} in the left hand{instead}: a Poisoner fights "
                  f"with two of the weapon it specializes in"]


def _ghetto_dagger(gd, member: int, sheet: bytes, read) -> List[str]:
    """A Ghetto Fighter's dagger: the right hand's weapon made a plain dagger (of a material it can
    use), whatever its weapon spec, as its +1 is with a dagger: lines for the log. Made once: not
    while it holds a dagger there."""
    from . import kits
    right = game.WEAPON_HANDS[0]
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    hand = next(((i, item) for i, item, _ in gd._worn(member) if item[game.ITEM_SLOT] == right), None)
    if hand is None or specialize.kind_of(struct.unpack_from("<H", hand[1], game.ITEM_TYPE)[0]) == kits.DAGGER:
        return []
    new = start_weapon(sheet, [kits.DAGGER + 1], read)
    if new is None or new[0] != kits.DAGGER:
        return []
    name = gd.item_name(struct.unpack_from("<H", hand[1], game.ITEM_NAME)[0])
    gd.guest.write(items + hand[0] * game.ITEM_SIZE, plain_weapon(hand[1], *new)[0])
    material = MATERIALS.get(read(new[1][0])[8] & 0x4F, "")
    return [f"{gd.creature_name(member)} starts with a plain {material}dagger in place of the {name}: a "
            f"Ghetto Fighter fights best with one"]


def _shield_away(gd, owned) -> Optional[str]:
    """A shield in the left hand left behind (for a second weapon): its name, or None."""
    from . import kits, ring
    left = game.WEAPON_HANDS[1]
    for item_index, item, typ in owned:
        if item[game.ITEM_SLOT] == left and len(typ) > 0 and typ[0] & kits.SHIELD \
                and ring.unlink(gd, ring.Items(gd), item_index, "kit gear", empty=True):
            return gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
    return None
