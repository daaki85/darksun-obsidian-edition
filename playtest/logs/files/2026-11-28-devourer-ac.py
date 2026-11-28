import sys, struct, argparse
sys.path.insert(0, '/home/claude/darksun-obsidian-edition/obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
ds = game.find_data_segment(g)
def far(a): o, s = struct.unpack('<HH', g.read(ds*16 + a, 4)); return s*16 + o
sh = far(0x19C5)
for m in map(int, sys.argv[2:]): g.write(sh + m*0x48 + 0x21, struct.pack('b', int(sys.argv[1])))
