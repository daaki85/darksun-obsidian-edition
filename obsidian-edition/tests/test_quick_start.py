"""The parts of a first start that were made quicker give what a plain reading of their rules gives (2026-12-27)."""
import random
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dsloader import areatiles, icons, idlewhole, wotrart


def packed(pixels):
    """icons._pack, a pixel at a time."""
    out, literal, i = bytearray(), [], 0

    def flush():
        for k in range(0, len(literal), 128):
            out.extend([(len(literal[k:k + 128]) - 1) << 1, *literal[k:k + 128]])
        literal.clear()
    while i < len(pixels):
        j = i
        while j < len(pixels) and pixels[j] == pixels[i] and j - i < 128:
            j += 1
        if j - i >= 3:
            flush()
            out.extend([((j - i - 1) << 1) | 1, pixels[i]])
        else:
            literal.extend(pixels[i:j])
        i = j
    flush()
    return bytes(out)


def folded(squares, apart, room):
    """areatiles.fold's choices, every pair looked at again for each join."""
    stands = {n: [n] for n in squares}
    while len(stands) > room:
        _, _, gone, kept = min((sum(squares[n] * apart[n, b] ** 2 for n in stands[a]), sum(squares[n] for n in stands[a]), a, b)
                               for a in stands for b in stands if a != b)
        stands[kept] += stands.pop(gone)
    return {n: kept for kept, group in stands.items() for n in group if n != kept}


class SameAsPlain(unittest.TestCase):
    def setUp(self):
        self.random = random.Random(1227)

    def test_pack(self):
        r = self.random
        for _ in range(2000):
            pixels = []
            for _ in range(r.randint(0, 10)):
                pixels += [r.choice([0, 10, 13, 255, r.randrange(256)])] * r.choice([1, 1, 2, 3, 4, 127, 128, 129, 130, 131, 260])
            self.assertEqual(icons._pack(pixels), packed(pixels))

    def test_one_part(self):
        r, ones = self.random, 0
        for _ in range(4000):
            wide, high, full = r.randint(1, 8), r.randint(1, 8), r.choice([.1, .3, .6, .9])
            frame = [[(x, y, 1) if r.random() < full else None for x in range(wide)] for y in range(high)]
            parts = idlewhole.parts({dot[:2] for row in frame for dot in row if dot})
            ones += len(parts) == 1
            self.assertEqual(idlewhole.in_one(frame), len(parts) < 2, frame)
        self.assertGreater(ones, 1000)

    def test_fold(self):
        r = self.random
        for _ in range(400):
            names = r.sample(range(1, 256), r.randint(1, 12))
            room, most = r.randint(1, len(names)), r.choice([2, 20])
            apart = {}
            for a in names:
                for b in names:
                    if a < b:
                        apart[a, b] = apart[b, a] = r.randint(0, most)
            squares = {n: r.randint(1, 4) for n in names}
            region = {"ground": bytes([0, *(n for n in names for _ in range(squares[n]))])}
            with mock.patch.object(areatiles, "differences", lambda *_: apart):
                self.assertEqual(areatiles.fold(region, "ground", None, room), folded(squares, apart, room))

    def test_codes(self):
        data = self.random.randbytes(400)
        whole = "".join(format(byte, "08b") for byte in data)
        for bits in range(1, 9):
            self.assertEqual(list(wotrart._codes(data, bits)),
                             [int(whole[k:k + bits], 2) for k in range(0, len(whole) - bits + 1, bits)])


if __name__ == "__main__":
    unittest.main()
