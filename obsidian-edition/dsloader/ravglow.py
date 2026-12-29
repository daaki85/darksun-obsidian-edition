"""Magic items glowing alike in both games (the user's ask, 2026-11-29: every magic item of Wake of the Ravager
shining as Shattered Lands' do, and an item both games have shining in the same colour in each).

After ravshine's and ravicons' steps, in the Loader's copy of OBJEX.GFF:

- MATCHED: the sequel's objects Shattered Lands' magic items cross into (ITEMS.BIN's pairs as the transfer
  gave them up to 2.21.7: ravtransfer.loader_pairs) shine in the colour the Shattered Lands item does (ravshine.COLOUR:
  the sequel's two blues are one), their cycled pixels moved to that colour's run at the same place along it
  (ravshine.rerun), and given a shine (ravicons.shine) if they have fewer than SHINE_LEAST. Most are the
  sequel's own items too (its Mace +2, Gythka +3, Dragonsbane, Chatchka +1, the magic arrows, Sling +2,
  rings, gloves and the cloak SL's Living Cloak becomes), so the same item glows alike wherever it is found.
- WEAK: every other magic item of the sequel (a plus or a power) whose picture has a cycled pixel or two but
  fewer than SHINE_LEAST, a glint too small to see, is given a shine in its own run, as icons.SHINE does for
  Shattered Lands' own (the Cahulaks +3, Bloodletter, the Helm of Domination, Promere's Armor...).

A picture is changed only when every object showing it is magic (none of the game's is shared with a plain
item), in place, so saved games glow too. What Shattered Lands' items the transfer makes objects of (the
sequel lacks them) keep their shine by ravitems.picture. What still has none after that (one-use scrolls, fruit, a
potion) stillshine gives one; doors and scenery are left as the game has them. Nothing from either game is in the repository: read from the
player's own files.
"""

import collections
import struct
from typing import Dict, Iterable, Optional, Tuple

from . import dataitems, gff, icons, ravicons, ravshine, stillshine
from .files import opened

SKIP = "shine_match"
TYPES_LEFT = frozenset((9, 41, 50))  # (the sequel's potions, fruit and like things; doors; scenery)
SHINE_LEAST = ravicons.SHINE_LEAST


def _records(objects: gff.Chunks) -> Dict[int, bytes]:
    out = {}
    for (kind, n), data in objects.items():
        if kind != "RDFF":
            continue
        try:
            recs, _ = dataitems.records(data)
        except (ValueError, struct.error):
            continue
        if recs and recs[0].kind == dataitems.ITEM and len(recs[0].data) > 0x16:
            out[n] = recs[0].data
    return out


def _users(objects: gff.Chunks) -> Dict[int, list]:
    out: Dict[int, list] = collections.defaultdict(list)
    for (kind, n), rec in objects.items():
        if kind == "OJFF" and len(rec) >= icons.OJFF_ICON + 2:
            out[struct.unpack_from("<H", rec, icons.OJFF_ICON)[0]].append(n)
    return out


def matched(rows, run: Tuple[int, ...], palette):
    """A sequel picture's ROWS shining in RUN's colour: its cycled pixels moved to RUN if they are of another
    colour, and a shine given if fewer than SHINE_LEAST."""
    own = ravshine.run_of(rows)
    if own is None or ravshine.COLOUR[own] != ravshine.COLOUR[run]:
        return ravicons.shine(ravshine.rerun(rows, run), run, palette)
    return ravicons.shine(rows, own, palette)  # (the same colour: its own blue kept)


def chunks(objects: gff.Chunks, palette, sl_runs: Optional[Dict[int, Iterable[Tuple[int, ...]]]] = None) -> gff.Chunks:
    """The BMP chunks to change in OBJECTS (the copy's, the steps before this one's in it), PALETTE the
    sequel's: SL_RUNS (each sequel object a Shattered Lands magic item crosses into, the runs those items
    shine in: from_files) MATCHED, the rest WEAK."""
    from . import sequelicons
    from .ravitems import sequel_magic
    records = _records(objects)
    magic = {n for n, r in records.items() if sequel_magic(r)
             and struct.unpack_from("<H", r, 0x0A)[0] not in TYPES_LEFT}
    users = _users(objects)
    out: gff.Chunks = {}
    done = set()

    def picture(obj):
        icon = ravshine.icon_of(objects, obj)
        if icon is None or not set(users[icon]) <= magic:
            return None  # (no picture, or one a plain item shows too)
        return icon

    wanted: Dict[int, list] = collections.defaultdict(list)
    for obj, runs in (sl_runs or {}).items():
        icon = picture(obj) if obj in magic else None
        if icon is not None:
            wanted[icon] += runs
    for icon, runs in sorted(wanted.items()):
        if len({ravshine.COLOUR[r] for r in runs}) != 1:
            continue  # (Shattered Lands items of two colours in one picture: left as it is)
        run = runs[0]
        done.add(icon)  # (seen to, even one that can't be read: not tried again below)
        rows = _decoded(objects, icon)
        if rows is None:
            continue
        new = matched(rows, run, palette)
        if new != rows:
            out[("BMP ", icon)] = icons.encode(new)
    for obj in sorted(magic):
        icon = picture(obj)
        if icon is None or icon in done:
            continue
        done.add(icon)
        rows = _decoded(objects, icon)
        if rows is not None and 0 < ravshine.cycled(rows) < SHINE_LEAST:
            out[("BMP ", icon)] = icons.encode(ravicons.shine(rows, ravshine.run_of(rows), palette))
    out.update(stillshine.chunks({**objects, **out}, palette, True))
    return out


def _decoded(objects: gff.Chunks, icon: int):
    """Picture ICON's rows; None if it can't be read (left as it is: the others still matched, #1145)."""
    from . import sequelicons
    try:
        return sequelicons.decode(objects[("BMP ", icon)])
    except (KeyError, ValueError, IndexError, StopIteration, struct.error):
        return None


def sl_runs(sl_objects: gff.Chunks, pairs: Dict[int, int]) -> Dict[int, list]:
    """Each sequel object of PAIRS (Shattered Lands object -> the sequel's), the sequel runs of the colours its
    Shattered Lands magic items shine in (SL_OBJECTS: SEGOBJEX.GFF's with the Loader's own, icons.new_chunks);
    an item lying still in Shattered Lands left out."""
    from .ravitems import _first_record, sl_magic
    out: Dict[int, list] = collections.defaultdict(list)
    for sl, w in sorted(pairs.items()):
        rec, icon = _first_record(sl_objects, sl), ravshine.icon_of(sl_objects, sl)
        if rec is None or icon is None or not sl_magic(rec):
            continue
        bmp = sl_objects[("BMP ", icon)]
        run = ravshine.sl_run(icons.decode(bmp)) if bmp else None
        if run is not None:
            out[w].append(run)
    return dict(out)


def from_files(objects: gff.Chunks, sl_dir: Optional[str], sequel_dir: str) -> gff.Chunks:
    """chunks() from the sequel in SEQUEL_DIR (its RESOURCE.GFF's palette, ITEMS.BIN) and the Shattered Lands
    in SL_DIR (None: WEAK alone)."""
    from . import art, itemtables, ravager, ravtransfer
    from .ravtransfer import game_file as _gf  # (each file's name in any case, as ravgear's: Codex's #886)

    def read(path):
        with opened(path) as f:
            return gff.read_gff(f.read())
    palette = art.palette_colours(read(_gf(sequel_dir, ravager.RESOURCE_FILE))[("PAL ", 1000)])
    if not sl_dir:
        return chunks(objects, palette)
    sl_objects = read(_gf(sl_dir, icons.OBJECTS_FILE))
    sl_objects.update(icons.new_chunks(sl_objects))
    gpl = read(_gf(sl_dir, "GPLDATA.GFF"))
    sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
    with opened(_gf(sequel_dir, "ITEMS.BIN")) as f:
        counterparts = ravtransfer.counterparts(f.read())
    sequel = ravtransfer.Sequel(counterparts, objects)
    table = ravager.mod_types_table(ravager.materialled_table(objects[ravager.TYPES_CHUNK]))
    # (with the named items' and the fruit's pairs, which the transfer no longer gives: the sequel's objects for them
    # keep the shine they had, for a party taken across before 2026-12-24)
    pairs, _ = ravtransfer.loader_pairs(sequel, sl_objects, sl_table, table, ravtransfer.PICTURE_DROPS)
    return chunks(objects, palette, sl_runs(sl_objects, pairs))
