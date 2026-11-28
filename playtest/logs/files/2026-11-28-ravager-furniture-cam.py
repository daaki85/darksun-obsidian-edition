# 2026-11-28-ravager-furniture-cam.py [X Y]: the sequel camera put so map spot (X, Y) is mid-screen (DS:1408h = X-160, Y-100); prints the camera and region
import sys, os, struct, argparse
sys.path.insert(0, '/home/claude/darksun-obsidian-edition/obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None)); ds = game.find_data_segment(g)
if len(sys.argv) > 2:
    g.write(ds*16+0x1408, struct.pack('<HH', max(0,int(sys.argv[1])-160), max(0,int(sys.argv[2])-100)))
print('camera', struct.unpack('<HH', g.read(ds*16+0x1408, 4)), 'region', g.read(ds*16+0x140C,1)[0])
