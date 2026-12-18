"""Shattered Lands, GPL 62. The arena (GPL 2, 0ACCh) calls 0FAAh and reaches
victory without the command at 1229h that creates the Army Commander. Move
the battle's write-only flag 272 from the first wave to that command. Old
saves before the battle have it clear. The ending tests it before the give
and its full-pack fallback. Keep all existing entry points in place.
"""
from . import gpl
from .kalzith import _Script
from .pensasks import GOTO, LONGEST

OBJECT, SWORD = 271, 2605
KEY = ("GPL ", 62)
SPAWN, MESSAGE, AFTER = 0x1229, 0x16E5, 0x174B
MARK = ("var", 13, 272)


def script_chunks(chunks, field_types):
    script = chunks.get(KEY)
    if not script:
        return {}
    ops = {op.at: op for op in gpl.decode(script, field_types)}
    if not all(i in ops for i in (0x48D, SPAWN, 0x1237, MESSAGE, 0x1720, 0x173C, AFTER)):
        return {}
    if (ops[0x48D].args != [("n", 1), MARK] or ops[SPAWN].code != 0x25
            or ops[SPAWN].args[0] != ("n", -OBJECT) or ops[MESSAGE].code != 0x4F
            or ops[0x173C].args[:1] != [("n", -SWORD)]):
        return {}
    s = _Script()
    s.label("commander")
    s.op(0x25, *ops[SPAWN].args)
    s.op(0x16, ("n", 1), MARK)
    s.op(GOTO, ("n", 0x1237))
    s.label("victory")
    s.op(0x18, ("var", 141, 272))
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
    gpl.put_jumps(out, script, field_types, [(0x48D, 0x493), (SPAWN, s.at["commander"]),
                                              (MESSAGE, s.at["victory"])])
    return {KEY: bytes(out)}
