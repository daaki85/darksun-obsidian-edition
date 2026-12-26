# MEMBER -1: only watch. MEMBER -2: every foe left killed, then watch. Run from playtest/.
# ravcharm.py MEMBER LEAVE SECS: in Wake's fight, MEMBER put under a foe's Domination (effect 20 with the side he
# had, 0, kept in its record's +9; on side 7), and every living foe but LEAVE of them killed; then watch.
import sys, os, time, struct, argparse
sys.path.insert(0,os.path.join(os.getcwd(),'..','obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager
WORK=os.environ['PLAYTEST_WORK']
g=connect(argparse.Namespace(pid=int(open(WORK+'/rav.pid').read()),host_base=None)); ds=game.find_data_segment(g)
load=ds-ravager.DGROUP; w=lambda a: struct.unpack('<H',g.read(a,2))[0]
who,leave,secs=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3])
off,seg=struct.unpack('<HH',g.read(ds*16+ravager.CREATURES_PTR,4)); C=seg*16+off; Z=ravager.CREATURE_SIZE
cr=lambda i: g.read(C+i*Z,Z)
name=lambda r: r[0x21:0x31].split(b'\0')[0].decode('latin1')
hp=lambda r: struct.unpack_from('<h',r,0)[0]
turn=lambda: w(ds*16+0x426D)
def comb():
    t=g.read((load+0x3F49)*16+0xC33,64*3); out=[]
    for i in range(64):
        k,c=struct.unpack_from('<Bh',t,i*3)
        if k==2: out.append((i,c))
    return out
def effs():
    base=(load+0x3E71)*16+0x24D; n=w(ds*16+0x2100)
    return [struct.unpack('<hhhBBBB',g.read(base+i*10,10)) for i in range(min(n,300))]
def row(): return [(name(cr(c))[:8],cr(c)[0x15],cr(c)[0x14],hp(cr(c))) for i,c in comb() if i<4]
def foes(): return [c for i,c in comb() if i>=4 and cr(c)[0x15]==7 and hp(cr(c))>0 and cr(c)[0x14]<=2]
if who==-2:
    f=foes()
    for c in f:
        g.write(C+c*Z,struct.pack('<h',0)); g.write(C+c*Z+0x14,b'\x05')
    print('KILLED',f,flush=True)
if who>=0:
    f=foes(); print('turn',turn(),'party',row(),'foes',[(c,name(cr(c))) for c in f],flush=True)
    member=dict(comb())[who]
    base,cnt=(load+0x3E71)*16+0x24D, ds*16+0x2100; n=w(cnt)
    recs=[g.read(base+i*10,10) for i in range(n)]
    at=0
    while at<n and struct.unpack_from('<h',recs[at])[0]<=member: at+=1
    recs.insert(at,struct.pack('<hhhBBBB',member,f[0],0,20,0,0,0))
    g.write(base,b''.join(recs)); g.write(cnt,struct.pack('<H',n+1))
    g.write(C+member*Z+0x15,b'\x07')
    for c in f[leave:]:
        g.write(C+c*Z,struct.pack('<h',0)); g.write(C+c*Z+0x14,b'\x05')
    print('CHARMED',name(cr(member)),'KILLED',f[leave:],flush=True)
t0=time.time(); last=None
while time.time()-t0<secs:
    now=(turn(),row(),len(foes()),[e for e in effs() if e[3]==20])
    if now!=last: print('%6.1f'%(time.time()-t0),'turn',now[0],'foes',now[2],now[3],now[1],flush=True)
    last=now; time.sleep(.3)
