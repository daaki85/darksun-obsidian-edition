# endeff.py [OWNER EFFECT]: the effects and their timers; with OWNER EFFECT that effect's timer made due now (first in the queue)
import sys,os,struct,argparse
PT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); sys.path.insert(0,PT+'/../obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game,ravager
g=connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK','/tmp/playtest'),'rav.pid')).read()),host_base=None)); D=game.find_data_segment(g)*16
u=lambda a,f:struct.unpack('<'+f,g.read(a,struct.calcsize('<'+f)))
n=u(D+0x2100,'H')[0]; E=D-0x96F0+0x24D
eff=[g.read(E+10*i,10) for i in range(n)]
for r in eff:
    if r[0]<4: print('effect owner',r[0],'caster',struct.unpack_from('<h',r,2)[0],'spell',struct.unpack_from('<h',r,4)[0],'eff',r[6],'handle',r[7],'charges',r[8])
o,s=u(D+0x2A63,'HH'); q=s*16+o; c=u(D+0x2A6B,'H')[0]
ev=[g.read(q+17*i,17) for i in range(c)]
for e in ev: print('event',e[:4][::-1].hex(),'kind',e[4],'thing',struct.unpack_from('<h',e,5)[0],'handle',e[7],e[8:].hex())
if len(sys.argv)>2:
    ow,ef=int(sys.argv[1]),int(sys.argv[2]); h=[r[7] for r in eff if r[0]==ow and r[6]==ef][0]
    k=[i for i,e in enumerate(ev) if e[4]==7 and struct.unpack_from('<h',e,5)[0]==ow and e[7]==h][0]
    e=ev.pop(k); t=min(struct.unpack_from('<I',x)[0] for x in ev) if ev else struct.unpack_from('<I',e)[0]
    new=max(1,min(t,struct.unpack_from('<I',e)[0])-100000 if '--' in sys.argv else 1)
    ev.insert(0,struct.pack('<I',new)+e[4:]); g.write(q,b''.join(ev)); print('due now')
