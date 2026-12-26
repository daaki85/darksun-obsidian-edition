# slend.py [OWNER EFFECT] [list=HEX]: SL's effects of the party; that effect's timer made due now; list=: OWNER's +0Ah written
import sys,os,struct
__file__=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','pos.py')
args=sys.argv[1:]; sys.argv=sys.argv[:1]
exec(open(os.path.join(os.path.dirname(__file__),'live.py')).read())
D=(ds if ds>0xFFFF else ds*16)
u=lambda a,f:struct.unpack('<'+f,g.read(a,struct.calcsize('<'+f)))
E=(gd.load_seg+game.EFFECTS_SEG)*16+game.EFFECTS_OFF; n=gd._word(game.EFFECT_COUNT)
eff=[g.read(E+10*i,10) for i in range(n)]
for r in eff:
    if r[0]<4: print('effect owner',r[0],'eff',r[6],'handle',r[7])
o,s=u(D+0x2FBE,'HH'); q=s*16+o; c=u(D+0x2FC6,'H')[0]; ev=[g.read(q+17*i,17) for i in range(c)]
for a in args:
    if a.startswith('list='):
        rec=game.far_pointer(g,ds,game.CREATURES_PTR)+gd.combatants()[2]*game.CREATURE_SIZE
        print('+0Ah was',hex(u(rec+0xa,'H')[0])); g.write(rec+0xa,struct.pack('<H',int(a[5:],16)))
a=[x for x in args if '=' not in x]
if a:
    ow,ef=int(a[0]),int(a[1]); h=[r[7] for r in eff if r[0]==ow and r[6]==ef][0]
    k=[i for i,e in enumerate(ev) if e[4]==7 and struct.unpack_from('<h',e,5)[0]==ow and e[7]==h][0]
    e=ev.pop(k); ev.insert(0,struct.pack('<I',1)+e[4:]); g.write(q,b''.join(ev)); print('due now',e.hex())
