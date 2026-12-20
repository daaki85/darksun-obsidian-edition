# Survey: map things with a light profile picture: loaded slot? on the draw list? in the drawn window?
import os, sys, struct
PT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path.insert(0, PT)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
exec(open(os.path.join(PT, 'live.py')).read())
from dsloader import worldlights, npclights, game as G
L = npclights.SL_THING
off, seg = struct.unpack('<HH', g.read(ds * 16 + 0x6690, 4))
n = struct.unpack('<H', g.read(ds * 16 + 0x1F72, 2))[0]
raw = g.read(seg * 16 + off, 8 * n) if n else b''
ents = [struct.unpack('<hhBBH', raw[i*8:i*8+8]) for i in range(n)]
listed = {e[4]: i for i, e in enumerate(ents)}
w0, w1 = struct.unpack('<HH', g.read(ds * 16 + 0x57C8, 4))
cx, cy = struct.unpack('<hh', g.read(ds * 16 + CAMERA, 4))
data = g.read(ds*16 + L.things, G.MAP_THING_COUNT * L.size)
print(f'camera {cx},{cy} list {n} window {w1}..{w0}')
rows = 0
for t in range(G.MAP_THING_COUNT):
    at = t * L.size
    pic, = struct.unpack_from('<H', data, at + L.picture)
    slot, = struct.unpack_from('<H', data, at + L.slot)
    if pic not in worldlights.SL:
        continue
    x, y = struct.unpack_from('<hh', data, at + L.feet)
    i = listed.get(t)
    print(f'thing {t} pic {pic} frame {data[at+0x11]} slot {slot:04X} feet {x},{y} screen {x-cx},{y-cy} '
          f'list {"-" if i is None else i} {"DRAWN" if i is not None and w1 <= i < w0 else ""}'
          f'{"  <-- LOADED, OFF LIST" if slot != 0xffff and i is None else ""}')
    rows += 1
print('rows', rows)
