import re
import sys,struct,argparse
sys.path.insert(0,'/tmp/wt-both/obsidian-edition')
from dsloader.__main__ import connect
g=connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()),host_base=None))
m=g.read(0,0x110000)
hs=[x.start() for x in re.finditer(b'DSCLOGR1',m)]
h=[x for x in hs if struct.unpack('<H',m[x+30:x+32])[0]>=2144][0]
seg,=struct.unpack('<H',g.read(h+1834,2)); off,=struct.unpack('<H',g.read(h+2142,2))
b=g.read(seg*16+off,128+4)
now=[i for i in range(512) if b[i>>3]>>(i&7)&1]; last=[i for i in range(512) if b[64+(i>>3)]>>(i&7)&1]
print('hdrlen',struct.unpack('<H',g.read(h+30,2))[0],'now',now,'last',last,'marks,swings',struct.unpack('<HH',b[128:132]))
