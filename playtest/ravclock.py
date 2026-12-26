# ravclock.py HOUR | +HOUR: Wake of the Ravager's clock moved to HOUR (0-23) of its present day, in memory (its
# GAME_TIME_PTR 9C0Ch and scale 9C0Ah, ravlog's; gameclock.py is Shattered Lands'). The Loader's night pass
# follows within a second. +HOUR goes forward only, as gameclock.py's. A memory edit: never save after (2026-12-08, the lights' before and after).
import argparse, os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, nighttint, ravlog
ravlog.apply_layout()
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read().split()[0]), host_base=None))
ds = game.find_data_segment(g)
scale = g.read(ds * 16 + game.GAME_TIME_SCALE, 1)[0] or 1
ptr = game.far_pointer(g, ds, game.GAME_TIME_PTR)
t = struct.unpack('<i', g.read(ptr, 4))[0] // scale
day = (t + game.CLOCK_START) // nighttint.DAY
want = day * nighttint.DAY + int(sys.argv[1]) * 3600 - game.CLOCK_START
if want < (t if sys.argv[1].startswith('+') else 0):
    want += nighttint.DAY
g.write(ptr, struct.pack('<i', want * scale))
print('time', t, '->', want)
