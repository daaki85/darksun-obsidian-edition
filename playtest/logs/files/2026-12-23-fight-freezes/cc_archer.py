# cc_archer.py MEMBER MOVE SECONDS: that member under Computer Control from now, its Move made MOVE each new round; turn bytes on change
import sys,time,struct,os
PT=os.getcwd(); m,mv=int(sys.argv[1]),int(sys.argv[2]); T=float(sys.argv[3]); sys.argv=['x']; sys.path.insert(0,PT)
__file__=PT+'/live.py'; exec(open(__file__).read())
seg=(ds-(0x4356-0x37BD))*16; c=game.far_pointer(g,ds,game.CREATURES_PTR)+m*game.CREATURE_SIZE+0x21
g.write(c,bytes([g.read(c,1)[0]|0x20]))
rd=lambda a,f='<H':struct.unpack(f,g.read(a,struct.calcsize(f)))[0]
last=None;t0=time.time();n=0;same=0
while time.time()-t0<T:
    f=rd(seg+0x1d5+2*m); mv0=rd(seg+0x22b+2*m,'<h')
    if f==0x3ff and mv0>mv and mv>=0: g.write(seg+0x22b+2*m,struct.pack('<h',mv))
    s=(rd(ds*16+0x4979,'<h'),g.read(seg+0x181+m,1)[0],g.read(seg+0x1ab+m,1)[0],f,rd(seg+0x22b+2*m,'<h'),g.read(seg+0x85+m,1)[0])
    if s!=last:
        n+=1
        if n<40: print('%6.2f att %d +181 %d +1ab %d +1d5 %x move %d +85 %d'%((time.time()-t0,)+s),flush=True)
        last=s
    time.sleep(.004)
print('changes',n,'last',last)
