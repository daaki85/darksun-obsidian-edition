"""Read the NPC casting lists from the installed executable, without changing them."""
import struct

from . import game


def spell_name(stock, n, psionic=False):
    """What the game calls wizard or priest spell N, or psionic power N."""
    data = stock.files["DSUN.EXE"].read_bytes()
    header = struct.unpack_from("<H", data, 8)[0] * 16
    ds = header + game.DGROUP * 16
    if stock.game == "wotr":
        rec = stock.resources.get(("DATA", n + 235 if psionic else n), b"")
        name = rec[32:64].split(b"\0", 1)[0]
    elif psionic:
        name = data[ds+game.SPELL_NAMES:ds+game.SPELL_NAMES_END].split(b"\0")[n]
    else:
        at, = struct.unpack_from("<H", data, header + game.SPELL_INFO_OFF + (n-1) * game.SPELL_INFO_SIZE + 5)
        name = data[ds+at:ds+at+64].split(b"\0", 1)[0]
    return game.title(name.decode("cp437").strip()) if name else str(n)


def choices(stock, psionic):
    wake = stock.game == "wotr"
    data = stock.files["DSUN.EXE"].read_bytes()
    header = struct.unpack_from("<H", data, 8)[0] * 16

    def word(at):
        return struct.unpack_from("<H", data, at)[0]

    # SL 5DAF5h / 5A7BDh use fixed rows. Wake 62294h / 5F44Ah
    # follow far pointers to lists ending in FFFFh or FFh.
    if wake:
        selector, table, count = (0x410, 3, 8) if psionic else (0x478, 20, 13)
        base = header + 16*word(0x4b080 + selector) + table
    else:
        selector, table, count = (0x2f0, 28, 9) if psionic else (0x408, 0x110, 9)
        base = header + 16*word(0x46770 + selector) + table
    rows = {0: ()}
    for i in range(count):
        if wake:
            off, seg = struct.unpack_from("<HH", data, base + 4*i)
            at = header + 16*seg + off
        else:
            at = base + i * (10 if psionic else 14)
        names = []
        for j in range(64 if wake else (10 if psionic else 7)):
            n = data[at+j] if psionic else word(at+2*j)
            if n == (255 if psionic else 65535) or not psionic and not wake and not n:
                break
            if n >= (34 if psionic else (235 if wake else 138)):
                raise ValueError("Unrecognised NPC spell list")
            names.append(spell_name(stock, n, psionic))
        else:
            if wake:
                raise ValueError("Unterminated NPC power list")
        # Repetitions weight a random choice. Only remove them for display.
        rows[i + int(psionic)] = tuple(dict.fromkeys(names))
    return rows


def protections(stock):
    """Base game descriptions. The optional manual-rules patch can adjust SL kinds."""
    from . import monsters
    data = stock.files["DSUN.EXE"].read_bytes()
    if stock.game == "sl":
        table = monsters.MonsterTables(lambda at, n: data[0x5400+at:0x5400+at+n], 0)
        return {i: monsters.describe(table.defences(i, False)) for i in range(monsters.KIND_COUNT)}

    from . import ravlog
    ds = 0x5200 + 0x47e00
    immune = struct.unpack_from("<18H", data, ds + ravlog.RESIST_IMMUNE)
    halves = struct.unpack_from("<7H", data, ds + ravlog.RESIST_HALF)
    rows = {}
    for i, mask in enumerate(immune):
        half = halves[i] if i < len(halves) else 0
        d = monsters.defences([], 0, False,
                              percent=lambda kinds: ravlog.resist_percent(mask, half, kinds))
        rows[i] = monsters.describe(d)
    return rows
