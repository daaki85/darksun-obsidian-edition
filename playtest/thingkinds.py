# thingkinds.py [--rav] [X Y RADIUS]: the map's things drawn like figures (their draw entry's flag 4) with their kind
# in the game's things table (3 bytes a thing: kind, index; SL 3972h:0C36h, the sequel's 3F49h:0C33h): 1 an object
# (a door's leaf or post, a chest, a fire), 2 a creature, 0 a scenery figure (the pens' gladiators), 5 the sequel's
# Reyhan. With X Y RADIUS only those whose feet are within RADIUS map units of X, Y. Prints each thing's number,
# object, kind, feet and the feet's place in its square (a door's pieces stand where squares meet, as a creature
# can: the formation's marks count every kind but 1). --rav: Wake of the Ravager (rav.pid); else the newest dosbox.
import sys, os, struct, argparse, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
rav = '--rav' in sys.argv; a = [int(v) for v in sys.argv[1:] if v != '--rav']
if rav:
    pid = int(open(os.path.join(WORK, 'rav.pid')).read())
    THINGS, STRIDE, COUNT, X, DRAW, OBJ, KGAP, KOFF = 0x67BB, 0x25, 0x141, 0x0A, 0x67B7, None, 0x47E0 - 0x3F49, 0xC33
else:
    pid = int(subprocess.run(['pgrep', '-xn', 'dosbox'], capture_output=True, text=True).stdout)
    THINGS, STRIDE, COUNT, X, DRAW, OBJ, KGAP, KOFF = 0x6694, 32, 0x140, 9, 0x6690, 0x1A, 0x4356 - 0x3972, 0xC36
g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
recs = g.read(ds * 16 + THINGS, STRIDE * COUNT)
off, seg = struct.unpack('<HH', g.read(ds * 16 + DRAW, 4))
kinds = g.read((ds - KGAP) * 16 + KOFF, COUNT * 3)
for i in range(COUNT):
    r = recs[i * STRIDE:(i + 1) * STRIDE]; e = struct.unpack_from('<H', r, 1)[0]
    if e == 0xFFFF or not g.read(seg * 16 + off + e * 8 + 5, 1)[0] & 4:
        continue
    x, y = struct.unpack_from('<HH', r, X)
    if len(a) == 3 and (abs(x - a[0]) > a[2] or abs(y - a[1]) > a[2]):
        continue
    kind, index = struct.unpack_from('<Bh', kinds, i * 3)
    obj = struct.unpack_from('<h', r, OBJ)[0] if OBJ else '-'
    print(f'thing {i} object {obj} kind {kind} ({index}) feet ({x}, {y}) in its square ({x % 16}, {y % 16})')
