# beast.py M kind=HEX nat=c1,c2,c3/d/s/b cls lv
import sys,os,struct
__file__=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','pos.py')
args=sys.argv[1:]; sys.argv=sys.argv[:1]
exec(open(os.path.join(os.path.dirname(__file__),'live.py')).read())
m=int(args[0]); cr=gd.combatants()[m]
rec=game.far_pointer(g,ds,game.CREATURES_PTR)+cr*game.CREATURE_SIZE
sh=game.far_pointer(g,ds,game.SHEETS_PTR)+struct.unpack_from('<H',gd.creature(cr),4)[0]*game.SHEET_SIZE
for a in [x for x in args[1:] if '=' in x]:
    k,v=a.split('=')
    if k=='kind': g.write(rec+0x16,struct.pack('<H',int(v,16)))
    if k=='nat': g.write(sh+0x2b,bytes(int(x)&255 for p in v.split('/') for x in p.split(',')))
    if k=='hp': g.write(rec,struct.pack('<h',int(v)))
    if k=='cls': g.write(sh+0x21,bytes(int(x) for x in v.split(',')))
    if k=='lv': g.write(sh+0x24,bytes(int(x) for x in v.split(',')))
if 'bare' in ' '.join(args): g.write(rec+0x0a,struct.pack('<H',9999))
r=gd.creature(cr); s=g.read(sh,71)
print(gd.creature_name(cr),'hp',struct.unpack_from('<h',r)[0],'kind',hex(struct.unpack_from('<H',r,0x16)[0]),'cls',list(s[0x21:0x27]),'thac0?',s[0x2a],'nat',[list(s[i:i+3]) for i in(0x2b,0x2e,0x31,0x34)], 'rec', r.hex())
