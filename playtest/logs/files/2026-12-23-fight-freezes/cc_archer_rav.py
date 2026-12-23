# cc_archer_rav.py MEMBER SECONDS: MEMBER under Computer Control with Move 0, every foe's Move 0 too; turn bytes on change
import sys,os,struct,argparse,time
PT=os.getcwd(); sys.path.insert(0,os.path.join(PT,'..','obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
g=connect(argparse.Namespace(pid=int(open(os.environ['PLAYTEST_WORK']+'/rav.pid').read()),host_base=None)); ds=game.find_data_segment(g)
m,mv,T=int(sys.argv[1]),0,float(sys.argv[2])
rd=lambda a,f='<H':struct.unpack(f,g.read(a,struct.calcsize(f)))[0]
seg=(ds-(0x47E0-0x3C4F))*16
far=lambda o:rd(ds*16+o+2)*16+rd(ds*16+o)
c=far(0x19C9)+m*0x31+0x18; it=far(0x19C1)
last=None;t0=time.time();n=0
while time.time()-t0<T:
    b=g.read(c,1)[0]
    if not b&0x20: g.write(c,bytes([b|0x20]))
    f=rd(seg+0x1d8+2*m); mv0=rd(seg+0x22e+2*m,'<h')
    if mv>=0 and rd(ds*16+0x426D,'<h')!=m and mv0!=mv: g.write(seg+0x22e+2*m,struct.pack('<h',mv))
    if rd(ds*16+0x426D,'<h')!=m: g.write(seg+0x22e+8,bytes(2*44))
    s=(rd(ds*16+0x426D,'<h'),g.read(seg+0x184+m,1)[0],f,rd(seg+0x22e+2*m,'<h'),rd(it+14*0x17+2,'<h'))
    if s!=last:
        n+=1
        if n<int(os.environ.get('N','45')): print('%6.2f turn %d +184 %d +1d8 %x +22e %d arrows %d'%((time.time()-t0,)+s),flush=True)
        last=s
    time.sleep(.004)
print('changes',n,'last',last)
