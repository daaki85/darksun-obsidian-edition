"""The palette of the area the party is in, or on its way into, from the game's files.

The helpers read the palette off the screen, so theirs is the last area's until a new one is drawn. What is worked
out from it (the hour's light: nighttint.py; the combat log's colours: combatlog.py) then came up in the wrong
colours for the new area's first pictures: the City of Draj's sand was bright pink for its whole fade-in
(2026-12-23). The game names the area it goes to some seconds before it draws it, so the Loader reads that area's
own palette from its file meanwhile, until the helper has read it off the screen. The same when the game fades out and
in again inside an area: worked out from the black in between, every colour was the first one (the Lower Mines were a
sheet of orange for a second after each ride in the mine car, 2026-12-27).
"""

from typing import Callable, Iterable, List, Optional

from . import gff

SIZE = 256 * 3  # (256 colours of red, green and blue, 0-63 each, as the VGA's)
FADED = 0.9  # a palette with less light in it than this much of the area's own is a step of a fade


def read(paths: Iterable[Optional[str]], region: int) -> Optional[bytes]:
    """The region's palette from the first of the GFF files at PATHS that has it, its 'PAL ' chunk of the region's
    number (Shattered Lands' are all in GPLDATA.GFF, the sequel's each in its RGN file); None when none has."""
    for path in paths:
        try:
            with open(path, "rb") as f:
                data = f.read()
            _, at, size = gff.index_places(data, "PAL ")[region]
        except (OSError, TypeError, KeyError, gff.GffError):
            continue
        if size == SIZE == len(data[at:at + size]):
            return data[at:at + size]
    return None


class AreaPalette:
    """READER's palettes, a region's read once as the party comes into it, and whether the helper has read the
    region's own off the screen since (then the screen's is the one to use: the game cycles some of its colours)."""

    def __init__(self, reader: Callable[[int], Optional[bytes]]):
        self._reader = reader
        self._region: Optional[int] = None
        self._palette: Optional[bytes] = None  # (None: not in the files)
        self._seen = False  # (it has been on the screen since the party came)
        self._faded = False  # (and the last one read was it in a fade)
        self._read = -1  # (how many palettes the helper had read at the last look)

    def ahead(self, region: int, palettes: int, dac: Callable[[], bytes]) -> Optional[bytes]:
        """REGION's own palette while the helper's copy, DAC(), is still another area's or its own in a fade; None once
        it is REGION's, or when the files have none. PALETTES: how many the helper has read, DAC looked at again when it
        changes. The game's cycling only moves colours about, so the same colours in another order are the same palette."""
        if region != self._region:
            self._region, self._palette = region, self._reader(region)
            self._seen, self._faded, self._read = False, False, -1
        if self._palette and palettes != self._read:
            self._read = palettes
            now = dac() if palettes else b""
            self._seen = self._seen or bool(palettes) and colours(now) == colours(self._palette)
            self._faded = sum(now) < FADED * sum(self._palette)
        return self._palette if self._faded or not self._seen else None


def colours(palette: bytes) -> List[bytes]:
    return sorted(palette[i:i + 3] for i in range(0, SIZE, 3))
