# ravwhere.py COLUMN ROW [SQUARES]: everything on Wake of the Ravager's map now ($WORK/rav.pid) within SQUARES (default 4) of a map
# square: its place in the game's list, the top left of its picture (x, y), the square of its feet, and its object number. For
# who has come or gone without walking there, as at nightfall (logs/2026-12-25-merchant-talks-wake.md). The list is the
# records of 25h bytes from DS:67BBh, 0-3 the party.
import argparse, os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
RECORDS, SIZE = 0x67BB, 0x25
col, row, near = (int(v) for v in (sys.argv[1:] + ['4'])[:3])
pid = int(open(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')).read().split()[0])
g = connect(argparse.Namespace(pid=pid, host_base=None))
data = g.read(game.find_data_segment(g) * 16 + RECORDS, SIZE * game.MAP_THING_COUNT)
for n in range(game.MAP_THING_COUNT):
    record = data[n * SIZE:(n + 1) * SIZE]
    x, y = struct.unpack_from('<HH', record, 3)
    feet_x, feet_y = struct.unpack_from('<HH', record, 0xA)
    obj, = struct.unpack_from('<h', record, 0x1B)
    if obj != -1 and abs(feet_x // 16 - col) <= near and abs(feet_y // 16 - row) <= near:
        print(f'thing {n:3d} at {x}, {y}, feet on {feet_x // 16}, {feet_y // 16}, object {obj}')
