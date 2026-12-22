import sys, struct, argparse
sys.path.insert(0, '/home/claude/darksun-obsidian-edition/obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
ds = game.find_data_segment(g)
def far(a): o, s = struct.unpack('<HH', g.read(ds*16 + a, 4)); return s*16 + o
sh = far(0x19C5)
for m in range(4): g.write(sh + m*0x48 + 0x21, bytes((0xF6,)))           # base AC -10
g.write(sh + 2*0x48 + 0x1B, bytes((1,))); g.write(sh + 2*0x48 + 0x1E, bytes((18,)))   # Thy'rokh fire druid 18
g.write(ds*16 + 0x446A + 0x22*2 + 0x0B, bytes([3]*9))
print('casts', g.read(ds*16 + 0x446A + 0x22*2, 0x22).hex(' '))
