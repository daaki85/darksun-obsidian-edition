# shoot.py OBJ: pointer to attack (right-clicks on floor at FX,FY until DS:1440h is 4), then a click on OBJ's figure
import sys,struct,argparse,subprocess,time,os
sys.path.insert(0,'/tmp/wt-both/obsidian-edition')
from dsloader.__main__ import connect
from dsloader import game
PT='/tmp/wt-both/playtest'
g=connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()),host_base=None)); ds=game.find_data_segment(g)
mode=lambda: struct.unpack('<H',g.read(ds*16+0x1440,2))[0]
def obj(i):
    cx,cy=struct.unpack('<HH',g.read(ds*16+0x1408,4)); r=g.read(ds*16+0x67BB+0x25*i,0x25)
    x,y=struct.unpack_from('<HH',r,3); return x-cx,y-cy
fx,fy=[int(v) for v in os.environ.get('FLOOR','200 60').split()]
for k in range(4):
    if mode()==4: break
    subprocess.run(['python3',PT+'/ravclick.py',str(fx),str(fy),'right'],capture_output=True); time.sleep(1)
x,y=obj(int(sys.argv[1])); print('mode',mode(),'target',x+12,y+8)
subprocess.run(['python3',PT+'/ravclick.py',str(x+12),str(y+8)],capture_output=True)
