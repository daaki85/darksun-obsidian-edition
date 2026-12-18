# 2026-12-17-ravager-know.py MEMBER SPELL... (run from playtest/): mark sequel wizard spells (0-119) known, a test edit (never saved); clear first clears all
import sys,argparse,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager
g=connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()),host_base=None))
ds=game.find_data_segment(g); load=ds-ravager.DGROUP
m=int(sys.argv[1]); at=(load+0x3D62)*16+0x39C+15*m
b=bytearray(g.read(at,15))
for a in sys.argv[2:]:
    if a=='clear': b=bytearray(15); continue
    n=int(a); b[n//8]|=1<<(n%8)
g.write(at,bytes(b)); print([n for n in range(120) if b[n//8]>>(n%8)&1])
