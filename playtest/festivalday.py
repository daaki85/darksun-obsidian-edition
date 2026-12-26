# festivalday.py sl|rav KIND: the running game's clock moved on, in memory, to 04:00 or so of the next first day of festival
# KIND (festivals.KINDS: 1 Highest Sun, 2 Dessalia, 3 Lowest Sun, 4 Assalia, 5 Zenalia), and the number the Loader
# should then keep for it. A dice log must be running to set that number: start.sh's in Shattered Lands, `ravdice.py
# SECONDS` in the sequel. A memory edit: never save after.
import argparse, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import festivals, game, ravlog
rav, kind = sys.argv[1] == 'rav', int(sys.argv[2])
if kind not in festivals.KINDS.values():
    sys.exit('KIND is 1 to 5')
if rav:
    ravlog.apply_layout()
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
pid = int(open(os.path.join(WORK, 'rav.pid' if rav else 'dsun.pid')).read().split()[0])
g = connect(argparse.Namespace(pid=pid, host_base=None))
ds = game.find_data_segment(g)
scale = g.read(ds * 16 + game.GAME_TIME_SCALE, 1)[0] or 1
clock = game.far_pointer(g, ds, game.GAME_TIME_PTR)
now = then = struct.unpack('<i', g.read(clock, 4))[0] // scale
while festivals.value(then, rav) % festivals.LATER != kind:
    then += 3600
then += 4 * 3600
g.write(clock, struct.pack('<i', then * scale))
print('time', now, '->', then, 'number', festivals.value(then, rav))
