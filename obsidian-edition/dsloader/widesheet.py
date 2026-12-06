"""Selected-party sheet text and the item board's weapon rows for Recompiled. A private
directory belongs to one launch."""
import os
import struct
import tempfile
from typing import Dict, Optional, Tuple

from . import creationinfo, game, itemgate, specialize

_session = None
_pid = None
_last = None


def environment(env):
    global _session, _pid, _last, _last_items
    _last_items = None
    _kinds.clear()
    if env.get("DS_WIDE") == "0":
        _session = _pid = _last = None
        return env
    try:
        _session = tempfile.TemporaryDirectory(prefix="darksun-sheet-")
    except OSError:
        _session = None
        return env
    _pid = _last = None
    env = dict(env, DS_WIDE_SHEETS=os.path.join(_session.name, "party"),
               DS_WIDE_ITEMS=os.path.join(_session.name, "items"))
    creation = os.path.join(_session.name, "creation")
    if creationinfo.write(creation):  # (the creation board's class and kit panel)
        env["DS_WIDE_CREATION"] = creation
    return env


def started(pid):
    global _pid
    _pid = pid


def publish(log):
    global _last, _last_items
    if _session is None or log.game is None:
        return
    guest = getattr(log.guest, "guest", log.guest)
    if guest.proc.pid != _pid:
        return
    path = os.path.join(_session.name, "party")
    records = []
    natural = []
    for member in range(game.PARTY_SIZE):
        sheet = log.game.sheet(member)
        classes = sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]
        names = " / ".join(game.CLASS_NAMES[c] for c in classes if c in game.CLASS_NAMES)
        kit = log.game.kit(member) if names else ""
        score = log.read_languages(member) if game.THIEF in classes else 255
        scores = (-128, -128)
        if names:
            attacks = log.game.weapon_hits(member, include_natural=True)
            if attacks and attacks[-1].item == -1:
                scores = attacks[-1].thac0, attacks[-1].bite_thac0()
        natural.extend(value if -128 < value <= 127 else -128 for value in scores)
        records.append(struct.pack("<72sB64s384s", sheet, score, names.encode("cp437"),
                                   (kit or "").encode("cp437", "replace")))
    data = b"DSS1" + b"".join(records) + struct.pack("<8b", *natural)
    if data != _last and _write(path, data):
        _last = data
    items = item_rows(log.game)
    if items is not None and items != _last_items and _write(os.path.join(_session.name, "items"), items):
        _last_items = items


def _write(path: str, data: bytes) -> bool:
    try:
        with open(path + ".new", "wb") as stream:
            stream.write(data)
        os.replace(path + ".new", path)
        return True
    except OSError:
        return False  # The guest's stats keep updating if its optional display is closed.


# The item board's weapon rows (the board Daaki approved, 2026-12-04): the weapon's kind when its
# name doesn't say it, the hands each party member needs for it, and the kind's trait as the
# player guide's Equipment section tells it: a heading, one sentence on the board and the rule's
# numbers once INFO is pressed. A trait the Options tab has turned off isn't shown.
TRAITS = {
    "gythka": ("PIERCING STRIKE", "The first swing each round can weaken the foe's armour.",
               "The first swing each round takes -4 to hit. A damaging hit worsens the foe's AC by 1 until "
               "the fight ends. Wounds stack up to AC 10. Other swings are normal.", game.RULE_WEAPON_TRAITS),
    "cahulaks": ("TANGLE", "An extra off-hand attack can tangle a foe.",
                 "A damaging hit can cost a man-sized or smaller foe its next turn. It saves against "
                 "petrification. The two heads use two-weapon penalties.", game.RULE_WEAPON_TRAITS),
    "staff sling": ("STINKPOTS", "Throws stinkpots that can nauseate a foe.",
                    "A stinkpot deals 1D3 damage. A failed poison save gives -2 to hit for 1D3+1 rounds. "
                    "Undead and poison-immune foes resist nausea.", game.RULE_WEAPON_TRAITS),
    "polearm": ("REACH", "Reach a foe up to two squares away.",
                "Keep the other hand free of weapons. Reach extends over creatures, up to two across and "
                "one along. Walls block it.", 0),
    "lotulis": ("SECOND FOE", "A specialist can strike a second adjacent foe.",
                "With two or more swings, the last can hit another foe beside you on the first target's "
                "side.", 0),
    "double spear": ("SECOND FOE", "A specialist can strike a second adjacent foe.",
                     "With two or more swings, the last can hit another adjacent foe on the first target's "
                     "side. The second head deals 1 less damage.", 0),
    "trikal": ("TRIP", "Two-square reach. A specialist can trip a foe.",
               "A damaging specialist hit trips a man-sized or smaller foe for its next turn unless it saves "
               "against paralysis. Anyone wielding it has polearm reach.", 0),
}
# What each kind is, a line over its trait: the Athasian weapons' from the Dark Sun weapons guide Daaki
# gave (2026-12-06, https://www.geocities.ws/danach.geo/guide_1.html), said shorter; the numbers stay
# the mod's (TRAITS). The other kinds have none until Daaki approves theirs.
BLURBS = {
    "gythka": "A thri-kreen polearm with wicked blades at either end; its thick shaft serves as a staff too.",
    "cahulaks": "Two four-bladed heads of carved mekillot bone tied to the ends of a long rope, one in each hand.",
    "lotulis": "Barbed crescent blades on both ends of a long shaft: a weapon even a half-giant is wary of.",
    "double spear": "A spear with a second spearhead on its butt end.",
    "trikal": "A six-foot shaft topped by three blades over sharp serrations, its other end weighted.",
    "chatkcha": "A thri-kreen's crystal throwing wedge; its spin brings it back to the thrower when it misses.",
}
ITEM_ROW = "<32s24s4s24s96s224s128s"  # name, kind, the hands for each member (1 or 2), heading, sentence, INFO, blurb
_last_items: Optional[bytes] = None
_kinds: Dict[Tuple[int, int], Tuple[str, str, bool]] = {}


def _text(value: str, size: int) -> bytes:
    return value.encode("cp437", "replace")[:size - 1]


def item_rows(gd) -> Optional[bytes]:
    """DSI2, the names of the party's half-giants who hold a two-handed weapon in one hand (16 bytes
    for each member, empty for the rest), the number of rows, then a row for each weapon in the game's item table, by its name as
    the item box shows it (without its plus): its kind, the hands each party member needs (1, 2, or
    1 for a half-giant with the Options' rule) and its trait."""
    try:
        items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
        table = gd.guest.read(items, itemgate.ITEM_RECORDS * game.ITEM_SIZE)
    except Exception:
        return None
    if len(table) < itemgate.ITEM_RECORDS * game.ITEM_SIZE:
        return None
    one_hand = []
    for member in range(game.PARTY_SIZE):
        sheet = gd.sheet(member)
        one_hand.append(len(sheet) > game.SHEET_RACE and sheet[game.SHEET_RACE] == game.RACE_HALF_GIANT
                        and bool(game.RULES_IN_FORCE & game.RULE_HALF_GIANT))
    rows: Dict[str, bytes] = {}
    for at in range(0, len(table), game.ITEM_SIZE):
        rec = table[at:at + game.ITEM_SIZE]
        item_type, name_index = struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], struct.unpack_from("<H", rec, game.ITEM_NAME)[0]
        kind = specialize.kind_of(item_type)
        if kind is None:
            continue
        key = (item_type, name_index)
        if key not in _kinds:
            _kinds[key] = (gd.item_name(name_index), specialize.KINDS[kind], gd.two_handed_type(item_type))
        name, family, both = _kinds[key]
        shown = name.lower() if sorted(name.lower()) == sorted(family) else family  # (the sequel's Chatchka)
        if name.startswith("item ") or name in rows:
            continue
        trait = TRAITS.get(family)
        if trait and trait[3] and not game.RULES_IN_FORCE & trait[3]:
            trait = None
        hands = bytes(1 if not both or one_hand[m] else 2 for m in range(game.PARTY_SIZE))
        heading, sentence, info = trait[:3] if trait else ("", "", "")
        rows[name] = struct.pack(ITEM_ROW, _text(name, 32), _text(shown[0].upper() + shown[1:], 24), hands,
                                 _text(heading, 24), _text(sentence, 96), _text(info, 224),
                                 _text(BLURBS.get(family, ""), 128))
    names = b"".join(struct.pack("16s", _text(gd.creature_name(m) if one_hand[m] else "", 16))
                     for m in range(game.PARTY_SIZE))
    return b"DSI2" + names + struct.pack("<H", len(rows)) + b"".join(rows[n] for n in sorted(rows))
