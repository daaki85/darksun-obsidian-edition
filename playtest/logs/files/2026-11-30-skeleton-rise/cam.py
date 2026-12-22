import sys, os, struct, argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../../obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
pid=int(open('/tmp/playtest/rav.pid').read())
g=connect(argparse.Namespace(pid=pid, host_base=None)); ds=game.find_data_segment(g)
cx,cy=struct.unpack('<HH', g.read(ds*16+0x1408,4)); print('camera',cx,cy)
for i in range(4):
    x,y=struct.unpack_from('<HH', g.read(ds*16+0x67BB+0x25*i,0x25),3); print('rec',i,x,y)
if len(sys.argv)>2:
    g.write(ds*16+0x1408, struct.pack('<HH', int(sys.argv[1]), int(sys.argv[2]))); print('set')
