import sys, struct, argparse
sys.path.insert(0, '/home/claude/darksun-obsidian-edition/obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
ds = game.find_data_segment(g)
def far(a): o, s = struct.unpack('<HH', g.read(ds*16 + a, 4)); return s*16 + o
cr = far(0x19C9)
new = sys.argv[1].encode() if len(sys.argv) > 1 else b'Int.Devourer'
for i in range(4, 60):
    rec = g.read(cr + i*0x31, 0x31)
    name = rec[0x21:0x31].split(b'\0')[0]
    if name in (b'Draxan', b'Int.Devourer'):
        g.write(cr + i*0x31 + 0x21, new.ljust(16, b'\0')[:16])
        print(i, name, '->', new, 'hp', struct.unpack_from('<h', rec, 0)[0], 'class', rec[0x0F])
