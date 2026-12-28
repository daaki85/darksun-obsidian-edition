# 2026-12-28-effect-due.py MEMBER SECONDS: MEMBER's first timed effect in the running sequel ends SECONDS from now (one queue entry; memory only)
import argparse, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravlog
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
ds = game.find_data_segment(g); ravlog.apply_layout(); gd = ravlog.RavGameData(g, ds)
member, seconds = int(sys.argv[1]), int(sys.argv[2])
queue, size = game.far_pointer(g, ds, game.EVENT_QUEUE), game.EVENT_SIZE
events = [g.read(queue + i * size, size) for i in range(gd._word(game.EVENT_COUNT))]
due = [struct.unpack_from('<iBhB', e) for e in events]
i = next(i for i, e in enumerate(due) if e[1] == game.EVENT_EFFECT_ENDS and e[2] == member)
at = gd.game_time() + seconds
if i and due[i - 1][0] > at:
    sys.exit('another event comes first: the queue would be out of order')
g.write(queue + i * size, struct.pack('<i', at)); print('was due', due[i][0], 'now', at)
