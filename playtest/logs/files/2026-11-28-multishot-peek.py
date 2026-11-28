import sys, struct, argparse
sys.path.insert(0, '/home/claude/darksun-obsidian-edition/obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
ds = game.find_data_segment(g)
r = lambda a, n: g.read(ds*16 + a, n)
print('shots', r(0x9BE6, 1)[0], 'pick', r(0x6273, 4).hex(' '), 'casts', r(0x446A + 0x22*2 + 0x0B, 9).hex(' '))
