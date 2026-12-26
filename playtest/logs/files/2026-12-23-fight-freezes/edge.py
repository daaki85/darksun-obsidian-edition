# edge.py SECONDS: SL fight (trial map): party turns ended at once, HP kept up, the pointer held at the left or right edge in foes' turns
import sys,os,struct,argparse,time,subprocess
T=float(sys.argv[1]); PT=os.getcwd(); sys.path.insert(0,PT+'/../obsidian-edition')
work=os.environ.get('PLAYTEST_WORK','/tmp/playtest')
from dsloader.__main__ import connect
from dsloader import game
pid=int(open(work+'/dsun.pid').read())
g=connect(argparse.Namespace(pid=pid,host_base=None)); ds=game.find_data_segment(g)
r=lambda a,n=1:struct.unpack('<%dH'%n,g.read(a,2*n))
win=subprocess.run(['xdotool','search','--pid',str(pid)],capture_output=True,text=True).stdout.split()[-1]
x=lambda *a:subprocess.run(['xdotool',*a],capture_output=True)
o,s=r(ds*16+0x1665,2); cr=s*16+o
t0=time.time(); last=None; since=t0; cams=set(); turns=0; pt=None; moves=0; pc=None
while time.time()-t0<T:
    t=r(ds*16+0x4979)[0]; cam=r(ds*16+0x1178,2); f=r((ds-(0x4356-0x377E))*16+0x19)[0]
    for m in range(4): g.write(cr+m*0x3a,struct.pack('<h',900)); g.write(cr+m*0x3a+0x1c,b'\x01')
    tick=r(0x46c)[0]
    if t!=pt: turns+=1; pt=t
    if t>3 and cam!=pc: moves+=1
    pc=cam
    st=(t,cam,bytes(g.read((ds-(0x4356-0x37BD))*16+0x181,0x120)))
    if st!=last: last=st; since=time.time()
    if time.time()-since>20: print('STOPPED: nothing changes for 20 s, clock',tick,'turn',t,'camera',cam,'fight',f); break
    if f==0: print('no fight'); break
    if t<4: x('key','--window',win,'q'); time.sleep(.5); x('key','--window',win,'e'); time.sleep(.4)
    else: x('mousemove_relative','--','-300' if int(time.time()/3)%2 else '300','0'); time.sleep(.05)
print('%.0f s, %d turns, %d view moves in foes\' turns'%(time.time()-t0,turns,moves))
