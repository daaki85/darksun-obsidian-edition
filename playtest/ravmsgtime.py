# ravmsgtime.py X Y [SECS]: how long Wake of the Ravager's message box stays: clicks game X,Y (ravclick.py) and
# times DSCLOG2's msg_waiting (the box's wait) and the box on screen (pixels in BBOX, root-window x1,y1,x2,y2,
# default the middle of a 640x480 DOSBox window at 192,184: ONLY ACTIVE CHAR CAN CAST on the USE screen), then
# the page flips (flip_waits) as the wait ends. The running sequel ($WORK/rav.pid). (2026-11-29)
import sys,os,subprocess,argparse,time
PTD=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(PTD,'..','obsidian-edition','tests'))
sys.path.insert(0,os.path.join(PTD,'..','obsidian-edition'))
cwd=os.getcwd(); os.chdir(os.path.join(PTD,'..','obsidian-edition'))
import test_dsclog2_room as t
t.RoomTests.setUpClass(); img=t.RoomTests.sections['image']
from dsloader.__main__ import connect
from PIL import ImageGrab, ImageChops
pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK','/tmp/playtest'),'rav.pid')).read())
g=connect(argparse.Namespace(pid=pid,host_base=None))
mem=g.read(0,0x110000); base=mem.find(b'DSCLOGR1')-img.get('hdr',0)
A=base+img['msg_waiting']; F=base+img['flip_waits']
import struct
bbox=tuple(int(v) for v in os.environ.get('BBOX','322,409,692,469').split(','))
grab=lambda: ImageGrab.grab(bbox=bbox,xdisplay=':55').convert('L')
b0=grab()
subprocess.Popen(['python3',os.path.join(PTD,'ravclick.py'),sys.argv[1],sys.argv[2]],stdout=subprocess.DEVNULL)
t0=time.time(); rows=[]
while time.time()-t0<float(sys.argv[3] if len(sys.argv)>3 else 3):
    w=g.read(A,1)[0]; n=sum(1 for p in ImageChops.difference(grab(),b0).get_flattened_data() if p>40)
    rows.append((time.time()-t0,w,n,struct.unpack('<H',g.read(F,2))[0]))
def span(f):
    ts=[r[0] for r in rows if f(r)]; return (round(ts[0],3),round(ts[-1],3),round(ts[-1]-ts[0],3)) if ts else None
print('waiting',span(lambda r:r[1]),'box on screen',span(lambda r:r[2]>200))

we=max((r[0] for r in rows if r[1]),default=None)
if we:
    prev=None
    for r in rows:
        if r[0]>=we-0.02 and r[0]<we+0.4 and (prev is None or r[3]!=prev[3] or (r[2]>200)!=(prev[2]>200)):
            print('  %.3f wait=%d box=%d flips=%d'%(r[0],r[1],r[2]>200,r[3]))
        prev=r
