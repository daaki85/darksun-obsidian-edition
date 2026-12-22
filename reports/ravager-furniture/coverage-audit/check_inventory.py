"""Reconcile the two furniture lists against a local copy of stock Ravager game files."""

import argparse
import csv
import struct
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "obsidian-edition"))
from dsloader import gff, ravfigures


def records(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def placements(directory):
    objects = gff.read_gff((directory / "OBJEX.GFF").read_bytes())
    result = Counter()
    for path in sorted(directory.glob("RGN*.GFF")):
        region = path.stem[3:]
        chunks = gff.read_gff(path.read_bytes())
        chunks.update(ravfigures.region_chunks(path.name, chunks))
        for x, y, height, flags, obj in struct.iter_unpack("<HHBBh", chunks["ETAB", int(region, 16)]):
            obj = abs(obj)
            picture = struct.unpack_from("<H", objects["OJFF", obj], 12)[0]
            if ("BMP ", picture) not in objects:
                raise ValueError(f"Missing picture {picture} for object {obj}")
            result[(region, x, y, height, flags, obj, picture)] += 1
    return result


def check(directory):
    actual = placements(directory)
    inventory = records(HERE.parent / "inventory.csv")
    original_ids = {int(row["Picture"]) for row in inventory}
    expected = Counter()
    for row in inventory:
        for cell in row["Region:placement count"].split():
            region, count = cell.split(":")
            expected[(region, int(row["Picture"]))] = int(count)
    original = Counter()
    for (region, *_, picture), count in actual.items():
        if picture in original_ids:
            original[(region, picture)] += count
    if original != expected:
        raise ValueError(f"Original inventory differences: missing {expected-original}, extra {original-expected}")

    supplemental = Counter()
    for row in records(HERE / "additional-placements.csv"):
        fields = ("map_x", "map_y", "elevation", "flags", "object", "stock_picture")
        supplemental[(row["region"], *(int(row[field]) for field in fields))] += 1
    added_ids = {key[-1] for key in supplemental}
    if original_ids & added_ids:
        raise ValueError("The two lists overlap")
    found = Counter({key: count for key, count in actual.items() if key[-1] in added_ids})
    if supplemental != found:
        raise ValueError(f"Supplement differences: missing {found-supplemental}, extra {supplemental-found}")
    print(f"{sum(actual.values())} placements across {len({key[0] for key in actual})} regions")
    print(f"Original inventory: {len(original_ids)} pictures, {sum(original.values())} placements")
    print(f"Supplement: {len(added_ids)} pictures, {sum(found.values())} placements")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_directory", type=Path, help="directory containing stock OBJEX.GFF and RGN*.GFF")
    check(parser.parse_args().game_directory)
