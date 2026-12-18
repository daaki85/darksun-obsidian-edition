# clockset.py [SECONDS] [--sequel] [--pid PID]: the game's clock (game seconds from 08:00 of the game's first day: 15 Macro, or 15
# Octavus in the sequel) read, and
# with SECONDS written, in memory (GAME_TIME_PTR and its scale; --sequel lays out Wake of the Ravager's, as
# ravclock.py). The program's pid is $WORK/dsun.pid unless --pid names one. For a birthday in the dice log: write
# the birthday's clock less a few minutes (a long jump: no birthday), wait 2 s, then a minute after it (a steady
# look across it): the log gives the line (logs/2026-12-16-tyrian-birthdays.md). A memory edit: never save after.
import argparse, os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
p = argparse.ArgumentParser(); p.add_argument('seconds', nargs='?', type=int); p.add_argument('--sequel', action='store_true')
p.add_argument('--pid', type=int); a = p.parse_args()
if a.sequel:
    from dsloader import ravlog
    ravlog.apply_layout()
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
pid = a.pid or int(open(os.path.join(WORK, 'dsun.pid')).read().split()[0])
g = connect(argparse.Namespace(pid=pid, host_base=None))
ds = game.find_data_segment(g)
scale = g.read(ds * 16 + game.GAME_TIME_SCALE, 1)[0] or 1
ptr = game.far_pointer(g, ds, game.GAME_TIME_PTR)
t = struct.unpack('<i', g.read(ptr, 4))[0] // scale
if a.seconds is not None:
    g.write(ptr, struct.pack('<i', a.seconds * scale))
    print('time', t, '->', a.seconds)
else:
    print('time', t)
