"""whoinfront.py SECONDS [--rav]: the running game's draw list read again and again: do two figures on one spot (the same row, column and
height) ever change places in it while they stay there? Prints each pair and how often it did. Also counts the readings with a row out
of order (a walker's entry as it is moved, 1 to 2 ms, never drawn) and the things whose record names another's entry (the same moment).

The list, back to front: a far pointer and a count in the data segment, 8 bytes an entry (x, y, height, flags, thing)."""
import collections, itertools, os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figfilm  # noqa: E402

LISTS = {figfilm.SL: (0x6690, 0x1F72), figfilm.RAV: (0x67B7, 0x264E)}  # (the pointer, the count)
THINGS, EMPTY, IN_LIST = 0x140, 0xFF, 0x10  # (a thing's record: +0 no thing or its flags, +1 its entry's place)


def look(g, ds, kind):
    """The entries and, for each thing in the list, its place there; None when the list changed as it was read."""
    pointer, count = LISTS[kind]
    n, off, seg = struct.unpack('<HHH', g.read(ds + count, 2) + g.read(ds + pointer, 4))
    raw, things = g.read(seg * 16 + off, 8 * n), g.read(ds + kind.things, THINGS * kind.size)
    if raw != g.read(seg * 16 + off, 8 * n) or len(raw) != 8 * n:
        return None
    records = ((i, things[i * kind.size:(i + 1) * kind.size]) for i in range(THINGS))
    return list(struct.iter_unpack('<HHbBH', raw)), {i: struct.unpack_from('<H', r, 1)[0] for i, r in records if r[0] != EMPTY and r[0] & IN_LIST}


def main():
    kind = figfilm.RAV if '--rav' in sys.argv else figfilm.SL
    end = time.time() + float(next(a for a in sys.argv[1:] if a != '--rav'))
    g, ds, _ = figfilm.attach(kind)
    seen, rows, wrong, before, changed = 0, 0, 0, {}, collections.Counter()
    while time.time() < end:
        time.sleep(.015)
        if not (now := look(g, ds, kind)):
            continue
        entries, places = now
        seen += 1
        rows += any(a[1] > b[1] for a, b in itertools.pairwise(entries))
        spots = collections.defaultdict(list)
        for thing, at in sorted(places.items(), key=lambda p: p[1]):
            if at < len(entries) and entries[at][4] == thing:
                spots[entries[at][:3]].append(thing)
            else:
                wrong += 1
        pairs = {(spot, *sorted(two)): two for spot, there in spots.items() for two in itertools.combinations(there, 2)}
        changed.update({pair: int(before.get(pair, two) != two) for pair, two in pairs.items()})
        before = pairs
    print(f'{seen} readings; rows out of order in {rows}, records naming another entry {wrong}; {len(changed)} pairs on one spot, '
          f'which changed places {sum(changed.values())} times')
    for (spot, a, b), times in changed.most_common(12):
        print(f'  things {a} and {b} at {spot}: {times}')


if __name__ == '__main__':
    main()
