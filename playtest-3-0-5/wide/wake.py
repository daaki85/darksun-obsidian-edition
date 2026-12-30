# wake.py CMD... : drives Wake of the Ravager in Recompiled's 1920x1080 wide view. Commands run in order, as separate arguments.
# MOD names the mod's checkout, DSUN the program; go.sh starts the game. See README.md beside this file.
import os,sys,struct,subprocess,time
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.environ['MOD']; sys.path[:0]=[R+'/playtest',R+'/obsidian-edition']
os.environ.setdefault('PLAYTEST_WORK','/tmp/playtest'); os.environ.setdefault('PT_DISPLAY',os.environ.get('DISPLAY',':55'))
import paths
W=paths.WORK; os.environ['DISPLAY']=os.environ['PT_DISPLAY']
from hostbase import connect
from dsloader import game
pid=int(open(W+'/dsun.pid').read()); g=connect(pid); D=game.find_data_segment(g)*16; LOAD=D//16-0x47E0
def u16(a): return struct.unpack('<H',g.read(a,2))[0]
def far(o): a,s=struct.unpack('<HH',g.read(D+o,4)); return s*16+a
def sh(*a):
    if a[0]=='xdotool' and a[1] in('mousemove','mousedown','key','keydown','type'): open(W+'/inputs.txt','a').write('%.2f %s\n'%(time.time(),' '.join(a[1:])))
    return subprocess.run(a,capture_output=True,text=True).stdout
WIN=(sh('xdotool','search','--all','--pid',str(pid),'--name','Recompiled').split() or sys.exit('no game window: the game has ended, see play.out'))[0]
def cam(): return struct.unpack('<hh',g.read(D+0x1408,4))
def things(n=64):
    out={}
    for i in range(n):
        r=g.read(D+0x67BB+0x25*i,0x25)
        x,y=struct.unpack_from('<HH',r,3)
        if r[:8]!=b'\xff'*8 and x<0x8000 and y<0x8000: out[i]=(x,y)
    return out
def lead(): return min(u16((LOAD+0x3C13)*16+0x369),3)
def pos(): return struct.unpack('<HH',g.read(D+0x67C5-7+0x25*0,4)) if 0 else struct.unpack('<HH',g.read(D+0x67C5+0x25*lead(),4))
def region(): return u16(D+0x140C)
def turn(): return u16(D+0x426D)
def mode(): return u16(D+0x1440)
def screen(): return u16(D+0xDAB)
def name(i):
    c=far(0x19C9)+i*0x31; b=g.read(c,0x31); return b
def creatures():
    out=[]
    for i in range(64):
        b=name(i); hp,psp=struct.unpack_from('<hh',b); nm=b[0x1E:0x31].split(b'\0')[0]
        if any(b) and b[:2]!=b'\xff\xff' and b[0x14]: out.append((i,hp,psp,b[0x14],b[0x15],nm.decode('latin1')))
    return out
def move(x,y): sh('xdotool','mousemove','--window',WIN,str(int(x)+5),str(int(y)+28)); time.sleep(.12)
def press(b='1'): sh('xdotool','mousedown',b); time.sleep(.13); sh('xdotool','mouseup',b)
def click(x,y,b='1'): move(x-3,y-2); move(x,y); time.sleep(.1); press(b); time.sleep(.25)
def gclick(x,y,b='1'): click(160+5*x+2,40+5*y+2,b)
_SY={l.split()[2]:int(l.split()[0],16) for l in sh('nm',os.environ['DSUN']).splitlines() if len(l.split())==3 and l.split()[2] in ('world_left','world_top','zoom')}
def host(sym):
    base=int(next(l for l in open(f'/proc/{pid}/maps') if os.path.basename(os.environ['DSUN']) in l).split('-')[0],16)
    with open(f'/proc/{pid}/mem','rb') as f: f.seek(_SY[sym]+(base if _SY[sym]<0x10000000 and base>0x10000000 else 0)); return struct.unpack('<i',f.read(4))[0]
def mxy(mx,my): z=host('zoom')/4; return z*(mx-host('world_left'))+1, z*(my-host('world_top'))+1
def mclick(mx,my,b='1'): click(*mxy(mx,my),b)
def key(*ks):
    for k in ks: sh('xdotool','key','--window',WIN,k) if 0 else sh('xdotool','key',k); time.sleep(.15)
def shot(n='s',full=False):
    os.makedirs(W+'/shots',exist_ok=True); p=f'{W}/shots/{n}'; subprocess.run(f"timeout 10 import -window {WIN} -depth 8 rgb:- | cat > /dev/null" if 0 else f"import -window {WIN} png:- | convert png:- -crop 1920x1080+5+28 +repage "+(f"{p}.png" if full else f"-resize 50% -quality 88 {p}.jpg"),shell=True)
def state():
    print('region %#x pos %s sq %s cam %s lead %d turn %d mode %d screen %d'%(region(),pos(),(pos()[0]//16,pos()[1]//16),cam(),lead(),turn(),mode(),screen()))
    for c in creatures()[:4]: print('  ',c)
def gridmap(): o,sg=struct.unpack('<HH',g.read(D+0x538,4)); return g.read(sg*16+o,128*98)
def path(st,goals,doors=True):
    gm=gridmap(); ok=lambda c,r:0<=c<128 and 0<=r<98 and (gm[r*128+c] in(0,96) or (doors and (0<gm[r*128+c]<32 or gm[r*128+c]==128)))
    from collections import deque
    prev={st:None}; q=deque([st]); end=None
    while q:
        cur=q.popleft()
        if cur in goals: end=cur; break
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
            n=(cur[0]+dx,cur[1]+dy)
            if n in prev or not ok(*n): continue
            if dx and dy and not(ok(cur[0]+dx,cur[1]) and ok(cur[0],cur[1]+dy)): continue
            prev[n]=cur; q.append(n)
    if end is None: return None,prev
    out=[end]
    while prev[out[-1]]: out.append(prev[out[-1]])
    return out[::-1],prev
def goto(col,row,limit=55):
    """walk along a path on the walk grid, clicking up to 12 squares ahead on the canvas"""
    setmode(1); st=time.time(); same=0; reg=region()
    while time.time()-st<limit:
        x,y=pos(); at=(x>>4,y>>4)
        if at==(col,row): return True
        if region()!=reg or screen()!=1 or (turn()!=lead() and 0): print('stopped: region %#x screen %d'%(region(),screen())); return False
        pt,seen=path(at,{(col,row)})
        if not pt:
            near=min(seen,key=lambda q:abs(q[0]-col)+abs(q[1]-row)); print('no route to',(col,row),'nearest',near,'from',at)
            if near==at: return False
            col,row=near; continue
        sx,sy=mxy(x,y)
        if not(300<sx<1620 and 220<sy<860): key('h'); time.sleep(.9)   # (since 0.3.5 the map stays where it is: H brings it to the leader)
        n=max(1,min(len(pt)-1,14-4*same))
        while n>1:
            sx,sy=mxy(pt[n][0]*16+8,pt[n][1]*16+8)
            if 60<sx<1860 and 60<sy<1020 and not(sx<380 and sy<190) and not(sx>1015 and sy>680): break   # (off the combat log)
            n-=1
        sx,sy=mxy(pt[n][0]*16+8,pt[n][1]*16+8); click(sx,sy); time.sleep(.5)
        while time.time()-st<limit:
            a=pos(); time.sleep(.35)
            if pos()==a: break
        n2=pos(); same=same+1 if n2==(x,y) else 0
        if same>5: print('stuck at',(n2[0]>>4,n2[1]>>4)); return False
    return False
def showgrid(r=14):
    gm=gridmap(); x,y=pos(); c0,r0=x>>4,y>>4
    for r_ in range(max(0,r0-r),min(98,r0+r+1)):
        print('%3d '%r_+''.join('@' if (c,r_)==(c0,r0) else '.' if gm[r_*128+c]==0 else 'f' if gm[r_*128+c]==96 else 'd' if gm[r_*128+c]<32 or gm[r_*128+c]==128 else '#' for c in range(max(0,c0-30),min(128,c0+31))))
    print('cols from',max(0,c0-30))
def newlog():
    f=W+'/log.txt'; m=W+'/log.at'; at=int(open(m).read()) if os.path.exists(m) else 0
    b=open(f,'rb').read(); t=b[at:].decode('utf8','replace'); print('\n'.join(t.splitlines()[-12:])); open(m,'w').write(str(len(b))); return t
def findpic(name):
    import numpy as np, io
    from PIL import Image
    raw=subprocess.run(f"timeout 10 import -window {WIN} png:- | convert png:- -crop 1920x1080+5+28 +repage -depth 8 rgb:-",shell=True,capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(1080,1920,3).astype(np.int16); t=np.asarray(Image.open(f'{HERE}/wake-{name}.png').convert('RGB')).astype(np.int16)
    h,w=t.shape[:2]; k=[(5,5),(15,15),(24,8),(8,22),(20,20),(15,4)]
    ok=np.ones((1080-h,1920-w),bool)
    for y,x in k: ok&=np.abs(a[y:y+1080-h,x:x+1920-w]-t[y,x]).max(2)<24
    for y,x in zip(*np.nonzero(ok)):
        if np.abs(a[y:y+h,x:x+w]-t).mean()<20: return x+w//2,y+h//2
def objs():
    """object index -> (creature index, hp, psp, state, side, x, y)"""
    sel=u16((LOAD+0x45E8)*16+0x388); comb=g.read(sel*16+0xC33,3*64); c=far(0x19C9); t=things(); out={}
    for i in t:
        if comb[i*3]!=2 and i>3: continue
        k=i if i<4 else struct.unpack_from('<H',comb,i*3+1)[0]
        if k>63: continue
        r=g.read(c+k*0x31,0x31); hp,psp=struct.unpack_from('<hh',r)
        out[i]=(k,hp,psp,r[0x14],r[0x15],*t[i])
    return out
FRIEND={0,1}
def hostile():
    px,py=pos()
    return [(i,)+o for i,o in objs().items() if i>3 and o[4] not in FRIEND and o[1]>0 and o[3] in (0,1) and abs(o[5]-px)<420 and abs(o[6]-py)<420]
def setmode(n):
    for _ in range(6):
        if mode()==n: return True
        click(960,470,'3'); time.sleep(.4)
    return False
def use(x,y,how):
    print('mode',setmode(2 if how=='look' else 1)); click(x,y); time.sleep(1.5)
def obj(i,how='look',dx=5,dy=22):
    t=things()[i]; setmode(2)
    for dx,dy in((20,30),(14,20),(8,14),(5,22),(0,10),(8,14),(12,26),(4,4),(12,6),(-4,20),(16,16),(5,34),(20,30),(-8,8),(0,40)):
        n=os.path.getsize(W+'/log.txt'); click(*mxy(t[0]+dx,t[1]+dy)); time.sleep(.9)
        if screen()!=1 or os.path.getsize(W+'/log.txt')>n: print('hit',dx,dy,'screen',screen()); time.sleep(.6); return
    print('missed',i)
def fight(secs,stop=None):
    end=time.time()+secs; last=None; n=0; idle=time.time()
    while time.time()<end:
        h=hostile(); up=[c for i,c in objs().items() if i<4 and c[1]>0 and c[3] in (0,1)]
        if not h or not up: break
        t=turn()
        if stop is not None and t==stop and screen()==1: break
        if t<4:
            idle=time.time()
            n=n+1 if t==last else 0; last=t
            if screen()==2: key('e'); time.sleep(1.2); n=0; continue
            if n>=4: key('q'); time.sleep(.8); n=0; continue
            key('Tab'); time.sleep(.5); key('Return'); time.sleep(2.2)
        else:
            last=None; time.sleep(.4)
    state(); print('foes',hostile())
if __name__=='__main__':
    a=sys.argv[1:]; i=0
    while i<len(a):
        c=a[i]; i+=1
        if c=='state': state()
        elif c=='alt': sh('xdotool','keydown','alt'); time.sleep(.7); shot(a[i]); sh('xdotool','keyup','alt'); i+=1
        elif c=='use':   # use CELLX CELLY X Y : carried item of the leader onto a map point
            cx,cy,xx,yy=map(int,a[i:i+4]); i+=4
            setmode(1); key('i'); time.sleep(1); click(cx,cy); time.sleep(.4); key('Escape'); time.sleep(.7); setmode(3)
            print('holding' if mode()==3 else 'NOT holding, mode %d'%mode())
            if mode()==3: click(xx,yy); time.sleep(.8); print('after: mode',mode(),'screen',screen())
        elif c=='where':
            x,y=mxy(*pos()); print('region %#x sq %d,%d in picture %d,%d of 1920,1080; dots from edges L%d T%d R%d B%d; map left %d top %d limits %s'%(region(),pos()[0]>>4,pos()[1]>>4,x,y,x/3,y/3,(1920-x)/3,(1080-y)/3,host('world_left'),host('world_top'),struct.unpack('<4h',g.read(D+0x14D7,8))))
        elif c=='edges':
            for nm,(X,Y) in dict(left=(1,540),right=(1918,540),top=(960,1),bottom=(960,1078)).items():
                move(960,560); time.sleep(.4); key('h'); time.sleep(1.2); a0=host('world_left'),host('world_top')
                move(X,Y); time.sleep(1.5); a1=host('world_left'),host('world_top'); move(960,560); time.sleep(.5); a2=host('world_left'),host('world_top')
                print('  edge %-6s %s -> %s, after letting go %s'%(nm,a0,a1,a2))
            key('h'); time.sleep(1)
        elif c=='lims': print('limits',struct.unpack('<4h',g.read(D+0x14D7,8)))
        elif c=='st': print('%#x'%region(),pos()[0]>>4,pos()[1]>>4,'mode',mode(),'scr',screen())
        elif c in('hand','hit'):   # hand: press the active hand in the open look box; hit I: look at map thing I and press it
            if c=='hit':
                r=g.read(D+0x67BB+0x25*int(a[i]),0x25); i+=1; x,y=struct.unpack_from('<HH',r,3); w_,h_=r[9],r[10]; ok=0
                setmode(2)
                for dx,dy in ((0,-3),(0,-8),(4,-4),(-4,-4),(0,-14),(0,2),(8,-8),(-8,-8),(6,-14),(12,-12),(12,-4),(16,-18),(20,-8),(0,-22),(6,4)):
                    if mode()!=2: break
                    X,Y=mxy(x+dx,y+dy); click(X,Y); time.sleep(.35)
                    if screen()==2: ok=1; break
                if not ok: print('no look box; mode',mode()); 
                time.sleep(.4)
            if screen()==2:
                f=findpic('hand'); print('hand',f)
                if f: click(*f); time.sleep(1.5); newlog()
        elif c=='probe':
            x0,y0,x1,y1,st=map(int,a[i:i+5]); i+=5; hit=0
            for yy in range(y0,y1+1,st):
                for xx in range(x0,x1+1,st):
                    if hit: break
                    click(xx,yy); time.sleep(.22)
                    if screen()!=1 or mode() not in (1,2): print('hit',xx,yy); hit=1
        elif c=='key': key(*a[i].split(',')); i+=1
        elif c in('c','r'): click(float(a[i]),float(a[i+1]),'1' if c=='c' else '3'); i+=2
        elif c in('g','gr'): gclick(float(a[i]),float(a[i+1]),'1' if c=='g' else '3'); i+=2
        elif c in('m','mr'): mclick(float(a[i]),float(a[i+1]),'1' if c=='m' else '3'); i+=2
        elif c=='mv': move(float(a[i]),float(a[i+1])); i+=2
        elif c=='w': time.sleep(float(a[i])); i+=1
        elif c=='type': sh('xdotool','type','--delay','90',a[i]); i+=1
        elif c=='shot': shot(a[i]); i+=1
        elif c=='full': shot(a[i],True); i+=1
        elif c=='goto': print('goto',goto(int(a[i]),int(a[i+1])),pos()); i+=2
        elif c=='fight': fight(float(a[i])); i+=1
        elif c=='till': fight(float(a[i+1]),int(a[i])); i+=2
        elif c=='mode': print(setmode(int(a[i]))); i+=1
        elif c=='look': use(float(a[i]),float(a[i+1]),'look'); i+=2
        elif c=='obj': obj(int(a[i])); i+=1
        elif c=='talk':
            obj(int(a[i])); i+=1; f=findpic('mouth'); print('mouth',f)
            if f: click(*f); time.sleep(1.5)
        elif c=='mouth':
            f=findpic('mouth'); print('mouth',f)
            if f: click(*f); time.sleep(1.5)
        elif c=='log':
            n=int(a[i]); i+=1; print(''.join(open(W+'/log.txt').readlines()[-n:]))
        elif c=='new': newlog()
        elif c=='view': print(host('zoom'),host('world_left'),host('world_top'),mxy(*pos()))
        elif c=='yes':
            time.sleep(1); print('screen',screen())
            if screen()!=2: print('no box: stopping'); state(); sys.exit()
            key('1'); time.sleep(4.5); newlog(); print('now %#x %s'%(region(),(pos()[0]//16,pos()[1]//16))); 
        elif c=='sq':
            z=host('zoom')/4; print('square',(host('world_left')+float(a[i])/z)/16,(host('world_top')+float(a[i+1])/z)/16); i+=2
        elif c=='grid': showgrid(int(a[i])); i+=1
        elif c=='say':
            for k in a[i].split(','):
                print('>',k)
                if k!='s': key(k)
                for _ in range(8):
                    if k=='s': key('space'); k='x'
                    time.sleep(1.3); t=newlog()
                    if '    1. ' in t or screen()==1: break
                    key('space')
                if screen()==1: print('(talk over)'); break
            i+=1
        elif c=='objs':
            for q in objs().items(): print(*q)
        elif c=='raw': print(g.read(far(0x19C9)+int(a[i])*0x31,0x31)); i+=1
        elif c=='foes':
            t=things()
            for q in creatures(): print(q,t.get(q[0]) )
        else: sys.exit('? '+c)
