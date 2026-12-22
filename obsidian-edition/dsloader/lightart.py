"""Indexed artwork for carried lights. Both games use these Shattered Lands drawings."""

import struct
import zlib
from pathlib import Path

TORCH, LANTERN, COIN = 2750, 2752, 2754
LIGHT_LANTERN, DARK_LANTERN = 2758, 2760  # (continual light and continual darkness)
LANTERNS = (LANTERN, LIGHT_LANTERN, DARK_LANTERN)  # (what the lantern square takes)
CONTINUAL = (COIN, LIGHT_LANTERN)  # (the spell's light, worn at the neck or in the lantern square)
FILES = {TORCH: "torch.png", LANTERN: "lantern.png", COIN: "light-coin.png",
         LIGHT_LANTERN: "light-lantern.png", DARK_LANTERN: "dark-lantern.png"}


def picture(data) -> int:
    """Item record DATA's picture as Shattered Lands numbers it (the sequel's past stealth.LIGHT_OFFSET)."""
    from . import stealth
    return -struct.unpack_from("<h", data)[0] - stealth.LIGHT_OFFSET


def is_continual(data) -> bool:
    """Whether item record DATA is the lantern of Continual Light or of Continual Darkness."""
    return picture(data) in (LIGHT_LANTERN, DARK_LANTERN)


def drawing(obj):
    """Read our unfiltered 8-bit indexed PNGs without adding a Loader dependency."""
    data = Path(__file__).with_name(FILES[obj]).read_bytes()
    width, height, depth, colour, compression, filtering, interlace = struct.unpack_from(">IIBBBBB", data, 16)
    if (depth, colour, compression, filtering, interlace) != (8, 3, 0, 0, 0):
        raise ValueError("light icon must be an 8-bit indexed PNG")
    blocks = []
    pos = 8
    while pos < len(data):
        size, kind = struct.unpack_from(">I4s", data, pos)
        if kind == b"IDAT":
            blocks.append(data[pos + 8:pos + 8 + size])
        pos += 12 + size
    pixels = zlib.decompress(b"".join(blocks))
    stride = width + 1
    if len(pixels) != height * stride or any(pixels[::stride]):
        raise ValueError("light icon must use unfiltered scanlines")
    return [[p or None for p in pixels[y + 1:y + stride]] for y in range(0, len(pixels), stride)]
