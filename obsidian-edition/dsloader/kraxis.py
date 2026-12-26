"""Pair the commander's new pack with the ending that leaves his sword on the body.

Flag 272 belongs to the first wave. Only the new spawn sets 396, so even a
commander saved on the battlefield before the update gets the old reward.
"""
import struct

from . import dataitems, game, gff, gpl
from .files import opened, without
from .kalzith import _Script
from .pensasks import GOTO, LONGEST

OBJECT, SWORD = 271, 2605
KEY = ("GPL ", 62)
SPAWN, MESSAGE, AFTER = 0x1229, 0x16E5, 0x174B
FLAG = 396
MARK = ("var", 13, FLAG)
TEST = ("var", 141, FLAG)


def prepare(objects, scripts):
    """Return both replacements or neither. Unknown game copies keep the original reward."""
    from . import worldgear
    if not objects or not scripts:
        return None
    try:
        chunks, fields = gpl.load_scripts(opened(scripts).read())
        ending = script_chunks(chunks, fields)
        if not ending:
            return None
        source = gff.read_gff(opened(objects).read())
        sword = worldgear.game_object_item(source, SWORD)
        if not sword or struct.unpack_from("<H", sword, game.ITEM_NAME)[0] != 300 or sword[game.ITEM_PLUS] != 4:
            return None
        pack = worldgear.object_chunks(source, (), [(OBJECT, [sword])])["RDFF", OBJECT]
        if dataitems.items_of(pack).count(dataitems.placed(sword)) == 1:
            return pack, ending[KEY]
    except (OSError, gff.GffError, gpl.ScriptError, KeyError, ValueError, IndexError, struct.error) as e:
        without(e)
        return None
    return None


def script_chunks(chunks, field_types):
    script = chunks.get(KEY)
    if not script:
        return {}
    # Wide reads and writes of the same flag use CDh and a big-endian
    # word. A destination also accepts 4Dh. Decline even ambiguous matches.
    read = gpl.encode_expr(TEST)
    write = bytes([read[0] & 0x7F]) + read[1:]
    if any(read in data or write in data for (kind, _), data in chunks.items() if kind in gpl.SCRIPT_TYPES):
        return {}
    ops = {op.at: op for op in gpl.decode(script, field_types)}
    if not all(i in ops for i in (0x48D, SPAWN, 0x1237, MESSAGE, 0x171B, 0x1720, 0x173C, AFTER)):
        return {}
    if (ops[0x48D].code != 0x16 or ops[0x48D].args != [("n", 1), ("var", 13, 272)]
            or ops[SPAWN].code != 0x25 or ops[SPAWN].args[:1] != [("n", -OBJECT)]
            or ops[MESSAGE].code != 0x4F or ops[MESSAGE].args[:1] != [("n", 98)]
            or ops[0x171B].code != 0x4F or ops[0x171B].args != [("n", 98), ("var", 134, 2)]
            or ops[0x1720].code != 0x18 or ops[0x173C].code != 0x25
            or ops[0x173C].args[:1] != [("n", -SWORD)]
            or not any(op.code == 0x39 and op.args == [("n", n) for n in (1, -SWORD, 32766, 9999)]
                       for op in gpl.walk(ops[0x1720]))):
        return {}
    s = _Script()
    s.label("commander")
    s.op(0x25, *ops[SPAWN].args)
    s.op(0x16, ("n", 1), MARK)
    s.op(GOTO, ("n", 0x1237))
    s.label("victory")
    s.op(0x18, TEST)
    s.op(0x3E, ("label", "arena"))
    s.op(0x4F, ("n", 98), ("str", "Kraxis' sword, Dragonsbane, lies beside his body. "))
    s.op(0x4F, ("n", 98), ("var", 134, 2))
    s.op(GOTO, ("n", AFTER))
    s.label("arena")
    s.op(0x67)
    s.op(0x4F, ("n", 98), ("str", "You find Dragonsbane, the sword of Kraxis. "))
    s.op(GOTO, ("n", 0x171B))
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    if len(out) > LONGEST:
        return {}
    gpl.put_jumps(out, script, field_types, [(SPAWN, s.at["commander"]), (MESSAGE, s.at["victory"])])
    return {KEY: bytes(out)}
