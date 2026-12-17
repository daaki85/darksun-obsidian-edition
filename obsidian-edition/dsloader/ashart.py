"""Wall of Ash in Ravager's OBJEX2. Keep Wall of Fire's 26 by 34 tile and (12, 33) anchor."""

import random
import struct

from . import gff, icons, whirlart

FIRE, OBJECT = 8419, 8434
FRAMES = 8  # DSCLOG2's WW_DRAW offsets the cycle for each copy along the wall.
# Ravager PAL 1000, shared by every region. Skip the cycling greys at 240-248.
ASH = (253, 252, 251, 250, 249, 235, 234, 233)
EMBER = 180


def frame(turn: int) -> icons.Rows:
    """A rough bank, lit from upper left. Only the wind-blown flakes move."""
    rows = [[None] * 26 for _ in range(34)]
    rng = random.Random(114)
    for x in range(26):
        edge = abs(x - 12.5) / 12.5
        foot = 33 - round(3 * edge ** 3) - rng.randrange(2)
        crest = 20 + round(9 * edge ** 2) + rng.randrange(-1, 2)
        for y in range(crest, foot + 1):
            depth = y - crest
            shade = max(1, 4 - depth // 2) + rng.choice((-1, 0, 0, 1))
            if y == foot:
                shade = 0
            rows[y][x] = ASH[shade]
    rows[27][10] = EMBER

    # Stagger the starts so each flake clears the crest and fades before wrapping.
    for i in range(32):
        age = (turn + i) % FRAMES
        x = rng.randrange(3, 21) + age // 2
        y = rng.randrange(17, 24) - age * rng.choice((1, 2, 2))
        shade = rng.choice((5, 6, 7)) - age // 4
        rows[y][x] = ASH[shade]
        if i % 4 == 0 and age < 6:
            rows[y + 1][x - 1] = ASH[shade - 2]
    return rows


def chunks(objects: gff.Chunks) -> gff.Chunks:
    record = bytearray(objects["OJFF", FIRE])
    struct.pack_into("<H", record, icons.OJFF_ICON, OBJECT)
    return {("OJFF", OBJECT): bytes(record),
            ("BMP ", OBJECT): whirlart.encode_frames([frame(t) for t in range(FRAMES)])}
