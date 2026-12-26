# slcharm.py MEMBER SECS: in a Shattered Lands fight, MEMBER put under a charm without an end (effect 10, the side he had,
# 1, kept in its record's +9; on side 2), then watch; after half of SECS every other foe is killed.
import os,sys,time,struct
args=sys.argv[1:]; sys.argv=sys.argv[:1]
exec(open(os.path.join(os.getcwd(),'live.py')).read())
from dsloader import aging
who,secs=int(args[0]),float(args[1])
C=game.far_pointer(g,ds,game.CREATURES_PTR); S=game.CREATURE_SIZE
hp=lambda r: struct.unpack_from('<h',r,0)[0]
foes=lambda: [i for i in range(4,60) if len(gd.creature(i))>=S and gd.creature_name(i) and gd.creature(i)[game.CREATURE_SIDE]==2 and hp(gd.creature(i))>0]
base=(gd.load_seg+game.EFFECTS_SEG)*16+game.EFFECTS_OFF; cnt=ds*16+game.EFFECT_COUNT
n,=struct.unpack('<H',g.read(cnt,2)); recs=[g.read(base+i*10,10) for i in range(n)]
at=0
while at<n and struct.unpack_from('<h',recs[at])[0]<=who: at+=1
f=foes(); print('foes',f,[gd.creature_name(i) for i in f],'turn',gd.whose_turn(),flush=True)
recs.insert(at,struct.pack('<hhhBBBB',who,f[0],0,10,0,0,1))
g.write(base,b''.join(recs)); g.write(cnt,struct.pack('<H',n+1)); g.write(C+who*S+game.CREATURE_SIDE,b'\x02')
print('CHARMED',gd.creature_name(who),flush=True)
t0=time.time(); last=None; killed=False
while time.time()-t0<secs:
    if not killed and time.time()-t0>secs/2:
        for i in foes(): aging.kill(gd,i); print('KILLED',gd.creature_name(i),flush=True)
        killed=True
    now=(gd.whose_turn(),gd.fight_on(),len(foes()),[e.id for e,c,l in gd.effects_left() if e.owner==who and e.id==10],[(gd.creature_name(i)[:6],r[game.CREATURE_SIDE],r[game.CREATURE_STATUS],hp(r)) for i in range(4) for r in [gd.creature(i)]])
    if now!=last: print('%5.1f'%(time.time()-t0),*now,flush=True)
    last=now; time.sleep(.3)
