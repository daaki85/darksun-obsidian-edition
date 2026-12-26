"""race.py old|new ROUNDS COPY [--sl]: the leader's picture written longer, in the Loader's COPY (OBJEX2.GFF, SEGOBJEX.GFF), as the
game loads it: how many loads left the game with the old, shorter length. "old": the chunk, then its length, as gff.CopyIndex
wrote it before; "new": gff.CopyIndex.write as it is. PTDIR: the playtest folder beside the running build. Stop the dice log first
(it writes the same pictures), and don't save after: the pictures and the game's list of them are left as they fall."""
import os
import random
import struct
import sys
import time

sys.path.insert(0, os.environ["PTDIR"])
import figfilm
from dsloader import gff, ravdress, sprites

sl = "--sl" in sys.argv
how, rounds, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
kind = figfilm.SL if sl else figfilm.RAV
g, ds, gd = figfilm.attach(kind)
if sl:
    table, count_at = (gd.load_seg + sprites.PICTURE_TABLE_SEG) * 16, sprites.PICTURE_COUNT
    slot_at, picture_at = sprites.MAP_SLOT, sprites.MAP_PICTURE
else:
    table, count_at = (gd.load_seg + ravdress.CACHE_SEG) * 16 + ravdress.CACHE_OFF, ravdress.CACHE_COUNT
    slot_at, picture_at = ravdress.THING_SLOT, ravdress.THING_PICTURE


def word(at):
    return struct.unpack("<H", g.read(at, 2))[0]


things = [ds + kind.things + n * kind.size for n in range(4)]
number = word(things[0] + picture_at)
key = ("BMP ", number)
index = gff.CopyIndex(path)
index.refresh()
with open(path, "rb") as f:
    full = gff.read_gff(f.read())[key]
# the short one: without the last six frames, which show the first
frames = struct.unpack_from("<H", full, 4)[0]
cut = struct.unpack_from("<I", full, 6 + 4 * (frames - 6))[0]
short = struct.pack("<I", cut) + full[4:6 + 4 * (frames - 6)] + full[6:10] * 6 + full[6 + 4 * frames:cut]
print("picture", number, "long", len(full), "short", len(short))


def load_again(count=None):
    """The picture forgotten and asked for again, as the dressers do it; COUNT: the list of pictures cut back to that."""
    for n in range(word(ds + count_at)):
        if word(table + 16 * n) == number:
            g.write(table + 16 * n, struct.pack("<H", 0xFFFE))
    if count:
        g.write(ds + count_at, struct.pack("<H", count))
    for thing in things:
        if word(thing + picture_at) == number:
            g.write(thing + slot_at, struct.pack("<H", 0xFFFF))


def loaded():
    """The length the game has the picture with, or None."""
    lengths = [struct.unpack("<I", g.read(table + 16 * n + 2, 4))[0] for n in range(word(ds + count_at)) if word(table + 16 * n) == number]
    return lengths[-1] if lengths else None


def old_write(chunk):
    entry, offset, _ = index.places[key]
    with open(path, "r+b") as f:
        f.seek(offset)
        f.write(chunk)
        f.seek(entry + 4)
        f.write(struct.pack("<I", len(chunk)))
    index.refresh()


count, seen, bad = word(ds + count_at), 0, 0
for _ in range(rounds):
    old_write(short)
    time.sleep(0.05)
    load_again(count)
    time.sleep(0.35)
    load_again(count)
    time.sleep(random.random() * 0.05)
    old_write(full) if how == "old" else index.write({key: full})
    load_again()  # (as the Loader does after a write)
    time.sleep(0.3)
    length = loaded()
    seen += length is not None
    bad += length == len(short)
print(how, "rounds", rounds, "loaded", seen, "left with the old length", bad)
