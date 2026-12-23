"""ravray.py: choose the ray of Prismatic Spray in the running sequel ($WORK/rav.pid), for a test of each one. The d8 that
the helper rolls (DSCLOG2's PR_PICK) comes out as N from then on, in memory only: never save after it.
  python3 ravray.py N     every ray N (1 red, 2 orange, 3 yellow, 4 green, 5 blue, 6 indigo, 7 violet, 8 two rays)
  python3 ravray.py off   the helper's own roll again"""
import argparse, os, struct, sys
import ravtail
from dsloader.__main__ import connect
ROLL = 6  # (the bytes of "mov ax, 8 / call rng": the first three the same in every build)


def main():
    what = sys.argv[1] if len(sys.argv) == 2 else ''
    if what != 'off' and not (what.isdigit() and 1 <= int(what) <= 8):
        sys.exit(__doc__)
    sections, equs, image = ravtail.symbols()
    guest = connect(argparse.Namespace(pid=int(open(ravtail.WORK + '/rav.pid').read()), host_base=None))
    helper = struct.unpack('<H', guest.read(0xF5 * 4 + 2, 2))[0]
    tail = struct.unpack('<H', guest.read(helper * 16 + 1834, 2))[0] * 16
    at = sections['tail']['pr_pick.roll']
    built = image[equs['TAIL_PARAS'] * 16 + at:][:ROLL]
    if built[:4] != b'\xB8\x08\x00\xE8':
        sys.exit("PR_PICK isn't as this tool knows it: " + built.hex())
    now = guest.read(tail + at, ROLL)
    if now != built and now[3:] != b'\x90' * 3:
        sys.exit("the running helper isn't this folder's build")
    guest.write(tail + at, built if what == 'off' else bytes((0xB8, int(what), 0)) + b'\x90' * 3)
    print('the ray:', "the helper's own roll" if what == 'off' else what)


if __name__ == '__main__':
    main()
