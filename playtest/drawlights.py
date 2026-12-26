# drawlights.py [--watch SECONDS]: which map lights the Loader counts (worldlights.profiles) against the game's
# draw list, in either game (issue 1162: a fixture the helpers don't draw must not light a target for NIGHT_HIT).
# Prints the camera, the draw list's size and span, and for every map thing whose picture is a world light
# (worldlights.SL / RAV) or that has a profile: its picture, cache slot, map and screen place, whether the
# draw list holds it, and its byte in the helper's WORLD_PROFILES. "--watch N" prints a line whenever the
# set of lights off the draw list or the draw list's count changes, for N seconds (walk or pan meanwhile).
# Read only.
import os, sys, struct, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paths import REPO, WORK
sys.path.insert(0, os.path.join(REPO, 'obsidian-edition'))
from hostbase import connect
from dsloader.process import find_dosbox_processes
from dsloader import game, ravlog, worldlights, npclights, nighttint

_pids = [os.path.join(WORK, n) for n in ('dsun.pid', 'rav.pid')]
_live = [int(open(f).read().split()[0]) for f in _pids
         if os.path.exists(f) and os.path.exists('/proc/%s' % open(f).read().split()[0])]
g = connect(_live[0] if _live else max(p for p, _ in find_dosbox_processes()))
mem = g.read(0, 0x110000)
hdr = next(i for i in range(0, len(mem), 16) if mem[i:i + 8] in (b'DSCLOGvf', b'DSCLOGR1'))
rav = mem[hdr:hdr + 8] == b'DSCLOGR1'
ds = game.find_data_segment(g)
gd = (ravlog.RavGameData if rav else game.GameData)(g, ds, 0)
layout = npclights.RAV_THING if rav else npclights.SL_THING
DRAW_LIST, DRAW_COUNT, CAMERA = (0x67B7, 0x264E, 0x1408) if rav else (0x6690, 0x1F72, 0x1178)
rules = worldlights.RAV if rav else worldlights.SL
tail = struct.unpack('<H', g.read(hdr + 1834, 2))[0] * 16
world_at = tail + struct.unpack('<H', g.read(hdr + (2138 if rav else 1901), 2))[0] + nighttint.LIGHT_BYTES


def snapshot():
    base = ds * 16
    count = struct.unpack('<H', g.read(base + DRAW_COUNT, 2))[0]
    raw = g.read(game.far_pointer(g, ds, DRAW_LIST), 8 * count) if count else b''
    listed = {}
    for i in range(len(raw) // 8):
        x, y, _, _, thing = struct.unpack_from('<hhBBH', raw, i * 8)
        listed.setdefault(thing, (x, y))
    things = g.read(base + layout.things, worldlights.COUNT * layout.size)
    helper = g.read(world_at + 5, 640) if g.read(world_at, 4) == b'WLD1' else bytes(640)
    loader = worldlights.profiles(gd, rav)
    cam = struct.unpack('<hh', g.read(base + CAMERA, 4))
    rows = []
    for t in range(worldlights.COUNT):
        at = t * layout.size
        picture, = struct.unpack_from('<H', things, at + layout.picture)
        slot, = struct.unpack_from('<H', things, at + layout.slot)
        if picture not in rules and not (helper[2 * t] & 0x7F) and not (loader[2 * t] & 0x7F):
            continue
        fx, fy = struct.unpack_from('<hh', things, at + layout.feet)
        rows.append((t, picture, slot, fx, fy, t in listed, helper[2 * t], loader[2 * t]))
    ys = [y for _, y in listed.values()]
    return count, cam, (min(ys), max(ys)) if ys else None, rows


def show():
    count, cam, span, rows = snapshot()
    print(f"{'Ravager' if rav else 'Shattered Lands'} region {gd.region()} camera {cam} draw list {count} entries, "
          f"y {span}; hour {gd.hour() if hasattr(gd, 'hour') else '?'}")
    print(' thing picture slot  feet        screen      listed helper loader')
    for t, p, s, x, y, l, h, lo in rows:
        print(f' {t:5} {p:7} {s:04X}  {x:5},{y:<5} {x - cam[0]:5},{y - cam[1]:<5} {"yes" if l else "NO ":6} '
              f'{h:02X}     {lo:02X}')
    off = [r for r in rows if not r[5] and (r[6] & 0x7F or r[7] & 0x7F)]
    print('lights with a profile but off the draw list:', [r[0] for r in off] or 'none')


if sys.argv[1:2] == ['--watch']:
    end, last = time.time() + float(sys.argv[2]), None
    while time.time() < end:
        count, cam, span, rows = snapshot()
        key = (count, tuple(r[0] for r in rows if not r[5]), tuple(r[0] for r in rows if r[6] & 0x7F),
               tuple(r[0] for r in rows if r[2] == 0xFFFF))
        if key != last:
            print(time.strftime('%H:%M:%S'), 'camera', cam, 'count', count, 'unlisted', key[1], 'helper lit', key[2],
                  'slot FFFF', key[3], flush=True)
            last = key
        time.sleep(0.5)
else:
    show()
