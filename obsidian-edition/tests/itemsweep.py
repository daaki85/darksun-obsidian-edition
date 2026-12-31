"""Every item of a game's Loader-made copies against the rows its wide box shows (dsloader.itempowers), for
test_item_sweep, which makes the copies. What each must say is worked out here from its record alone, so a row
that itempowers forgets, or gives to the wrong item, is found."""
import os
import struct
import tempfile
from pathlib import Path

from dsloader import dataitems, game, gff, itempowers, ravager, ravitems, ravlog, ravspells, specialize, widesheet

ITEM, NAME, TYPE = 1, 3, 5  # (an object's records: the item, its name's number, its type's)
# What an item does by itself, not by a spell or a score in its record: its Shattered Lands object or type, what a row says
BY_OBJECT = {2754: "Farther than a lantern", 2758: "Farther than a lantern", 2760: "Magical darkness", 30120: "Detects metal"}
BY_TYPE = {game.BACK_GIRDLE_TYPE: "backstab", game.URNST_GIRDLE_TYPE: "against swords", game.MR_AMULET_TYPE: "magic resistance",
           game.SPEED_BOOTS_TYPE: "Twice the movement", game.MOONLIGHT_TYPE: "+4 instead of +2"}
RAV_TYPE = {ravager.mod_type(kind): words for kind, words in BY_TYPE.items()}
RINGS = {False: (game.RING_TYPE, game.CLOAK_TYPE), True: (ravlog.PROT_RING, ravlog.PROT_CLOAK)}
ROBE = {False: game.ROBE_TYPE, True: ravager.mod_type(game.ROBE_TYPE)}
UNARMORED = {False: (game.ROBE_TYPE, game.BRACERS_TYPE), True: (ravager.mod_type(game.ROBE_TYPE), ravager.mod_type(game.BRACERS_TYPE))}
SCENERY = 0x60
BATCH = 12


class Games:
    """The few calls of a GameData that the box's rows need, on the copies in DOS."""

    def __init__(self, dos, folder, sequel, types=None, kept=()):
        from dsloader import areapowers, areas
        self.sequel = sequel
        self.stock = areas.Stock(folder, "wotr" if sequel else "sl")
        self.powers = areapowers
        copy = {} if types else gff.read_gff(Path(dos, ravager.OBJECTS_COPY if sequel else "SEGOBJEX.GFF").read_bytes())
        self.objects = {key[1]: chunk for key, chunk in copy.items() if key[0] == "RDFF"}
        if sequel:
            self.types = types or copy[ravager.TYPES_CHUNK]
            raw = self.stock.resources
            self.names = next(chunk for chunk in raw.values() if b"Tombstone\r\nOlive" in chunk)
            self.names = self.names[self.names.index(b"Tombstone\r\nOlive"):].split(b"\0")[0].decode("latin1").split("\r\n")
            self.own = ravager.item_names(kept)
        else:
            data = gff.read_gff(Path(dos, "GPLDATA.GFF").read_bytes())
            self.types, self.names = data["IT1R", 1], data["NAME", 1]

    def item_name(self, n):
        if not self.sequel:
            return self.names[n * game.ITEM_NAME_SIZE:][:game.ITEM_NAME_SIZE].split(b"\0")[0].decode("latin1")
        if n >= 256:
            return self.own[(n - 256) * 16:][:32].split(b"\0")[0].decode("latin1")
        return self.names[n - 1] if 0 < n <= len(self.names) else f"item {n}"

    def type_record(self, n):
        if not self.sequel:
            return self.types[n * game.ITEM_TYPE_SIZE:][:game.ITEM_TYPE_SIZE]
        record = self.types[n * ravager.TYPE_SIZE:][:ravager.TYPE_SIZE]
        return ravlog.sl_type(record) if len(record) == ravager.TYPE_SIZE else b""

    def spell_name(self, n):
        if self.sequel:
            return ravspells.SPELLS.get(n) or self.powers.spell_name(self.stock, n)
        if n in game.NEW_SPELLS:
            return game.NEW_SPELLS[n]
        return self.powers.spell_name(self.stock, n) if n < 138 else self.powers.spell_name(self.stock, n - 138, True)

    def spell_record(self, n):
        if self.sequel:
            return self.stock.resources.get(("DATA", n), b"")
        data = self.stock.files["DSUN.EXE"].read_bytes()
        return data[struct.unpack_from("<H", data, 8)[0] * 16 + 0x3CB4 * 16 + 0x30 + n * 32:][:32]

    def items(self):
        """(object, record) of every item in the copies, those a creature or a chest carries too."""
        for obj, chunk in sorted(self.objects.items()):
            try:
                records = dataitems.records(chunk)[0]
            except (ValueError, struct.error):
                continue
            for i, r in enumerate(records):
                if r.kind != ITEM or len(r.data) != game.ITEM_SIZE:
                    continue
                rec = bytearray(r.data)
                for part in records[i + 1:]:
                    if part.level == 3 and part.of == i and part.kind in (NAME, TYPE):
                        struct.pack_into("<H", rec, game.ITEM_NAME if part.kind == NAME else game.ITEM_TYPE, part.number)
                yield obj, bytes(rec)


def wanted(games, rec, typ, name):
    """What the item's rows must say: [(label or None for any, words)]."""
    sequel = games.sequel
    kind, = struct.unpack_from("<H", rec, game.ITEM_TYPE)
    plus, = struct.unpack_from("b", rec, game.ITEM_PLUS)
    power, charges = game.item_power(rec), rec[0x0E]
    obj = -struct.unpack_from("<h", rec)[0]
    out = []
    if plus > 0 and kind in RINGS[sequel]:
        out += [("AC bonus", str(plus)), ("Saving throws", f"+{plus}")]
        out += [("Of two rings", "Only the better one")] if kind == RINGS[sequel][0] else []
    if plus > 0 and kind in UNARMORED[sequel]:
        out.append(("AC counts", "Only without armor"))
    if plus > 0 and kind == ROBE[sequel]:
        out.append(("Saving throws", "+1"))
        if plus > 1:
            out.append((None, "+1 Shapeshift a day" if power else "level 1-3 you can cast"))
    if kind in (RAV_TYPE if sequel else BY_TYPE):
        out.append((None, (RAV_TYPE if sequel else BY_TYPE)[kind]))
    for sl_object, words in BY_OBJECT.items():
        if obj == sl_object and not sequel or sequel and ravitems.plain(obj) == ravitems.own_object(sl_object):
            out.append((None, words))
    if sequel and name == "Fine Bow":
        out.append(("Hit", "+1"))
    arrows = {"Chill Arrows": "Chill Touch", "Shocking Arrows": "Shocking Grasp", "Vampiric Arrows": "Vampiric Touch"}
    if name in arrows:  # (made by a Spellarcher: their spell is by their name)
        return out + [("On a hit", arrows[name])]
    if not sequel and name in ("Tome/Understand", "Manual/Quicknss"):  # (their power is what the game takes a scroll by)
        return out + [("Reading it", "+1 WIS for good" if name[0] == "T" else "+1 DEX for good")]
    if power and (name in ("Spellbook", "Bracelet") if sequel else kind in (96, 99)):  # (learnt from: each scroll in Shattered Lands)
        return out + [("Teaches", itempowers.spell_name(games, power - 1))]
    first = 0x140 if sequel else 250
    if not power or name == "Grappling hook":
        return out
    if first <= power < first + 6:
        return out + ([(("STR", "DEX", "CON", "INT", "WIS", "CHA")[power - first], str(charges))] if charges else [])
    if power == (0x146 if sequel else 249):
        return out + [(None, "all your psionic strength back")]
    if sequel and power == 0x147:
        return out + ([("Movement", "")] if charges else [])
    if sequel and typ[9] == 0 and power in (317, 318):
        return out + [("Reading it", "for good")]
    if sequel and 270 <= power <= 320:
        return out  # (a monster's power, on what a spell makes)
    if sequel and kind == 13:
        return out + [("Cursed", "AC 4 worse")]
    spell = itempowers.spell_name(games, power - 1)
    if typ[9] and "Fire" in spell.split()[-1] and spell.split()[0] in ("Resist", "Protection"):
        out.append(("Saving throws", f"+{(4 if sequel else 3) + (kind == ROBE[sequel])} against fire"))
    if typ[9] and spell == "Invisibility":
        out.append(("Saving throws", "who can't see you"))
    return out + [(None, spell)]


def _rows(games, rec):
    """(the item's name, its type's record, its box's rows), None for scenery."""
    kind, = struct.unpack_from("<H", rec, game.ITEM_TYPE)
    typ, name = games.type_record(kind), games.item_name(struct.unpack_from("<H", rec, game.ITEM_NAME)[0])
    if len(typ) < game.ITEM_TYPE_SIZE or typ[8] & SCENERY == SCENERY:
        return None
    family = specialize.kind_of(kind)
    family = specialize.spec_kind_of(kind) if family is None else family
    asked = type("RavGameData" if games.sequel else "GameData", (), {})()  # (widesheet asks the class's name)
    return name, typ, itempowers.rows(games, rec, typ, name, widesheet._blurb_key(asked, kind, name, typ, family))


def _faults(games, rec, obj):
    found = _rows(games, rec)
    if found is None:
        return []
    name, typ, rows = found
    want, faults = wanted(games, rec, typ, name), []
    for label, words in want:
        if not any((label is None or label == a) and words in b for a, b in rows):
            faults.append(f"{name} (object {obj}): no {label or ''} {words!r} in {rows}")
    own = games.sequel and (obj in itempowers.PROMERE or struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == 13)
    if rows and not want and not own and not any(a == "Light" for a, _ in rows):
        faults.append(f"{name} (object {obj}): nothing in it, but {rows}")
    for label, words in rows:
        if len(label) >= itempowers.LABEL or len(words) >= itempowers.VALUE or not words.isascii():
            faults.append(f"{name} (object {obj}): {label!r} {words!r} doesn't fit")
    return faults


def check(test, dos, folder, sequel):
    """Every item's rows say what its record holds and nothing is claimed by an item with nothing in it. How many
    different items there are, and how many have rows."""
    layout = ravlog.apply_layout if sequel else (lambda: None)
    layout()
    try:
        games = Games(dos, folder, sequel)
        seen, spoken, faults = set(), set(), []
        for obj, rec in games.items():
            key, found = itempowers.key(rec), _rows(games, rec)
            if found is None or key in seen:
                continue
            seen.add(key)
            if found[2]:
                spoken.add(key)
            faults += _faults(games, rec, -struct.unpack_from("<h", rec)[0])
        test.assertFalse(faults, "\n".join(faults))
        return len(seen), len(spoken)
    finally:
        if sequel:
            ravlog.restore_layout()


def check_taken_across(test, dos, sl, wotr, save):
    """Every item of Shattered Lands' copies in DOS with something to say, put in the packs of SAVE's party and taken into
    the sequel by the Loader's transfer: its box there has the same rows. How many."""
    from dsloader import icons, ravtransfer as rt
    before = Games(dos, sl, False)
    todo = {}
    for _, rec in before.items():
        found = _rows(before, rec)
        if found and found[2] and not rt.is_scroll(rec) and found[0] != "Flame Blade":  # (a spell's: gone with its fight)
            todo.setdefault(itempowers.key(rec), (rec, found))
    todo, faults = list(todo.values()), []
    places = sorted(rt.carried_places(save, rt.load_sequel(wotr)))[:BATCH]
    for at in range(0, len(todo), len(places)):  # (a few at a time: the sequel has room for so many new names)
        some, party = list(zip(places, todo[at:at + len(places)])), dict(save)
        items = bytearray(party["SAVE", rt.ITEMS])
        for place, (rec, _) in some:
            start, new, own = place * rt.SL_ITEM, bytearray(rec), icons.which(rec)
            if own:  # (its own picture's object, which it has in a running game: icons.repaint)
                struct.pack_into("<H", new, 0, icons.picture(own, True))
            for link in (slice(4, 6), slice(8, 10), slice(game.ITEM_SLOT, game.ITEM_SLOT + 1)):  # (whose it is and where)
                new[link] = items[start:][link]
            items[start:start + rt.SL_ITEM] = new
        party["SAVE", rt.ITEMS] = bytes(items)
        with tempfile.TemporaryDirectory() as folder:
            for made in Path(dos).iterdir():
                if made.name == "SEGOBJEX.GFF" or made.suffix == ".json":
                    os.symlink(made, os.path.join(folder, made.name))
            sequel, failed = rt.with_added(party, rt.load_sequel(wotr), sl, wotr, folder)
            test.assertEqual(failed, [])
            kept = [n for n in ravager.read_added(folder).get(ravitems.NAMES_CHUNK, b"").split(b"\n") if n]
        across = [(rt.item(party["SAVE", rt.ITEMS][place * rt.SL_ITEM:][:rt.SL_ITEM], sequel), found) for place, (_, found) in some]
        ravlog.apply_layout()
        try:
            games = Games(dos, wotr, True, ravager.mod_types_table(sequel.objects[ravager.TYPES_CHUNK]), kept)
            for (rec, obj), (name, _, rows) in across:
                now = _rows(games, rec)
                if now is None or [a for a, _ in now[2]] != [a for a, _ in rows]:
                    faults.append(f"{name}: {rows} in Shattered Lands, {now and now[2]} as object {obj} of the sequel")
                faults += _faults(games, rec, obj)
        finally:
            ravlog.restore_layout()
    test.assertFalse(faults, "\n".join(faults))
    return len(todo)
