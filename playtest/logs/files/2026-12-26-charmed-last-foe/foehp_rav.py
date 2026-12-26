# foehp_rav.py HP: every foe's hit points made HP, in memory (Wake)
import sys,os,struct,argparse
sys.path.insert(0,os.path.join(os.getcwd(),'..','obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager
g=connect(argparse.Namespace(pid=int(open(os.environ['PLAYTEST_WORK']+'/rav.pid').read()),host_base=None)); ds=game.find_data_segment(g)
load=ds-ravager.DGROUP; off,seg=struct.unpack('<HH',g.read(ds*16+ravager.CREATURES_PTR,4)); C=seg*16+off; Z=ravager.CREATURE_SIZE
t=g.read((load+0x3F49)*16+0xC33,64*3); n=0
for i in range(4,64):
    k,c=struct.unpack_from('<Bh',t,i*3)
    if k==2 and g.read(C+c*Z+0x15,1)[0]==7 and struct.unpack('<h',g.read(C+c*Z,2))[0]>0: g.write(C+c*Z,struct.pack('<h',int(sys.argv[1]))); n+=1
print(n,'foes at',sys.argv[1])
