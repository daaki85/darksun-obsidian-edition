from drv import *  # (2026-12-26-shapeshift-drv.py, saved beside this one as drv.py)
import re
# Computer Control and a druid's own spells. MODE own|beast; the AI's byte 2E0h:AFh+member (1: no spell to cast, for the fight)
mode=os.environ['MODE']; lvl=os.environ.get('LVL','12'); d=D().attach(); sp=os.environ.get('SP','86,82,134').split(',')
d.to_turn(2,30); s=d.st(2); d.g.write((d.ds-0xB56)*16+0x168+2*0x8A,bytes(0x8A)); print(d.py('spellsetup.py','2='+lvl,'hp=300',*sp)[-260:])
K=(d.ds-0xB56)*16+0x168
for m in range(4): print(m,'known bytes',sorted({hex(x) for x in d.g.read(K+m*0x8A,0x8A)}))
if os.environ.get('HI'): [d.g.write(K+2*0x8A+int(x),b'\x91') for x in sp]
seg=(d.gd.load_seg+0x37bd)*16; no=lambda: d.g.read(seg+0xaf+2,1)[0]
if d.live(): d.button(); d.to_turn(2,20)
if mode=='beast': d.zero(); d.g.write(s+0x24,bytes((int(lvl),0,0))); d.button(); print('beast',d.live())
print('AI bytes: no-spell',no(),'85h',d.g.read(seg+0x85,4).hex(),'4946h',d.g.read(d.ds*16+0x4946,2).hex(),'thac/int',d.gd.creature(2)[0x22:0x28].hex())
d.py('pointer.py','walk',60,150); d.mark(); t=time.time(); turns=0
f=d.cr(2)+0x21; last=None
while time.time()-t<int(os.environ.get('T','40')) and d.fight():
    [d.sethp(m,300) for m in range(4)]; d.g.write(f,bytes((d.g.read(f,1)[0]|0x20,)))
    if os.environ.get('CLR') : d.g.write(seg+0xaf+2,b'\0')
    n=(d.turn(),no(),d.g.read(seg+0x85+2,1)[0])
    if n!=last: last=n; print(n,end=' ')
    if d.turn() in (0,1,3): d.key('g',.35)
    d.talk()
d.g.write(f,bytes((d.g.read(f,1)[0]&~0x20,)))
print(); print('\n'.join(l[:150] for l in d.log()[d._m:] if re.search("^Cermak|Cermak casts|Cermak gives|Cermak.s turn|from Cermak|Flame Strike d|Dispel Magic on|Curse",l))[:2500])
