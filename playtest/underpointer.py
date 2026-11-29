# underpointer.py X Y: which map things a click at game pixel X,Y (320x200) would find, by the box
# test of the game's finder (DSUN.EXE 28852h: the draw list, far pointer DS:6690h, walked from its
# last entry; each thing's picture box: left +3, top +5 less the signed byte +0Dh, width +12h,
# height +13h of its record at DS:6694h + 32 x thing, all less the camera DS:1178h). The first line
# printed is the one the click gets, unless (look and walk modes: DS:1F82h set and the mode, DS:11B8h,
# not 3) the picture's pixel there is see-through, when the finder goes on to the next. Each line:
# thing, map x, y, object (+1Ah), box. Read-only (logs/2026-11-29-recompiled-sewers.md).
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__)); px, py = int(sys.argv[1]), int(sys.argv[2])
sys.argv = sys.argv[:1]; exec(open(os.path.join(HERE, 'live.py')).read())
D = ds * 16
cx, cy = struct.unpack('<hh', g.read(D + 0x1178, 4))
off, seg = struct.unpack('<HH', g.read(D + 0x6690, 4)); n = struct.unpack('<H', g.read(D + 0x57C8, 2))[0]
lo, hi = struct.unpack('<h', g.read(D + 0x574A, 2))[0], struct.unpack('<h', g.read(D + 0x5746, 2))[0]
print('camera', (cx, cy), 'pointer mode', struct.unpack('<H', g.read(D + 0x11B8, 2))[0])
d = g.read(seg * 16 + off, n * 8)
for i in range(n - 1, -1, -1):
    ex, ey, fl, t = struct.unpack_from('<hhhh', d, i * 8)
    if t < 0 or not (lo <= ex <= hi): continue
    r = g.read(D + 0x6694 + t * 32, 32)
    if not r[0] & 0x10 or struct.unpack_from('<H', r, 0xF)[0] == 0xFFFF: continue
    w, h, rise = struct.unpack_from('<b', r, 0x12)[0], struct.unpack_from('<b', r, 0x13)[0], struct.unpack_from('<b', r, 0xD)[0]
    mx, my = struct.unpack_from('<hh', r, 3); x, y = mx - cx, my - cy - rise
    if x <= px <= x + w and y <= py <= y + h:
        print(f'thing {t:3d} at {mx},{my} object {struct.unpack_from("<H", r, 0x1A)[0]} box {x},{y} {w}x{h}')
