"""New characters' starting gear filled out (the Options tab's "Fuller starting gear").

The game gives a character of several classes one class's gear only (a fighter's or ranger's,
else a cleric's, a thief's, a psionicist's, a preserver's, a druid's), and the class rules
(restrict.py) then take away what its classes can't use: a thief/psionicist was left with no
melee weapon, an air or fire cleric with no weapon at all. Before a New character is first played,
once the game has given its gear (and the class, weapon and kit rules have had theirs: weaponchoice.py),
the Loader:

- puts a melee weapon in its right hand if that is empty: one from its backpack (a cleric's club),
  else a plain one it can use (its weapon spec's kind first; then a short sword, club, mace,
  dagger or quarterstaff, a cleric the club and mace first; else a chatkcha), of a material it
  can use (a fire cleric's obsidian mace, an air cleric's obsidian dagger);
- with the class restrictions, leaves a multiclass preserver's armour out (no preserver spells in it;
  the shield stays);
- gives a sling for the missile slot to one with no missile weapon (a Battle Dancer a bow and
  arrows; a Spellarcher has its Fine Bow already, spellarrows.starting_gear; a fire or earth cleric, who can't use one, a chatkcha of its material for the backpack);
- fills its empty chest, arm and leg slots with leather armour, where it may wear it (not a
  multiclass preserver, for its spells);
- gives a Stalker, Assassin or Shinobi a plain cloak.

A thri-kreen is given nothing here (K'ratchek keeps her chatkcha): its claws serve it better than another
weapon, and it wears no armour or cloak. Its weapon spec's weapon is weaponchoice.finish_new's.

The game's own party (Gerakis, K'ratchek, Cermak, Cilla: already Okay) has it too, once, as the
game starts (defaultparty.py).

Each item only where the character can use it (its classes' lists, the class restrictions if in
force, its kit's) and has nothing of the kind already: so given once.
"""

import struct
from typing import Callable, List, Optional, Tuple

from . import game, kits, npcitems, restrict, ring, specialize, weaponchoice

KIND = specialize.KINDS.index
SLOT = game.EQUIP_SLOTS.index
RIGHT, LEFT = game.WEAPON_HANDS
# The hands a weapon in hand may go to, the first free one taken while no melee weapon is in either: Shattered
# Lands' game keeps the weapon in the right hand; Wake of the Ravager's own gear put most classes' weapon in the
# left hand (a fighter's behind its shield in the right), which the Loader's copy of the program changes
# (ravager.GEAR_HANDS), so there either (ravlog's layout), for a game started without that change (RAV_SKIP)
HANDS = (RIGHT,)
BACKPACK = 14  # (the first backpack cell: 0-13 are worn)
THRI_KREEN = 8  # (the race: given nothing, its claws better than a weapon; it wears no armour
                #   or cloak)
# the game's own plain items (SEGOBJEX's templates): leather chest, arm and leg armour, a cloak;
# and the bone long sword the plain weapons are made from (worldgear.TEMPLATE)
LEATHER = ((SLOT("chest"), npcitems._item("02fc000000000a00000006000000000004ff070000")),
           (SLOT("arm"), npcitems._item("01fc000000001400000007000000000004ff080000")),
           (SLOT("legs"), npcitems._item("fefb000000001400000008000000000004ff090000")))
CLOAK = npcitems._item("e3fb000000001400000041003500000003ff0e0000")
CLOAK_KITS = frozenset((kits.STALKER, kits.ASSASSIN, kits.SHINOBI))  # (given a cloak)
WEAPON = npcitems._item("0cfc000000002d000000510000000000" "04ff1c0000")
# the right hand's weapon, kind by kind, after the weapon spec's
# (the chatkcha last, thrown from the hand, for one that can use no melee weapon at all)
HAND_ORDER = tuple(KIND(k) for k in ("short sword", "club", "mace", "dagger", "quarterstaff", "chatkcha"))
CLERIC_HAND_ORDER = tuple(KIND(k) for k in ("club", "mace", "dagger", "short sword", "quarterstaff", "chatkcha"))


def _type(rec: bytes) -> int:
    return struct.unpack_from("<H", rec, game.ITEM_TYPE)[0]


def can_use(gd, sheet: bytes, type_: int, typ: bytes) -> bool:
    """Whether the character can use an item type: the game's class lists (or its kit allowing it)
    and the class restrictions (restrict.usable); never what its kit forbids."""
    if len(typ) < game.ITEM_TYPE_SIZE:
        return False
    return restrict.usable(sheet, type_, typ)


def preserver_bare(sheet: bytes) -> bool:
    """A multiclass preserver: no preserver spells while it wears armour (restrict.no_spells)."""
    classes = [c for c in sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] if c]
    return sheet[game.SHEET_RACE] != game.HUMAN and len(classes) > 1 and restrict.PRESERVER in classes


def _weapon(gd, sheet: bytes, kind: int, read) -> Optional[Tuple[bytes, Tuple[int, int, int, int]]]:
    """A plain weapon of a kind in the first material the character can use: (record, weapon)."""
    for weapon in (weaponchoice.PLAIN[kind],) + weaponchoice.OTHERS.get(kind, ()):
        if can_use(gd, sheet, weapon[0], read(weapon[0])):
            return weaponchoice.plain_weapon(WEAPON, kind, weapon)[0], weapon
    return None


def weapon_hand(gd, member: int) -> List[str]:
    """Party member MEMBER's weapon in the weapon hand and its shield in the other (both games, 2026-11-28):
    a shield in the right hand (the one the attacks a round are counted for) goes to the left, a weapon
    there coming to the right in its place; a melee weapon alone in the left hand goes to the right. Wake of
    the Ravager's own party starts so (Terrannus: his Shield +1 in the right hand, his Longsword +1 in the
    left; defaultparty.rav_hands), as did its new characters before ravager.GEAR_HANDS; Shattered Lands'
    game keeps the weapon in the right hand, so this is a safety net there. Lines for the log."""
    from . import pickpocket, ring
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    read: Callable[[int], bytes] = lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
    owned = list(gd._worn(member))
    at = lambda slot: next(((i, item) for i, item, _ in owned if item[game.ITEM_SLOT] == slot), None)
    flags = lambda item: read(_type(item))[0] if _type(item) < game.NO_ITEM else 0
    shield = lambda found: found is not None and bool(flags(found[1]) & restrict.SHIELD)
    melee = lambda found: found is not None and bool(flags(found[1]) & restrict.MELEE) and not shield(found)
    right, left = at(RIGHT), at(LEFT)
    who = gd.creature_name(member)
    name = lambda item: gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
    if shield(right) and not shield(left):
        if left is not None:
            cell = pickpocket.free_cell(gd, ring.Items(gd), member)
            if cell is None or not pickpocket.place(gd, member, right[0], cell):
                return []
            if not pickpocket.place(gd, member, left[0], RIGHT):
                pickpocket.place(gd, member, right[0], RIGHT)  # (as it was)
                return []
        if not pickpocket.place(gd, member, right[0], LEFT):
            return []
        if left is None:
            return [f"{who}'s {name(right[1])} goes to the left hand: the right is the weapon hand"]
        return [f"{who}'s {name(left[1])} goes to the right hand, the weapon hand, and the {name(right[1])} to the left"]
    if right is None and melee(left) and pickpocket.place(gd, member, left[0], RIGHT):
        return [f"{who}'s {name(left[1])} goes to the right hand, the weapon hand"]
    return []


def fill(gd) -> List[str]:
    """The party's New characters' starting gear filled out (the module's notes): lines for the log."""
    out: List[str] = []
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or not game.being_new(gd, rec):
            continue
        out += fill_member(gd, member)
    return out


def fill_member(gd, member: int) -> List[str]:
    """Party member MEMBER's starting gear filled out, if it has some (the game's own party too:
    defaultparty.py): lines for the log."""
    from . import pickpocket, ring
    out: List[str] = []
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    read: Callable[[int], bytes] = lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
    name = lambda rec: gd.item_name(struct.unpack_from("<H", rec, game.ITEM_NAME)[0])
    rec = gd.creature(member)
    index = struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0]
    sheet = gd.guest.read(sheets + index * game.SHEET_SIZE, game.SHEET_SIZE)
    owned = list(gd._worn(member))
    if len(sheet) < game.SHEET_SIZE or not owned:
        return out  # (no gear yet: the game gives it when the character is made)
    if sheet[game.SHEET_RACE] == THRI_KREEN:
        return out  # (its claws serve it better than a weapon, and it wears none of the rest)
    who = gd.creature_name(member)
    classes = [c for c in sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] if c]
    given: List[str] = []

    def mine():
        return list(gd._worn(member))

    def slot_free(slot: int) -> bool:
        return not any(item[game.ITEM_SLOT] == slot for _, item, _ in mine())

    def give(rec_: bytes, slot: Optional[int], where: str = "") -> bool:
        if slot is not None and not slot_free(slot):
            return False
        if not npcitems.add_to(gd, member, rec_, slot):
            return False
        given.append(f"{gd.item_name(struct.unpack_from('<H', rec_, game.ITEM_NAME)[0])}{where}")
        return True

    # a multiclass preserver's armour left out
    if preserver_bare(sheet):
        for item_index, item, _ in owned:
            if restrict.is_armour(read(_type(item))) \
                    and ring.unlink(gd, ring.Items(gd), item_index, "starting gear", empty=True):
                out.append(f"{who}'s {name(item)} is left behind: no preserver spells can be cast in armour")

    # the weapon in the weapon hand, the shield in the other (weapon_hand)
    out += weapon_hand(gd, member)
    owned = list(gd._worn(member))

    # a melee weapon in hand (HANDS)
    melee = lambda item: bool(read(_type(item))[0] & restrict.MELEE) and can_use(gd, sheet, _type(item), read(_type(item)))
    other = lambda hand: LEFT if hand == RIGHT else RIGHT
    hand = next((h for h in HANDS if slot_free(h)), None)
    if hand is not None and hand != RIGHT and any(item[game.ITEM_SLOT] in (RIGHT, LEFT) and melee(item)
                                                  for _, item, _ in mine()):
        hand = None  # (a melee weapon in the other hand already)
    both = lambda t: weaponchoice.two_handed(gd, sheet, t) and not slot_free(other(hand))
    if hand is not None:
        spare = next(((i, item) for i, item, _ in mine() if item[game.ITEM_SLOT] >= BACKPACK and melee(item)
                      and not both(_type(item))), None)
        if spare is not None:
            if pickpocket.place(gd, member, spare[0], hand):  # (refused when the item list is full: no line, #999)
                out.append(f"{who} takes the {name(spare[1])} from the backpack in hand")
        else:
            cleric = any(c in restrict.CLERICS for c in classes)
            chosen = [k - 1 for k in game.spec_kinds(sheet)
                      if k and k - 1 not in weaponchoice.MISSILE_KINDS]
            for kind in chosen + list(CLERIC_HAND_ORDER if cleric else HAND_ORDER):
                new = _weapon(gd, sheet, kind, read)
                if new is not None and read(new[1][0])[0] & (restrict.MELEE | restrict.THROWN) \
                        and not both(new[1][0]):
                    give(new[0], hand, " (in hand)")
                    break

    # a missile weapon (a Battle Dancer's the bow, with arrows: kits.DANCER_KINDS; a Spellarcher has its
    # Fine Bow from the kit rules, spellarrows.starting_gear)
    if not any(specialize.kind_of(_type(item)) in weaponchoice.MISSILE_KINDS for _, item, _ in mine()):
        from . import kitpages
        dancer = bool(game.RULES_IN_FORCE & game.RULE_KITS) \
            and kits.BATTLE_DANCER in kitpages.kit_ids(sheet)
        bow = _weapon(gd, sheet, KIND("bow"), read) if dancer else None
        sling = _weapon(gd, sheet, KIND("sling"), read)
        if bow is not None:
            # (the bow and its arrows together or neither: room for both past the game's reserve first, and
            # the bow taken back if the arrows are refused all the same (a list the game had no object for),
            # so a later pass, finding no missile weapon, gives both; never a bow with nothing to shoot,
            # the grant then passed by for good: Codex's #1039)
            if ring.held(gd).spare_items(1):
                had = {i for i, _, _ in mine()}
                if give(bow[0], weaponchoice.MISSILE_SLOT):
                    if give(weaponchoice.arrows(bow[0]), weaponchoice.AMMO_SLOT):
                        weaponchoice.bow_ahead(gd, member)
                    else:
                        new_bow = next((i for i, item, _ in mine() if i not in had
                                        and item[game.ITEM_SLOT] == weaponchoice.MISSILE_SLOT), None)
                        if new_bow is not None and ring.unlink(gd, ring.Items(gd), new_bow, "starting gear",
                                                               empty=True):
                            given.pop()  # (its line: no bow kept)
        elif sling is not None:
            give(sling[0], weaponchoice.MISSILE_SLOT)
        elif not any(specialize.kind_of(_type(item)) == KIND("chatkcha") for _, item, _ in mine()):
            chatkcha = _weapon(gd, sheet, KIND("chatkcha"), read)
            if chatkcha is not None:
                give(chatkcha[0], None)

    # leather armour, and a cloak for the kits that hide
    wear = [] if preserver_bare(sheet) else list(LEATHER)
    from . import kitpages
    if game.RULES_IN_FORCE & game.RULE_KITS and set(kitpages.kit_ids(sheet)) & CLOAK_KITS:
        wear.append((SLOT("cloak"), CLOAK))
    for slot, item in wear:
        if not any(_type(i) == _type(item) for _, i, _ in mine()) and can_use(gd, sheet, _type(item), read(_type(item))):
            give(item, slot)

    if given:
        out.append(f"{who} starts with more gear: {', '.join(given)}")
    return out
