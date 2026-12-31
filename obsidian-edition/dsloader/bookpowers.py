"""The attacks the monster books give the mod's creatures (Shattered Lands), as the game's own monsters have
theirs: a bit in a monster kind's properties, and the power it casts. Data, and one routine of the game's written
shorter to make room for a twelfth special action; DSCLOG has no part in it.

  * FLOATER (Terrors of the Desert, PDF page 45): the first tentacle that hits in a round paralyses for 2d6 rounds
    unless saved against. The page has every tentacle do it, for 2d6 turns: Daaki's choice, 2026-12-31. Fire does it
    two and a half times the damage, as much as the game's byte holds (the page's is four).
  * WALL_WALKER (City by the Silt Sea, PDF page 195): its first blow paralyses for 1d6 rounds. Its other protections stay.
  * HORROR (the red and the black silt horror, Terrors Beyond Tyr, PDF pages 96 and 94): its bite, the first blow of
    a round, paralyses for 2d6 rounds (the pages': 3d6 and 3d4).
  * GIANT (the desert giant, Revised Campaign Setting): throws a rock for 2d10, one turn in four.
  * OBSIDIAN (Terrors of the Desert, PDF page 50): smashes its fists together, one turn in four: the page's 2d6 and a
    poison of 2d10, or 2d4 with a save, are one roll of 4d8 here, half with a save against poison. The page's round at -4
    isn't kept. Its other protections are the golems' (kind 23).

The kinds are ones that no creature of the game's has. Powers 172 and 173 were the shadows', which drain STR instead
(DSCLOG's SHADOW_DRAIN) and only lend their numbers to it; nothing in the game casts 188 or 194.
gamepatch.PATCHES has patches() in the copy of DSUN.EXE."""

import struct

WALL_WALKER, FLOATER, GIANT, OBSIDIAN, HORROR = 28, 29, 34, 35, 36
BRIEF_BIT, HOLD_BIT, ROCK_BIT, SMASH_BIT = 2, 3, 30, 8
BRIEF, HOLD, ROCK, SMASH = 172, 173, 188, 194
FIRE_CLASS, FIRE_PERCENT = 12, 250  # (a resistance class no kind of the game's has)

KINDS, CLASSES = 0x5400 + 0x3E45 * 16, 0x5400 + 0x3E45 * 16 + 0xA8
RECORDS = 0x41F70
PROPERTIES = {  # kind: (the game's bits, the class) then ours
    WALL_WALKER: ((10, 27, 28, 29), 0, (0, BRIEF_BIT, 9, 28), 6),
    FLOATER: ((28,), 0, (HOLD_BIT,), FIRE_CLASS),
    GIANT: ((5, 11, 17, 24, 27, 28), 0, (ROCK_BIT,), 0),
    OBSIDIAN: ((1, 11), 13, (5, 7, SMASH_BIT, 10), 8),
    HORROR: ((1, 10), 11, (HOLD_BIT,), 0),
}
# A thri-kreen's bite (189) with other times: 1d6 and 2d6 rounds, a save against paralysis
_PARALYSE = "04feff00{}00003c0001000004ffff53ff004247162062ffff22010000010021"
POWERS = {
    BRIEF: ("04feff00100000010001000004ffff4eff00404c742047ffff000400001106c0", _PARALYSE.format("61")),
    HOLD: ("04feff006200003c0001000004ffff51ff00424c742060ffff22040000010121", _PARALYSE.format("62")),
    # Turn Pebble into Boulder's throw, ten squares, 2d10, no save
    ROCK: ("06000000430000ffff580200064c1f54ff0040481b20622cff23000200510cb9",
           "06a000001000000100010000" "04ffff51080040471520" "62ffff000800" "00110ac0"),
    # the Styr's breath: 4d8 of poison, a save for half, with splinters of stone and no picture on the ground
    SMASH: ("051c00000000003c0001000003441f4dff000047132061ffff000000000100a0",
            "061400001000000100280000" "06ffff51ff0040491520" "62ffff000100" "00210821"),
}
# The game's pick of a special action (5A90Fh): one turn in four, the first of eleven bits that the kind has. Both
# tables are copied to the stack there. Written again to read them where they are, in the routine, twelve long and
# from the last to the first. The far calls stay where they were (their segments are put in as the game loads the
# routine), and so do the four bytes that went with the two calls that are gone (at 5A929h and 5A93Ah).
ROUTINE, OVERLAY = 0x5A90F, 0x56CC0
BITS = (26, 20, 31, 30, 6, 12, 18, 19, 21, 22, 29, SMASH_BIT)
ACTIONS = (27, 181, 185, 30, 138, 175, 179, 180, 182, 183, 43, SMASH)
_GAMES = ("558bec83ec1856578b7e068d46f416501e68d005b90b009a520400008d46e816501e68db05b90b009a520400008bdf6bdb03b860038ec0"
          "268b87370c6bc03ac41e651603d826837f1600743c9a22080000660fbfc066c1e00266bb00800000669966f7fb0bc0752033f68a42f450"
          "579a2000c00583c4040ac074078a42e8b400eb094683fe0b7ce2b8ffff5f5ec9cb")


def _routine(actions):
    """The game's routine in its own room, with ACTIONS, the power of each of BITS (the last of them the smash's)."""
    code = bytearray(bytes.fromhex(_GAMES))

    def put(at, *parts):
        data = b"".join(bytes.fromhex(p) if isinstance(p, str) else p for p in parts)
        code[at - ROUTINE:at - ROUTINE + len(data)] = data
        return at + len(data)

    last, bits, powers = len(BITS) - 1, 0x5A91C, 0x5A92B
    put(0x5A91A, "eb20")  # jmp past the tables
    put(put(bits, bytes(BITS[::-1])), "90")
    put(put(powers, bytes(actions[::-1])), "909090")
    # (the roll, rand() x 4 / 8000h: 0 is a rand() below 2000h)
    at = put(0x5A960, "3d0020", "7332")  # cmp ax,2000h / jae no
    put(at, b"\x90" * (0x5A974 - at), "be", struct.pack("<H", last),  # mov si,last
        "2e8a84", struct.pack("<H", bits - OVERLAY), "5057")  # each: mov al,[cs:bits+si] / push ax / push di / (the call)
    put(0x5A983, "83c404", "0ac0", "7409",  # add sp,4 / or al,al / jz next
        "2e8a84", struct.pack("<H", powers - OVERLAY), "32e4", "eb07",  # mov al,[cs:powers+si] / xor ah,ah / jmp out
        "4e", "79e1", "90", "b8ffff")  # next: dec si / jns each / no: mov ax,-1 / out:
    return bytes(code)


def patches(patch, special_acid):
    """PATCH(name, offset, original, replacement) for each change; SPECIAL_ACID the braxat's power, in place of Fireball."""
    out = []
    for kind, (bits, cls, ours, our_class) in PROPERTIES.items():
        dword = lambda some: struct.pack("<I", sum(1 << b for b in some))
        out.append(patch(f"book_kind_{kind}", KINDS + 4 * kind, dword(bits), dword(ours)))
        if cls != our_class:
            out.append(patch(f"book_class_{kind}", CLASSES + kind, bytes((cls,)), bytes((our_class,))))
    out.append(patch("floater_fire", KINDS + 0xD2 + 12 * FIRE_CLASS, bytes.fromhex("300008000000000000640000"),
                     struct.pack("<4H4B", 2, 0, 0, 0, FIRE_PERCENT, 0, 0, 0)))
    for power, (game, ours) in POWERS.items():
        out.append(patch(f"book_power_{power}", RECORDS + 32 * power, bytes.fromhex(game), bytes.fromhex(ours)))
    out.append(patch("special_actions", ROUTINE, bytes.fromhex(_GAMES), _routine((special_acid,) + ACTIONS[1:])))
    return tuple(out)
