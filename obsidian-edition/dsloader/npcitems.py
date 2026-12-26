"""Items of the Loader's own on people in the slave pens.

- Kurzak, the leader of the guards: a metal Short Sword (Shadowseeker, a short sword +1, with the
  magic weapons' switch: arms.py; a thief can lift it) and a leather Helm.
- Legcrusher, the half-giant monster trainer: Inixhide, his Leather Chest Armor +1 (a name of its
  own, as the magic items Alagorn tells of have: alagorn.py).
- Pehtucl, the head templar (the Templar in the pens' south-west corner, who carries the
  Obsidian Bloodwrath): a Ring of Protection +1 (+1 AC, +1 on saves; a thief can lift it); and
  the chest beside him (object 1568, its sling and two trinkets the game's) the Cloak of
  Protection +1, which he would gain nothing from: under AD&D's rule a cloak does nothing with a
  shield, and he carries one (people.py puts on what people carry).

The game has no short sword, and no cloak whose plus counts, so those two have item types of
the Loader's own: DSCLOG adds TYPES after the game's 115 each time it reads its type table
in, as it adds names after its 322 (names.py). The items are in their people's objects in the
Loader's copy of SEGOBJEX (PENS: dataitems.py, worldgear.data_chunks), so the game makes the
three with them.
"""

import struct
from typing import List, Optional, Tuple

from . import game, pickpocket, ring
from .game import GameData

SHORT_SWORD, CLOAK, RING = 0x144, 0x145, 0x146  # name entries DSCLOG adds
INIXHIDE = 0x158  # (Legcrusher's leather)
# in names.NAMES (the Loader's names past the game's). Pehtucl's ring is named as the arena's, in an entry of its own
# so that each keeps its own icon (icons.py)
NAMES = {SHORT_SWORD: b"Short Sword", CLOAK: b"Cloak/Protectn", RING: ring.NAME, INIXHIDE: b"Inixhide"}
GAME_TYPES, SHORT_SWORD_TYPE, CLOAK_TYPE = game.GAME_TYPES, game.SHORT_SWORD_TYPE, game.CLOAK_TYPE
BONE_HELM_TYPE = game.BONE_HELM_TYPE
TYPES = (  # as DSCLOG's EXTRA_TYPES has them
    bytes.fromhex("010030001e00fa00040501010601000072160001"),  # the metal long sword's (63), 1d6
    bytes.fromhex("000000000a000a00400800000000008" "0ff1f0001"),  # the Cloak's (65): its plus counts for AC
    # the Helm's (5), of bone, worn by those who can wear the bone scale armour (+10h, the classes:
    # 126Fh, no thieves, where the Helm has 166Fh) (bonescale.py)
    bytes.fromhex("000000000f00fa0001060000000000806f120000"),
    # a bone short sword and a bone axe, a new warrior's (weaponchoice.py)
    bytes.fromhex("010030000f00fa0001050101060100007817" "0001"),
    bytes.fromhex("010010001e00fa0001050101080100007817" "0001"),
    # an obsidian short sword and an obsidian axe
    bytes.fromhex("010030001e00fa0003050101060100007e17" "0001"),
    bytes.fromhex("010010001e00fa0003050101080100007e17" "0001"),
    # a plain metal short sword (worldgear.py): the first's
    bytes.fromhex("010030001e00fa00040501010601000072160001"),
    # bracers of defense (bracers.py): the cloak of protection's, worn on the arms
    bytes.fromhex("000000000a000a00400300000000008" "0ff1f0001"),
    # metal versions (worldgear.py): the Dagger's, the Mace's, the Great Axe's, the pick's, the
    # Polearm's, of metal, for the metal long sword's clerics (the dagger an air cleric's too)
    bytes.fromhex("010020000a00fa000405010104010000f31f0000"),
    bytes.fromhex("010008006400fa00040501010601010072160001"),
    bytes.fromhex("010010004600fa00040501010a01004062160002"),
    bytes.fromhex("010020002800fa00040501010601010072170000"),  # (1d6+1: the footman's pick)
    bytes.fromhex("010030009600fa00040501010a01004072160006"),
    # a circlet and a crown (worldgear.py): the Necklace's, worn on the head, not armour
    bytes.fromhex("000000000100fa00" "4006000000000000" "ff1f0000"),
    bytes.fromhex("000000000500fa00" "4006000000000000" "ff1f0000"),
    # plate mail's chest, arm and leg armour (worldgear.py): the Chain's, heavier, AC 3, 2, 2
    bytes.fromhex("00000000fa00fa00040100000000008" "06f120301"),
    bytes.fromhex("000000004b00fa00040300000000008" "06f120200"),
    bytes.fromhex("000000004b00fa00040a00000000008" "06f120200"),
    # the Cloak and Boots of Elvenkind (worldgear.py, stealth.py): the Cloak's (65), the Boots' (68),
    # for thieves and rangers (their class bits, 600h)
    bytes.fromhex("000000000a000a00050800000000000" "000060001"),
    bytes.fromhex("0000000001000a00850400000000000" "000060000"),
    # Galefang's (worldgear.py): the metal Dagger's, air clerics' too (DSCLOG gives every dagger
    # type the air cleric's bit, 1); fire and water clerics not
    bytes.fromhex("010020000a00fa000405010104010000f31f0000"),
    # bone and obsidian great axes (weaponchoice.py, worldgear.py): the metal one's, of bone
    # (lighter, 50, still too heavy to backstab with; for water clerics) and of obsidian (for earth,
    # fire and water clerics)
    bytes.fromhex("010010003200fa00010501010a01004068160002"),
    bytes.fromhex("010010004600fa00030501010a0100406e160002"),
    # a bone dagger (weaponchoice.py, worldgear.py): the obsidian Dagger's (17), of bone, for water
    # and air clerics and not fire ones
    bytes.fromhex("010020000a00fa000105010104010000fb1f0000"),
    # a robe (robes.py): the cloak of protection's, worn on the chest, not armour, for preservers,
    # psionicists and druids
    bytes.fromhex("000000000a000a00400100000000008" "090010001"),
    # a metal shield (worldgear.py's Ironbulwark): the game's leather Shield's (4), of metal, for the
    # classes of its wooden one (126Fh: no thieves)
    bytes.fromhex("040000003200fa0004050000000000806f120100"),
    # the girdles (worldgear.py): the game's Belt's (42), worn at the waist, no material shown
    bytes.fromhex("000000000100140040020000000000" "00ff1f0000"),
    bytes.fromhex("000000000100140040020000000000" "00ff1f0000"),
    # the Amulet of Magic Resistance (worldgear.py): the game's Necklace's (36), worn at the neck
    bytes.fromhex("000000000100fa0040070000000000" "00ff1f0000"),
    # the Boots of Speed (worldgear.py; DSCLOG's SPEED_BOOTS): the game's Boots' (68), anyone's
    bytes.fromhex("0000000001000a0085040000000000" "00ff1f0000"),
    # metal cahulaks (champions.py's mul; DSCLOG's METAL_CAHULAKS): the game's Cahulaks' (21), of metal
    bytes.fromhex("010028007800fa0004050101060100" "407b160001"),
    # obsidian cahulaks (weaponchoice.py; DSCLOG's OBSIDIAN_CAHULAKS): the game's Cahulaks' (21), of
    # obsidian, the fire cleric's bit added (+10h: 4): earth and fire clerics' (restrict.py; air clerics
    # may use any cahulaks)
    bytes.fromhex("010028007800fa0003050101060100" "407f160001"),
    # Wake of the Ravager's weapon kinds (DSCLOG's, game.RAVAGER_TYPES): a two-handed sword (obsidian
    # 1d10), a lotulis (stone 1d10), a double spear and a trikal (wood, gladiators'), a javelin and
    # darts (thrown as the chatkcha)
    bytes.fromhex("010010009600fa00030501010a0100" "406e160002"),
    bytes.fromhex("010038006400fa00020501010a0100" "407a160002"),
    bytes.fromhex("010020003c00fa0080050101080100" "4040100001"),
    bytes.fromhex("010018005000fa00800501010a0100" "4040100001"),
    bytes.fromhex("120020001400fa00830c0602060100" "007f120000"),
    bytes.fromhex("120020000500fa00800c0404030100" "00fb1f0000"),
    # ... and metal ones (+8: 4) of the two-handed sword, the lotulis and the javelin
    bytes.fromhex("010010009600fa00040501010a0100" "406e160002"),
    bytes.fromhex("010038006400fa00040501010a0100" "407a160002"),
    bytes.fromhex("120020001400fa00040c0602060100" "007f120000"),
    # ... an obsidian lotulis (fire clerics' too: +10h 167Eh) and a bone great sword (water clerics'; 11 lb,
    # lighter as the game's other bone weapons: the user's, 2026-11-27)
    bytes.fromhex("010038006400fa00030501010a0100" "407e160002"),
    bytes.fromhex("010010006e00fa00010501010a0100" "406e160002"),
    # the Chitinward (worldgear.py; game.KREEN_TYPES): the game's leather chest, arm and leg armour's (6, 7, 8),
    # their weights too, of no material, for every class a thri-kreen may be (+10h 137Fh: the clerics, druid,
    # fighter, gladiator, psionicist, ranger), AC 1 each as leather's (a plus on top); a kreen's alone (DSCLOG's KREEN_RACE)
    bytes.fromhex("000000006000fa004001000000000080" "7f130101"),
    bytes.fromhex("000000002400fa004003000000000080" "7f130100"),
    bytes.fromhex("000000001200fa00400a000000000080" "7f130100"),
    # Torch: one pound, hand slot, all classes, no weapon flags, damage dice or AC.
    bytes.fromhex("000000000a00fa004005000000000000ff1f0000"),
    # Hooded lantern: two pounds, light slot, no armour or material prefix.
    bytes.fromhex("000000001400fa00400d000000000000ff1f0000"),
    # Moonlight (moonlight.py): the game's obsidian long sword's (45)
    bytes.fromhex("010030001e00fa0003050101080100007e160001"),
)
TSR_TYPES_COUNT, TSR_TYPES_FIRST, TSR_TYPES_PTR = 210, 212, 214


ITEM_VALUE = 0x06  # an item's price (a word, in the game's coins)


def _item(template: str, plus: int = 0, type_: Optional[int] = None, name: Optional[int] = None,
          value: Optional[int] = None) -> bytes:
    """An item record from one of the game's templates (SEGOBJEX), in no list and no slot."""
    rec = bytearray.fromhex(template)
    struct.pack_into("<H", rec, game.ITEM_NEXT, game.NO_ITEM)
    struct.pack_into("<H", rec, ring.ITEM_CONTENTS, game.NO_ITEM)
    rec[game.ITEM_SLOT] = 0xFF
    if type_ is not None:
        struct.pack_into("<H", rec, game.ITEM_TYPE, type_)
    if name is not None:
        struct.pack_into("<H", rec, game.ITEM_NAME, name)
    rec[0x0C] = 0  # (the game's cache of the item's picture; the Cloak's template has 35h)
    rec[game.ITEM_PLUS] = plus & 0xFF
    if value is not None:
        struct.pack_into("<H", rec, ITEM_VALUE, value)
    return bytes(rec)


# pictures and the rest from the game's own: the metal long sword, the Helm, Leather Chest
# Armor, the Cloak
SWORD = _item("0afc00000000f40100003f000000000006ff1c0000", type_=SHORT_SWORD_TYPE, name=SHORT_SWORD)
HELM = _item("03fc000000000500000005000000000004ff060000")
# priced as magic items (the templates have the plain ones' 10 and 20: the game's Drake Armor +1 is
# 8000, Silk Armor +2 4000, Chain Chest Armor 1500, its magic rings 30000-50000, the Living Cloak
# 20000): the leather +1 6000, the cloak 15000, as the Rings of Protection (ring.VALUE)
CHEST_VALUE, CLOAK_VALUE = 6000, 15000
CHEST_ARMOR = _item("02fc000000000a00000006000000000004ff070000", plus=1, name=INIXHIDE, value=CHEST_VALUE)
CLOAK_ITEM = _item("e3fb000000001400000041003500000003ff0e0000", plus=1, type_=CLOAK_TYPE, name=CLOAK, value=CLOAK_VALUE)
RING_ITEM = ring.RING[:game.ITEM_NAME] + struct.pack("<H", RING) + ring.RING[game.ITEM_NAME + 2:]
KURZAK, LEGCRUSHER, PEHTUCL = 29, 326, 37  # their objects (Pehtucl's: the Templar with the Bloodwrath)
PEHTUCL_CHEST = 1568  # the chest beside him, at (201, 1402) (only there: RGN29's entity table)


def pens(magic_arms: bool = True) -> List[Tuple[int, Tuple[bytes, ...]]]:
    """(object, items) for each of the three, and Pehtucl's chest: Kurzak's sword Shadowseeker
    with MAGIC_ARMS."""
    from . import arms
    sword = arms.shadowseeker(SWORD) if magic_arms else SWORD
    return [(KURZAK, (sword, HELM)), (LEGCRUSHER, (CHEST_ARMOR,)), (PEHTUCL, (RING_ITEM,)),
            (PEHTUCL_CHEST, (CLOAK_ITEM,))]


def types_ready(gd: GameData, tsr_hdr) -> bool:
    """The game's type table has DSCLOG's types, numbered from GAME_TYPES."""
    if tsr_hdr is None:
        return False
    first, off, seg = struct.unpack("<HHH", gd.guest.read(tsr_hdr + TSR_TYPES_FIRST, 6))
    return first == GAME_TYPES and seg * 16 + off == game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)


def _new_list(gd: GameData, it, creature: int, lists) -> Optional[int]:
    """An empty item list for the creature, from the game's free objects, in its last list word."""
    free = it.word(ring.FREE_THINGS)
    if free >= ring.THING_COUNT or game.NO_ITEM not in lists or not it.spare_things():  # (ring.RESERVE)
        return None
    ds = gd.ds * 16
    gd.guest.write(ds + ring.FREE_THINGS, struct.pack("<H", it.thing(free)[1] & 0xFFFF))
    gd.guest.write(ds + ring.THINGS_USED, struct.pack("<H", it.word(ring.THINGS_USED) + 1))
    gd.guest.write(it.things + free * 3, struct.pack("<BH", game.THING_ITEM, game.NO_ITEM))
    offset = game.CREATURE_ITEM_LISTS[len(lists) - 1 - lists[::-1].index(game.NO_ITEM)]
    base = game.far_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + creature * game.CREATURE_SIZE
    gd.guest.write(base + offset, struct.pack("<H", free))
    return free


def add_to(gd: GameData, creature: int, rec: bytes, slot: Optional[int] = None) -> bool:
    """An item from the game's free list, made `rec`, put first in the creature's (last
    non-empty) item list, or a new one if they have none: worn in `slot` if given and free,
    else in a backpack cell of its own. A party member's in the list for that slot
    (pickpocket.party_list: worn, held or in the backpack, as the inventory screen keeps it); anyone
    else's worn or held the same way, as the game's own people's are (pickpocket.npc_list_for: worn
    in the first list, where it counts for AC, a weapon in the held one, where it is fought with). False if there's nowhere (or no item
    record) for it. The lists read with the gate held (ring.held)."""
    it = ring.held(gd)
    lists = [struct.unpack_from("<h", gd.creature(creature), o)[0] for o in game.CREATURE_ITEM_LISTS]
    thing = next((t for t in reversed(lists) if 0 <= t < ring.THING_COUNT), None)
    used = {data[game.ITEM_SLOT] for t in lists for _, data in it.chain(t, inside=False)}
    cell = slot if slot is not None and slot not in used else pickpocket.free_cell(gd, it, creature)
    item = it.word(ring.FREE_ITEMS)
    if cell is None or item >= ring.ITEM_RECORDS or not it.spare_items():  # (the game's own left some: ring.RESERVE)
        return False
    typ = gd.item_type_record(rec) if struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] < game.NO_ITEM else b""
    if creature < game.PARTY_SIZE:
        thing = pickpocket.party_list(gd, it, creature, cell, typ)
        if thing is None:
            return False
        it = ring.Items(gd)  # (read again: the list may be new)
    elif pickpocket.npc_list_for(cell, typ) is not None:  # (on the body: where the game's own people keep it)
        thing = pickpocket.list_at(gd, it, creature, pickpocket.npc_list_for(cell, typ))
        if thing is None:
            return False
        it = ring.Items(gd)  # (read again: the list may be new)
    elif thing is None:  # no list yet (no things of their own): one, as the game's allocator gives it
        thing = _new_list(gd, it, creature, lists)
        if thing is None:
            return False
        it = ring.Items(gd)  # (read again: the list is new)
    kind, first = it.thing(thing)
    if kind != game.THING_ITEM or it.word(ring.FREE_ITEMS) != item:
        return False  # (the free list changed meanwhile: the game's own doing, left alone)
    gd.guest.write(gd.ds * 16 + ring.FREE_ITEMS, it.item(item)[game.ITEM_NEXT:game.ITEM_NEXT + 2])
    ring.took(item, f"an item (picture {struct.unpack_from('<H', rec, 0)[0]:04X}h) for creature {creature}")
    rec = bytearray(rec)
    struct.pack_into("<h", rec, game.ITEM_NEXT, first)
    rec[game.ITEM_SLOT] = cell
    gd.guest.write(it.items + item * game.ITEM_SIZE, bytes(rec))
    gd.guest.write(it.things + thing * 3, struct.pack("<Bh", game.THING_ITEM, item))
    from . import icons
    icons.fit(gd, item)  # (the Loader's own icon at once, not a pass later)
    return True
