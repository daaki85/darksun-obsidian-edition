"""A new warrior's starting weapon in Wake of the Ravager: a +1 weapon of its first weapon-spec pick (Daaki,
2026-11-26).

Shattered Lands' Loader makes the game's bone long sword in hand a plain weapon of a new character's first
weapon kind (weaponchoice.finish_new). The sequel starts its warriors with magic weapons already (its starting
gear's table, ravager.GEAR_TABLE: a fighter's and a gladiator's long sword +1, a thri-kreen's gythka +1 and
chatkcha +1; a ranger's plain long sword), so here the weapon becomes a **+1 weapon of the first pick's kind**:

- a melee pick: the weapon in hand (the right hand's, as ravager.GEAR_HANDS puts it; else the left's) made it,
  or one put in the right hand where neither holds a weapon; a two-handed one sends what the other hand
  holds to the backpack (a fighter's shield, a gladiator's second long sword); a gladiator's left-hand long
  sword stays otherwise, but as a short sword +1 where the two are too heavy to hold together (lighter_second);
- a missile pick (the bow, sling, staff sling, javelin and darts, and the chatkcha, which the sequel's own
  thri-kreen carries in the missile slot): one put in the missile slot, what was there going to the backpack
  (a ranger's bow, a thri-kreen's chatkcha); a bow with the sequel's +1 arrows (as its ranger starts); the
  weapon in hand stays as it is;
- a weapon that is that already (a fighter's or gladiator's long sword +1 for a long sword pick, a
  thri-kreen's gythka or chatkcha for its own kind) stays as it is.

Only those with a first pick (the warriors and the warrior kits that the weapon window asks: DSCLOG2's
WP_ASK). It runs on DSCLOG2's GEAR_DONE while DONE waits (ravlog's _gear_pass), after the weapon window
(CR_WEAPONS) and the game's gear (6F197h, with GEAR_HANDS), before startgear.fill, which then finds the hands
filled.

**The +1 weapons** (PLUS_ONE): the sequel's own +1 item of the kind where it has one (OBJEX.GFF's objects:
its first item record), else the mod's (ravgear.MAGIC's "+1", made only with the new items: NEW), else the
sequel's plain weapon of the kind with a plus of 1 (MADE: its own picture and name; the sequel's names show no
plus, the game adds it). By kind: long sword 633, dagger 631 (stone), mace 634 (bone), axe 635 (metal),
quarterstaff 632, gythka 630, chatkcha 733, sling 734, lotulis 637, double spear 636, darts 732 (the
sequel's); short sword, great axe, pick and polearm (metal) and cahulaks and staff sling +1 (the mod's); club
609, two-handed sword 604, trikal 601 and javelin 702 made +1 (none in either); the bow the plain 700 with the
+1 arrows 730 (none). Then the same kind in other materials made +1 (a fire cleric/fighter's obsidian long
sword), for one who can't use the first (restrict.usable): a psionicist's short sword is of bone or obsidian, a
water cleric's blades of bone (its long sword of wood: the sequel has no bone one), a fire cleric's of obsidian.
Every kind the weapon window offers has one its chooser can use (test_every_choice).
"""

import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

from . import game, kitpages, kits, pickpocket, restrict, specialize, weaponchoice

KIND = specialize.KINDS.index
MADE_VALUE = 20800  # (a plain weapon made +1: the mod's price of a magic melee weapon's plus, ravgear.MELEE_PLUS)
ITEM_PICTURE, ITEM_COUNT, ITEM_VALUE, ITEM_ICON, ITEM_POWER, ITEM_SIZE_BYTE = 0x00, 0x02, 0x06, 0x0C, 0x10, 0x12
# (the sequel's item record, 17h bytes: the picture (the object, negated), the count, the value, the type
# (+0Ah), the game's cache of its icon, the spell (+10h), a byte the game's records vary by weapon, the slot
# (+13h), the name (+14h) and the plus (+16h))


class Weapon(NamedTuple):
    """A +1 weapon for a pick: its type, its item record, whether it is the mod's (ravgear's: only with the
    new items) and whether it is a plain one made +1 here."""
    type: int
    record: bytes
    new: bool = False
    made: bool = False


def _rec(hexed: str) -> bytes:
    return bytes.fromhex(hexed)


def _made(type_: int, hexed: str) -> Weapon:
    rec = bytearray(_rec(hexed))
    struct.pack_into("<H", rec, ITEM_VALUE, MADE_VALUE)
    rec[0x16] = 1
    return Weapon(type_, bytes(rec), made=True)


# By kind (specialize.KINDS), in the order tried. The sequel's records: OBJEX.GFF's object's first item record
# (in no list, no slot; test_ravfirstweapon checks them against the player's file); the mod's: ravgear.item_record's
PLUS_ONE: Dict[int, Tuple[Weapon, ...]] = {
    KIND("long sword"): (Weapon(97, _rec("87fd00000f2730750f27610000000000000005ff1a0001")),   # 633, metal
                         _made(73, "9afd00000f274b000f27490000000000000004ff1a0000"),  # 614, obsidian
                         Weapon(16, _rec("53fd00000f2740510f27100000000000000004ff1a0001"), made=True)),  # 685, wood
    KIND("club"): (_made(29, "9ffd00000f2701000f271d0000000000000004ff210000"),),                # 609
    KIND("dagger"): (Weapon(37, _rec("89fd00000f2710270f27250000000000000005ff1d0001")),       # 631, stone
                     _made(72, "9cfd00000f270a000f27480000000000000004ff1d0000"),  # 612, obsidian
                     Weapon(126, _rec("cea700000f2740510f277e0000000000000004ff1d0001"), new=True, made=True)),  # bone
    KIND("short sword"): (Weapon(109, _rec("44b200000f2740510f276d0000000000000004ff020101"), new=True),  # metal
                          Weapon(105, _rec("6da800000f2740510f27690000000000000004ff020101"), new=True, made=True),  # bone
                          Weapon(107, _rec("28a800000f2740510f276b0000000000000004ff020101"), new=True, made=True)),  # obsidian
    KIND("mace"): (Weapon(67, _rec("86fd00000f27204e0f27430000000000000005ff1c0001")),         # 634, bone
                   Weapon(74, _rec("2aa800000f2740510f274a0000000000000004ff1c0001"), new=True, made=True)),  # obsidian
    KIND("axe"): (Weapon(8, _rec("85fd00000f27204e0f27080000000000000005ff1f0001")),           # 635, metal
                  _made(48, "8bfd00000f2719000f27300000000000000005ff1f0000"),  # 629, obsidian
                  Weapon(106, _rec("6ba800000f2740510f276a0000000000000005ff1f0001"), new=True, made=True)),  # bone
    KIND("great axe"): (Weapon(113, _rec("e2a700000f2740510f27710000000000000005ff200001"), new=True),  # metal
                        _made(51, "a0fd00000f2732000f27330000000000000005ff200000"),  # 608, obsidian
                        Weapon(124, _rec("d2a700000f2740510f277c0000000000000005ff200001"), new=True, made=True)),  # bone
    KIND("pick"): (Weapon(114, _rec("41b200000f2740510f27720000000000000006ff220001"), new=True),  # metal
                   _made(79, "8cfd00000f2732000f274f0000000000000006ff220000")),                # 628, stone
    KIND("quarterstaff"): (Weapon(85, _rec("88fd00000f27983a0f27550000000000000005ff320001")),  # 632
                           ),
    KIND("polearm"): (Weapon(115, _rec("11b200000f2740510f27730000000000000004ff190001"), new=True),  # metal
                      _made(80, "a2fd00000f271e000f27500000000000000004ff190000")),             # 606, bone
    KIND("gythka"): (Weapon(52, _rec("8afd00000f2740510f27340000000000000005ff160001")),       # 630
                     ),
    KIND("cahulaks"): (Weapon(24, _rec("3eb200000f27502d0f27180000000000000004ff310001"), new=True),  # bone
                       _made(24, "9dfd00000f270c000f27180000000000000004ff310000"),  # 611
                       Weapon(133, _rec("72a700000f2740510f27850000000000000004ff310001"), new=True, made=True),  # metal
                       Weapon(134, _rec("6ea700000f2740510f27860000000000000004ff310001"), new=True, made=True)),  # obsidian
    KIND("chatkcha"): (Weapon(25, _rec("23fd00000f2708070f27190000000000000005ff170001")),     # 733
                       ),
    KIND("bow"): (Weapon(18, _rec("44fd00000f271e000f27120000000000000004ff340000")),          # 700 (+1 arrows)
                  ),
    KIND("sling"): (Weapon(93, _rec("22fd00000f27f00a0f275d0000000000000005ff350001")),        # 734
                    ),
    KIND("staff sling"): (Weapon(98, _rec("0eb200000f27f00a0f27620000000000000004ff330001"), new=True),
                          _made(98, "3efd00000f2702000f27620000000000000004ff330000")),         # 706
    KIND("two-handed sword"): (_made(101, "a4fd00000f27dc050f27650000000000000005ff380000"),  # 604
                               Weapon(145, _rec("a4fd00000f2740510f27910000000000000005ff380001"), new=True, made=True)),  # 604's, bone
    KIND("lotulis"): (Weapon(61, _rec("83fd00000f27983a0f273d0000000000000005ff180001")),      # 637
                      Weapon(144, _rec("a8fd00000f2740510f27900000000000000006ff180001"), new=True, made=True)),  # 600's, obsidian
    KIND("double spear"): (Weapon(39, _rec("84fd00000f27983a0f27270000000000000005ff370001")),  # 636
                           ),
    KIND("trikal"): (_made(100, "a7fd00000f2718000f27640000000000000006ff360000"),),            # 601
    KIND("javelin"): (_made(59, "42fd00000f2732000f273b0000000000000004ff1b0000"),),             # 702
    KIND("darts"): (Weapon(38, _rec("24fd0a000f27d0070f27260000000000000005ff230001")),        # 732
                    ),
}
ARROWS_PLUS_ONE = _rec("26fd0c000f2778000f27060000000000000005ff1e0001")  # (730: a ranger's, 12)
# The kinds that go to the missile slot: Shattered Lands' missile kinds, and the chatkcha (the sequel's
# thri-kreen carries its own there)
MISSILE_KINDS = weaponchoice.MISSILE_KINDS | {KIND("chatkcha")}
NEW_PLUS_ONE = frozenset(w.type for ws in PLUS_ONE.values() for w in ws if w.new)


def choice(gd, sheet: bytes, kind: int, read: Callable[[int], bytes], new_items: bool = True) -> Optional[Weapon]:
    """The +1 weapon of KIND the character can use (prefer the sphere's material; mod items only with NEW_ITEMS), or None."""
    known = [w for w in PLUS_ONE.get(kind, ()) if (new_items or not w.new) and len(read(w.type)) >= game.ITEM_TYPE_SIZE]
    # Earth also allows metal. Prefer obsidian within this pick, keeping the usual
    # order for kinds without an obsidian weapon and for every other kit.
    if game.RULES_IN_FORCE & game.RULE_KITS and kits.SEEKER in kitpages.kit_ids(sheet) \
            and kitpages.kit_class_of(sheet, kits.SEEKER) == game.RANGER_CLASSES[restrict.EARTH]:
        known.sort(key=lambda w: restrict.material(read(w.type)) != restrict.OBSIDIAN)
    for weapon in restrict.fitting_first(sheet, known, lambda w: w.type, read):
        if restrict.usable(sheet, weapon.type, read(weapon.type)):
            return weapon
    return None


def _a(words: str) -> str:
    """WORDS with its article (an axe +1)."""
    return ("an " if words[0] in "aeiou" else "a ") + words


def made_over(old: bytes, weapon: Weapon) -> bytes:
    """Item record OLD made WEAPON: its picture, count, value, type, spell, name and plus WEAPON's, the icon
    cache cleared (the game loads it anew); its place in its list and its slot kept."""
    rec = bytearray(old)
    new = weapon.record
    for at, size in ((ITEM_PICTURE, 2), (ITEM_COUNT, 2), (ITEM_VALUE, 2), (game.ITEM_TYPE, 2), (ITEM_POWER, 2),
                     (ITEM_SIZE_BYTE, 1), (game.ITEM_NAME, 2), (game.ITEM_PLUS, 1)):
        rec[at:at + size] = new[at:at + size]
    struct.pack_into("<H", rec, ITEM_ICON, 0)
    return bytes(rec)


def fill(gd, new_items: bool = True) -> List[str]:
    """The party's New characters with a first weapon pick given a +1 weapon of its kind (the module's
    notes): lines for the log. NEW_ITEMS: whether the mod's new items are in the game (ravgear's)."""
    out: List[str] = []
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or not game.being_new(gd, rec):
            continue
        out += fill_member(gd, member, new_items)
    return out


def fill_member(gd, member: int, new_items: bool = True) -> List[str]:
    """Party member MEMBER's weapon made a +1 of its first pick's kind, if it has a pick: lines for the log."""
    from . import npcitems, pickpocket, ring
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    read: Callable[[int], bytes] = lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
    rec = gd.creature(member)
    index = struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0]
    sheet = gd.guest.read(sheets + index * game.SHEET_SIZE, game.SHEET_SIZE)
    owned = list(gd._worn(member))
    if len(sheet) < game.SHEET_SIZE or not owned:
        return []  # (no gear yet: the game gives it at DONE)
    first = game.spec_kinds(sheet)[0]
    if not first:
        return []
    kind = first - 1
    who, what = gd.creature_name(member), specialize.KINDS[kind]
    weapon = choice(gd, sheet, kind, read, new_items)
    if weapon is None:
        return [f"{who} keeps the starting weapon: no matching {what} available"]
    type_of = lambda item: struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
    at = lambda slot: next(((i, item) for i, item, _ in owned if item[game.ITEM_SLOT] == slot), None)
    right, left = game.WEAPON_HANDS
    out: List[str] = []
    if kind in MISSILE_KINDS:
        hold = [(weaponchoice.MISSILE_SLOT, at(weaponchoice.MISSILE_SLOT))]
    else:
        melee = lambda found: found is not None and bool(read(type_of(found[1]))[0] & restrict.MELEE)
        hold = [(h, at(h)) for h in (right, left) if melee(at(h))][:1] or [(right, at(right))]
    slot, held = hold[0]
    if held is not None and type_of(held[1]) == weapon.type and held[1][game.ITEM_PLUS] >= 1:
        return []  # (that already: a fighter's long sword +1, a thri-kreen's gythka)
    name = lambda item: gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
    given = what if kind == weaponchoice.BOW else f"{what} +1"  # (no bow +1: +1 arrows with it)
    if held is not None and kind in MISSILE_KINDS:  # (a ranger's bow, a thri-kreen's chatkcha: to the backpack.
        # If it can't go (no free cell, or no backpack list past the game's reserve), nothing changes and a later
        # pass tries again: made over, it would be lost, #1028, as the shield's case, #855)
        cell = pickpocket.free_cell(gd, ring.Items(gd), member)
        if cell is None or not pickpocket.place(gd, member, held[0], cell):
            return []
        out.append(f"    {who}'s {name(held[1])} goes into the backpack")
        held = None
    # (a weapon taking both hands: the other hand's item into the backpack first. If it can't go (no free
    # cell, or no backpack list past the game's reserve), nothing changes and a later pass tries again, so
    # the shield is never left beside a two-handed weapon, #855)
    moved: List[str] = []
    if slot in (right, left) and weaponchoice.two_handed(gd, sheet, weapon.type):
        other = at(left if slot == right else right)
        if other is not None:
            cell = pickpocket.free_cell(gd, ring.Items(gd), member)
            if cell is None or not pickpocket.place(gd, member, other[0], cell):
                return []
            moved.append(f"    {who}'s {name(other[1])} goes into the backpack: the weapon takes both hands")
    if held is not None:
        was = name(held[1])
        # (the record as it is now: moving the other hand's item out of the list may have changed its link)
        now = gd.guest.read(items + held[0] * game.ITEM_SIZE, game.ITEM_SIZE)
        gd.guest.write(items + held[0] * game.ITEM_SIZE, made_over(now, weapon))
        line = f"{who} starts with {_a(given)} for {weaponchoice.chosen_as(sheet, kind)}, in place of the {was}"
    elif npcitems.add_to(gd, member, weapon.record, slot):
        line = f"{who} starts with {_a(given)} for {weaponchoice.chosen_as(sheet, kind)}"
    else:
        return [f"{who} keeps the starting weapon: no room for {_a(what)} +1"]
    if weapon.made:
        line += " (a plain one made +1)"
    out.insert(0, line)
    if kind == weaponchoice.BOW:
        if at(weaponchoice.AMMO_SLOT) is None and npcitems.add_to(gd, member, ARROWS_PLUS_ONE, weaponchoice.AMMO_SLOT):
            out.append(f"    {who} has +1 arrows with it")
        weaponchoice.bow_ahead(gd, member)
    return out + moved


HEAVY = 30  # (the game refuses a second weapon when both weigh more: "CANNOT USE TWO HEAVY WEAPONS", 779CEh)


def lighter_second(gd, new_items: bool = True) -> List[str]:
    """The New characters' left-hand weapon made a short sword +1 (a dagger +1 without the mod's items) where both hands'
    are heavy: lines for the log. The sequel starts its gladiator with a long sword +1 in each hand, a pair its own rule
    lets nobody take up again once one is off (played 2026-12-28). Run after the kit's and classes' gear."""
    types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    read: Callable[[int], bytes] = lambda t: gd.guest.read(types + t * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
    out: List[str] = []
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or not game.being_new(gd, rec):
            continue
        held = {item[game.ITEM_SLOT]: (index, item) for index, item, _ in gd._worn(member)
                if item[game.ITEM_SLOT] in game.WEAPON_HANDS}
        records = [read(struct.unpack_from("<H", item, game.ITEM_TYPE)[0]) for _, item in held.values()]
        if len(held) < 2 or not all(len(t) >= game.ITEM_TYPE_SIZE and t[0] & restrict.MELEE
                                    and struct.unpack_from("<H", t, pickpocket.TYPE_WEIGHT)[0] > HEAVY for t in records):
            continue
        index = struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0]
        sheet = gd.guest.read(sheets + index * game.SHEET_SIZE, game.SHEET_SIZE)
        for what in ("short sword", "dagger"):
            weapon = choice(gd, sheet, KIND(what), read, new_items)
            if weapon is not None:
                place, item = held[game.WEAPON_HANDS[1]]
                gd.guest.write(items + place * game.ITEM_SIZE, made_over(item, weapon))
                was = gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
                out.append(f"{gd.creature_name(member)} starts with {_a(what)} +1 in the second hand, in place of the {was}: "
                           "two heavy weapons can't be held together")
                break
    return out


def weapon_first(gd) -> None:
    """Each New character's weapon in hand (the right hand's, else the left's) made the first of its item
    list, the others kept in their order (their records' contents moved one place on, each keeping its place
    in the list), as the inventory screen leaves a weapon put in a hand. The sequel's weapon lines (View
    Character's DAM, the inventory's) take a double spear behind another item of the list (a sling given after
    it: startgear's) for no weapon at all, the bare hand's 2x1D1 shown (2026-11-26); a lotulis there was taken.
    Before it, a bow goes ahead of its arrows (weaponchoice.bow_ahead): the game's own gear for a ranger and a
    psionicist has them the other way round, and the lines gave the arrows' numbers ("+1 Arrow 0.5x1D6+1", 2026-12-27).
    Run after the gear's other items are given (startgear.fill), as they go first in the list."""
    items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    link = slice(game.ITEM_NEXT, game.ITEM_NEXT + 2)
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or not game.being_new(gd, rec):
            continue
        weaponchoice.bow_ahead(gd, member)
        for hand in game.WEAPON_HANDS:
            done = False
            for field in game.CREATURE_ITEM_LISTS:
                chain = [(index, item) for index, item, _ in gd._worn(member, (field,))]
                at = next((n for n, (_, item) in enumerate(chain) if item[game.ITEM_SLOT] == hand), None)
                if at is None:
                    continue
                done = True
                if at > 0:
                    for n in range(at + 1):  # (position n takes the record that was before it; the first the weapon's)
                        index, item = chain[n]
                        new = bytearray(chain[n - 1][1] if n else chain[at][1])
                        new[link] = item[link]
                        gd.guest.write(items + index * game.ITEM_SIZE, bytes(new))
                break
            if done:
                break
