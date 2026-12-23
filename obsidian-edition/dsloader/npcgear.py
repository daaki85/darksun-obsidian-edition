"""NPC equipment from the three-pose studies in #1117. Never edit a shared picture.

npcgear.zip stores edits relative to the original frame's top left. Each
frame has a word count then (signed x, signed y, palette index) triples.
255 clears a pixel. The index pins the reviewed banks and scripts by digest.
Wake's inputs are the mod's redraws. Use the first reviewed outfit whose
required item types are present, in order of preference for that actor.
"""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import struct
import zipfile

from . import art, dataitems, npcloadouts, ravfigures, sprites

DATA = Path(__file__).with_name("npcgear.zip")
UNARMED = Path(__file__).with_name("npcunarmed.zip")  # (the same edits, for the figures the game itself draws armed)
# The studies were drawn in the arena's palette and Tyr's. These numbers of theirs are set by each
# area for itself: a brown haft there was pink, orange or white elsewhere, and in the sequel a black
# outline magenta. Each goes to the nearest colour no area changes.
SL_STEADY = {91: 128, 93: 134, 103: 143, 104: 185}
# (72 to 78 are ravfigures.OLIVE: Magnolia's trousers, in her redraw too.)
WAKE_STEADY = {32: 233, 40: 198, 43: 221, 55: 254, 58: 214, 60: 218, 62: 222, 83: 254, 88: 254, 90: 254,
               **ravfigures.OLIVE}


def _bank(bank, edits, steady):
    frames, offsets = [], []
    for i in range(struct.unpack_from("<H", bank, 4)[0]):
        width, height, rows = art.decode_frame(bank, i)
        count, = struct.unpack("<H", edits.read(2))
        data = edits.read(count * 3)
        if len(data) != count * 3:
            raise ValueError(f"Incomplete NPC artwork edits for frame {i}")
        points = list(struct.iter_unpack("<bbB", data))
        left = max((max(-x, x + 1 - width) for x, y, c in points), default=0)
        top = max((max(0, -y) for x, y, c in points), default=0)
        bottom = max((max(0, y + 1 - height) for x, y, c in points), default=0)
        left = max(0, left)
        offsets.append((left, top))
        # Equal side margins preserve the horizontal origin on mirrored steps.
        blank = [None] * (width + 2 * left)
        frame = [blank[:] for _ in range(top)]
        frame.extend([None] * left + [steady.get(c, c) for c in row] + [None] * left for row in rows)
        frame.extend(blank[:] for _ in range(bottom))
        for x, y, colour in points:
            frame[y + top][x + left] = None if colour == 255 else steady.get(colour, colour)
        frames.append(frame)
    return sprites.encode_frames(frames), offsets


def _picture(chunks, archive, tag, spec, wake):
    source, target = spec["source"], spec["picture"]

    def banks(number):
        result = [("BMP ", number)]
        if len(spec["hashes"]) == 3:
            result.append(("CBMP", number) if wake else ("BMP ", number + 1))
        return result

    keys = banks(source) + [("SCMD", spec["script"])]
    if any(key in chunks for key in banks(target) + [("SCMD", target)]):
        return {}
    if any(hashlib.sha256(chunks.get(key, b"")).hexdigest() != expected
           for key, expected in zip(keys, spec["hashes"])):
        return {}
    made, offsets = {}, []
    with archive.open(tag) as edits:
        for old, new in zip(banks(source), banks(target)):
            made[new], shifts = _bank(chunks[old], edits, WAKE_STEADY if wake else SL_STEADY)
            offsets.append(shifts)
        if edits.read(1):
            return {}
    # Preserve slots, timing, movement, flags and frame order. Some shared
    # scripts name optional poses absent from a particular figure.
    script = bytearray(chunks[keys[-1]])
    for pos in range(72, len(script), 8):
        bank = int(bool(script[pos + 2] & 32))
        index = script[pos]
        if bank < len(offsets) and index < len(offsets[bank]):
            dx, dy = offsets[bank][index]
            script[pos + 5] += dx
            script[pos + 6] += dy
    made["SCMD", target] = bytes(script)
    return made


def _types(pack):
    """How many of each item type a creature's record (RDFF) carries."""
    return Counter(struct.unpack_from("<H", r.data, 10)[0] for r in dataitems.records(pack)[0] if r.kind == 1)


def object_chunks(chunks, *, wake=False, only=None):
    """Build complete private pictures before redirecting any actor to them (ONLY: one actor's object,
    who just gave something up: only a figure that names what it needs can still be his)."""
    out = {}
    try:
        with zipfile.ZipFile(DATA) as archive:
            index = json.loads(archive.read("index.json"))["wake" if wake else "sl"]
            actors = npcloadouts.WAKE if wake else npcloadouts.SL
            for obj, choices in actors.items():
                if only is not None and obj != only:
                    continue
                record = chunks.get(("OJFF", obj), b"")
                pack = chunks.get(("RDFF", obj))
                if len(record) != 16 or not pack:
                    continue
                picture, script = struct.unpack_from("<HH", record, 12)
                items = _types(pack)
                tag = next((t for t, required in choices
                            if (required or only is None) and not Counter(required) - items), None)
                if tag is None:
                    continue
                spec = index["variants"][tag]
                if picture != spec["source"] or (not wake and script != spec["script"]):
                    continue
                target = spec["picture"]
                if ("BMP ", target) not in out:
                    made = _picture(chunks, archive, tag, spec, wake)
                    if not made:
                        continue
                    out.update(made)
                # In Wake the script number follows the picture implicitly.
                out["OJFF", obj] = record[:12] + struct.pack("<HH", target, script if wake else target)
    except (OSError, EOFError, ValueError, KeyError, IndexError, struct.error, zipfile.BadZipFile):
        return {}
    return out


@lru_cache(maxsize=None)
def pictures_of(source):
    """Shattered Lands' picture SOURCE and those drawn here from it: an actor drawn as it may have either."""
    with zipfile.ZipFile(DATA) as archive:
        variants = json.loads(archive.read("index.json"))["sl"]["variants"]
    return frozenset([source, *(spec["picture"] for spec in variants.values() if spec["source"] == source)])


def stock_figure(obj, record, pack=b""):
    """Shattered Lands' actor OBJ's OJFF RECORD with the game's own figure again, if the one it has is a figure
    drawn here for the gear it carried: a new area gave that gear to someone else (areastory.world_gift). PACK, what
    is left, keeps the figure when what it was drawn for is still there."""
    with zipfile.ZipFile(DATA) as archive:
        variants = json.loads(archive.read("index.json"))["sl"]["variants"]
    left = _types(pack) if pack else Counter()
    for tag, required in npcloadouts.SL.get(obj, ()):
        spec = variants[tag]
        if len(record) == 16 and struct.unpack_from("<H", record, 12)[0] == spec["picture"]:
            if pack and required and not Counter(required) - left:
                return record
            return record[:12] + struct.pack("<HH", spec["source"], spec["script"])
    return record


def unarmed(objects, source, allocate):
    """Shattered Lands' picture SOURCE with nothing in its hands, for a person a new area gives nothing to fight with,
    or None where it is left as it is. Three of the game's own are drawn with a blade (Pehtucl's, Kurzak's and the robed
    man's), taken out of every pose here. ALLOCATE gives the copy its number: {chunk: data}, its number."""
    with zipfile.ZipFile(UNARMED) as archive:
        spec = json.loads(archive.read("index.json")).get(str(source))
        if spec is None:
            return None
        spec["picture"] = allocate()
        made = _picture(objects, archive, str(source), spec, False)
    return (made, spec["picture"]) if made else None
