# ravbeast.py M [bare] [kind=HEX] [nat=c,c,c/d,d,d/s,s,s/b,b,b] [cls= lv= hp=]: test edits on Wake's combatant M
import sys,os,struct,argparse
PT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); sys.path.insert(0,PT+'/../obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game
g=connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK','/tmp/playtest'),'rav.pid')).read()),host_base=None)); ds=game.find_data_segment(g)*16
far=lambda at:(lambda o,s:s*16+o)(*struct.unpack('<HH',g.read(ds+at,4)))
C,S=far(0x19c9),far(0x19c5); m=int(sys.argv[1])
rec=C+0x31*m; sh=S+0x48*struct.unpack('<H',g.read(rec+4,2))[0]
for a in sys.argv[2:]:
    k,_,v=a.partition('=')
    if k=='bare': g.write(rec+0x0a,struct.pack('<HH',9999,9999)[:2]); g.write(rec+8,struct.pack('<H',9999))
    if k=='kind': g.write(rec+0xe,bytes([int(v,16)]))
    if k=='nat': g.write(sh+0x25,bytes(int(x)&255 for p in v.split('/') for x in p.split(',')))
    if k=='hp': g.write(rec,struct.pack('<h',int(v)))
    if k=='cls': g.write(sh+0x1b,bytes(int(x) for x in v.split(',')))
    if k=='lv': g.write(sh+0x1e,bytes(int(x) for x in v.split(',')))
r=g.read(rec,0x31); s=g.read(sh,0x48)
print(m,'hp',struct.unpack_from('<h',r)[0],'lists',r[6:14].hex(),'kind',hex(r[0xe]),'cls',list(s[0x1b:0x21]),'nat',[list(s[i:i+3]) for i in(0x25,0x28,0x2b,0x2e)],'move',r[0x13],s[0x22],'side',r[0x15],'str/dex',r[0x19],r[0x1a],'name',r[0x20:0x31])
