"""Item icons drawn for the mod (art/item-icons: Codex's, 2026-12-22, picked by Daaki), one picture for each game:
sl/NAME.chunk in Shattered Lands' colours, wr/NAME.chunk in Wake of the Ravager's.

icons.py gives a Shattered Lands item its sl picture (`drawing`). A party carries the item into the sequel, where
its object shows the wr picture (`sequel_pictures`) rather than the sl one in the nearest colours. The sequel's own
gear that borrowed one of these items' pictures has a picture and an object of its own (ravgear.ART).
"""
from pathlib import Path
from typing import Callable, Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1] / "art" / "item-icons"
FINE_BOW = 2748  # (the Spellarcher's bow's object; its picture the next number, as icons.ICONS' are)
# Shattered Lands' objects (icons.ICONS, icons.SHINE) whose pictures are drawn for the sequel too
SEQUEL: Dict[int, str] = {
    2448: "shadowseeker", 2534: "gythka-plus2", 2570: "linebreaker", 2594: "dunesong", 2676: "emberlash",
    2678: "ironwhirl", 2706: "trikal-plus1", 2708: "trikal-plus2", 2714: "great-sword-plus2",
    2716: "great-sword-plus3", FINE_BOW: "fine-bow"}


def chunk(name: str, game: str = "sl") -> bytes:
    """NAME's picture (a BMP chunk) for GAME, sl or wr (its own colors the sl one's: owncolors)."""
    from . import owncolors
    picture = (ROOT / game / (name + ".chunk")).read_bytes()
    if game == "wr" and (ROOT / "sl" / (name + ".chunk")).exists():
        owncolors.paired(picture, chunk(name))
    return picture


def drawing(name: str) -> Callable[[List], List]:
    """An icons.ICONS maker: NAME's Shattered Lands picture, whatever picture it is given."""
    def make(_rows: List) -> List:
        from . import icons
        return icons.decode(chunk(name))
    return make


def sequel_pictures(chunks: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    """The pictures drawn for the sequel, for those of SEQUEL's items with an object among CHUNKS."""
    from . import ravitems
    owns = ((ravitems.own_object(sl), name) for sl, name in SEQUEL.items())
    return {("BMP ", own): chunk(name, "wr") for own, name in owns if ("BMP ", own) in chunks}
