"""lapse.py sl|rav NAME FROM TO [STEP]: the clock moved a quarter hour at a time, a picture of the window at each: /tmp/trailer/raw/NAME/NN.png"""
import sys,os,struct,time,subprocess
PLAY=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[PLAY,os.path.join(os.path.dirname(PLAY),'obsidian-edition')]
from hostbase import connect
from dsloader import game,nighttint
which,name,a,b=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); step=float(sys.argv[5]) if len(sys.argv)>5 else .25
if which=='rav':
    from dsloader import ravlog; ravlog.apply_layout()
g=connect(int(open('/tmp/playtest/dsun.pid').read().split()[0])); ds=game.find_data_segment(g)
scale=g.read(ds*16+game.GAME_TIME_SCALE,1)[0] or 1; ptr=game.far_pointer(g,ds,game.GAME_TIME_PTR)
day0=((struct.unpack('<i',g.read(ptr,4))[0]//scale+game.CLOCK_START)//nighttint.DAY+1)*nighttint.DAY
D='/tmp/trailer/raw/'+name; os.makedirs(D,exist_ok=True); h=a; i=0
while h<=b+1e-6:
    g.write(ptr,struct.pack('<i',int(day0+h*3600+30-game.CLOCK_START)*scale)); time.sleep(3 if i==0 else 1.35)
    subprocess.run(f'import -window root -crop 1920x1080+5+28 +repage -depth 8 -quality 10 {D}/{i:02d}.png'.split()); h+=step; i+=1
print(name,i)
