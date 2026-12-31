# sl.py CMD... : drives Shattered Lands in Recompiled's 1920x1080 wide view. Commands as separate arguments, or in one with ' ; ' between.
# MOD names the mod's checkout, DSUN the program; go.sh starts the game. See README.md beside this file.
import functools,builtins; print=functools.partial(builtins.print,flush=True)
import os,sys,struct,subprocess,time,re; import numpy as np
os.environ.setdefault('PLAYTEST_WORK','/tmp/playtest'); os.environ.setdefault('DISPLAY',':55'); os.environ.setdefault('PT_TARGET','recomp')
KIT=os.environ['MOD']+'/playtest'; HERE=os.path.dirname(os.path.abspath(__file__)); DSUN=os.environ['DSUN']
argv=sys.argv[1:]; sys.argv=sys.argv[:1]
sys.path.insert(0,KIT)
src=open(KIT+'/live.py').read()
_f=__file__; __file__=KIT+'/live.py'; exec(src); __file__=_f
from collections import deque
OX,OY=5,28
def sh(*a): return subprocess.run([str(x) for x in a],capture_output=True,text=True,timeout=15).stdout.strip()
def win():
    return sh('xdotool','search','--all','--pid',_pid(),'--name','Recompiled').split('\n')[0]
W=None
_SB=None
def cam():
    # the wide picture's own camera (runtime/wide_still.h), not the game's
    global _SB
    if _SB is None:
        off=int([l for l in subprocess.run(['nm',DSUN],capture_output=True,text=True).stdout.split('\n') if l.endswith(' b still')][0].split()[0],16)
        base=int(open('/proc/%d/maps'%_pid()).readline().split('-')[0],16); _SB=base+off
    with open('/proc/%d/mem'%_pid(),'rb') as f:
        f.seek(_SB); return struct.unpack('<ii',f.read(8))
def mode(): return struct.unpack('<H',g.read(ds*16+0x11B8,2))[0]
def mx(x,y):
    c=cam(); l=min(max(c[0]-160,0),1408); t=min(max(c[1]-80,0),1208); return 3*(x-l), 3*(y-t)
def gx(x,y): return 160+5*x, 40+5*y
def move(x,y): sh('xdotool','mousemove',OX+int(x),OY+int(y))
def click(x,y,b=1,hold=.13):
    move(x,y); time.sleep(.12); sh('xdotool','mousedown',b); time.sleep(hold); sh('xdotool','mouseup',b); time.sleep(.15)
def key(k): sh('xdotool','key',k); time.sleep(.15)
def setmode(m):
    for i in range(6):
        if mode()==m: return True
        # right click on some floor near the leader
        p=gd.party_position(); gm=live_map(); c0,r0=p[0]>>4,p[1]>>4
        best=None
        for rad in range(2,9):
            for dc in range(-rad,rad+1):
                for dr in range(-rad,rad+1):
                    c,r=c0+dc,r0+dr
                    if 0<c<127 and 0<r<96 and all(gm[(r+j)*128+c+i]==0 for i in(-1,0,1) for j in (-1,0,1,2) if 0<=(r+j)<98 and 0<=c+i<128):
                        x,y=mx(c*16+8,r*16+8)
                        if 500<x<1420 and 260<y<700: best=(x,y);break
                if best:break
            if best:break
        if not best: best=(700,400)
        click(*best,b=3); time.sleep(.25)
    return mode()==m
def shot(name,crop=None,scale=None):
    os.makedirs(WORK+'/shots',exist_ok=True); p=f'{WORK}/shots/{name}.png'
    a=['import','-window','root','-crop','1920x1080+5+28','+repage']
    if crop: a+=['-crop',crop,'+repage']
    if scale: a+=['-resize',scale]
    subprocess.run(a+[p],timeout=20); print('shot',p)
def names():
    out=[]
    for thing,creature in sorted(gd.combatants().items(),key=lambda kv:kv[1]):
        x,y=struct.unpack('<HH',g.read(ds*16+game.POSITIONS+thing*32,4))
        o,=struct.unpack('<h',g.read(ds*16+game.THING_OBJECT+thing*32,2))
        out.append((thing,creature,gd.creature_name(creature),x,y,o))
    return out
def dice(n=None):
    n=min(n or 30,30)
    L=open(WORK+'/dice.txt',errors='replace').read().split('\n')
    f=WORK+"/dicepos"; pos=int(open(f).read()) if os.path.exists(f) else 0
    if pos>len(L): pos=0
    new=[l for l in L[pos:] if l.strip() and 'NO PATH' not in l and l.strip()!='>> []']
    open(f,'w').write(str(len(L)-1))
    if n and len(new)>n: new=['... %d lines skipped'%(len(new)-n)]+new[-n:]
    for l in new: print('  |',l[:400])
def state():
    p=gd.party_position()
    hp=[]
    try:
        for m in range(4):
            c=gd.creature(m); 
            hp.append(str(struct.unpack('<h',g.read(game.far_pointer(g,ds,game.CREATURES_PTR)+m*game.CREATURE_SIZE,2))[0]))
    except Exception as e: hp=[str(e)]
    print(f"area {gd.region():#x} sq {p[0]>>4},{p[1]>>4} px {p} cam {cam()} mode {mode()} fight {int(gd.fight_on())} turn {gd.whose_turn()} map {struct.unpack('<H',g.read(ds*16+0xBC9,2))[0]} hp {','.join(hp)}")
def grid():
    return live_map()
def free(gm,c,r): return 0<=c<128 and 0<=r<98 and gm[r*128+c]==0
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
def distmap(gm,goals,ok=free):
    d={g_:0 for g_ in goals}; q=deque(goals)
    while q:
        c,r=q.popleft()
        for a,b in D8:
            n=(c+a,r+b)
            if n not in d and ok(gm,*n) and (a==0 or b==0 or (ok(gm,c+a,r) and ok(gm,c,r+b))):
                d[n]=d[(c,r)]+1; q.append(n)
    return d
def busy():
    return struct.unpack('<H',g.read(ds*16+0xBC9,2))[0]!=1
def onscreen(x,y): return 60<x<1860 and 60<y<1040 and not (x>PANEL[0] and y>PANEL[1]) and not (200<x<360 and 80<y<180)
def roomy(gm,c,r):
    return sum(1 for i in range(-1,2) for j in range(-1,2) if not free(gm,c+i,r+j))
def route(gm,here,goals):
    """cheapest way, keeping off walls"""
    import heapq
    d={h:0 for h in goals}; q=[(0,h) for h in goals]; nx={}
    while q:
        v,(c,r)=heapq.heappop(q)
        if v>d[(c,r)]: continue
        if (c,r)==here: break
        for a,b in D8:
            n=(c+a,r+b)
            if free(gm,*n) and (a==0 or b==0 or (free(gm,c+a,r) and free(gm,c,r+b))):
                w=v+(1.4 if a and b else 1)+.5*roomy(gm,*n)
                if w<d.get(n,1e9): d[n]=w; nx[n]=(c,r); heapq.heappush(q,(w,n))
    if here not in d: return None
    p=[here]
    while p[-1] in nx and p[-1] not in goals: p.append(nx[p[-1]])
    return p
def walk(c,r,near=1,maxt=55):
    setmode(1); t0=time.time(); area=gd.region(); far=11; bad=0
    while time.time()-t0<maxt:
        if gd.region()!=area: print('AREA CHANGED'); time.sleep(3); return False
        if gd.fight_on(): print('FIGHT'); return False
        if busy():
            time.sleep(.4)
            if busy(): print('BUSY (box or screen)'); return False
        p=gd.party_position(); here=(p[0]>>4,p[1]>>4)
        if max(abs(here[0]-c),abs(here[1]-r))<=near: return True
        gm=bytearray(grid())
        if bad>4:
            for m in range(4):  # the party's own squares are open to it
                x,y=struct.unpack('<HH',g.read(ds*16+game.POSITIONS+m*32,4)); 
                if x<2048 and y<1568 and gm[(y>>4)*128+(x>>4)]==96: gm[(y>>4)*128+(x>>4)]=0
        goals=[(c,r)] if free(gm,c,r) else [(c+a,r+b) for a in range(-3,4) for b in range(-3,4) if free(gm,c+a,r+b)]
        gm[here[1]*128+here[0]]=0
        P=route(gm,here,goals) if goals else None
        if not P and goals:
            for m in range(4):
                x,y=struct.unpack('<HH',g.read(ds*16+game.POSITIONS+m*32,4))
                if x<2048 and y<1568 and gm[(y>>4)*128+(x>>4)]==96: gm[(y>>4)*128+(x>>4)]=0
            P=route(gm,here,goals)
        if not P and bad<4: bad+=1; time.sleep(.5); continue
        if not P: print('NO ROUTE from',here,'to',(c,r)); return False
        if len(P)==1: return True
        t=None
        for i in range(min(far,len(P)-1),min(3,len(P)-1)-1,-1):
            x,y=mx(P[i][0]*16+8,P[i][1]*16+8)
            if onscreen(x,y): t=(P[i],(x,y)); break
        if not t: bad+=1; sh('xdotool','key','h'); time.sleep(.9)
        else:
            click(*t[1],hold=.08); moved=False; last=p; tm=time.time()
            while time.time()-tm<.7:
                time.sleep(.08); q=gd.party_position()
                if q!=last: moved=True; last=q; tm=time.time()
                if max(abs((q[0]>>4)-t[0][0]),abs((q[1]>>4)-t[0][1]))<=2: break
            if moved: far=11; bad=0
            else:
                bad+=1; n=min(8,len(P)-1); i=0
                KS={(1,0):['Right'],(-1,0):['Left'],(0,1):['Down'],(0,-1):['Up']}
                while i<n:
                    dc,dr=P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]
                    for k in (KS.get((dc,0),[]) if dc else [])+(KS.get((0,dr),[]) if dr else []): sh('xdotool','key',k); time.sleep(.2)
                    i+=1
                if gd.party_position()!=p: bad-=1
        if bad>9: print('STUCK at',here,'next',P[1:4]); return False
    print('TIMEOUT walk at',gd.party_position()[0]>>4,gd.party_position()[1]>>4); return False
PANEL=(1015,680)   # the open combat log: clicks stay off it
def find(name):
    L=[n for n in names() if (name.lower() in n[2].lower() or n[2].lower()==name.lower().rstrip('$')) and n[1]>3]
    p=gd.party_position(); L.sort(key=lambda n:(n[3]-p[0])**2+(n[4]-p[1])**2)
    return L
def findpic(tpl,box=None):
    """where a small picture stands exactly on the screen: its middle, or None"""
    import numpy as np, io; from PIL import Image
    r=subprocess.run(['import','-window','root','-crop','1920x1080+5+28','+repage','-depth','8','rgb:-'],capture_output=True,timeout=20).stdout
    import cv2
    a=cv2.cvtColor(np.frombuffer(r,np.uint8).reshape(1080,1920,3),cv2.COLOR_RGB2GRAY); t=cv2.imread(tpl,0)
    R=cv2.matchTemplate(a,t,cv2.TM_CCOEFF_NORMED); _,v,_,q=cv2.minMaxLoc(R)
    return (q[0]+t.shape[1]//2,q[1]+t.shape[0]//2) if v>.8 else None
def tk(name,secs=45,prefer=None,near=1):
    L=find(name)
    if not L: print('nobody',name); return
    setmode(2); n=L[0]; x,y=mx(n[3],n[4]-12)
    if not onscreen(x,y):
        setmode(1); print('walk',walk(n[3]>>4,n[4]>>4,3)); setmode(2); n=find(name)[0]; x,y=mx(n[3],n[4]-12)
    for dy in (0,-20,20,-45):
        click(x,y+dy); time.sleep(.7)
        if busy(): break
    sh('xdotool','mousemove','300','1060'); time.sleep(.4)
    p=findpic(HERE+'/lips.png')
    if not p and not busy() and near:
        setmode(1); print('nearer',walk(n[3]>>4,n[4]>>4,2)); return tk(name,secs,prefer,0)
    print(n,'lips',p)
    if p: click(*p); time.sleep(1); chat(secs,tag='%s@%x|'%(n[2],n[5]&0xffff),**({'prefer':prefer} if prefer else {}))
    else:
        shot('tk',scale='50%')
        if busy(): key('Escape')
def chat(maxt=55,avoid='attack|fight you|die|kill you',prefer=None,tag=''):
    """talk through everything: the first reply not yet given, leaving ones last. Seen replies kept in picked.txt"""
    f=WORK+'/dice.txt'; pk=WORK+'/picked.txt'; picked=set(open(pk).read().split('\n')) if os.path.exists(pk) else set()
    t0=time.time(); handled=-1; idle=0; mine=set()
    while time.time()-t0<maxt:
        tx=open(f,errors='replace').read(); blocks=[m.start() for m in re.finditer(r'^  >> ',tx,re.M)]
        if not busy():
            time.sleep(.5)
            if not busy(): dice(300); print('  (talk over)'); return
        i=blocks[-1] if blocks else 0; b=tx[i:]
        reps=re.findall(r'^      (\d)\. (.*)$',b,re.M)
        if reps and i!=handled and not re.search(r'^      > ',b,re.M):
            text=b.split('\n      1.')[0][-60:]
            def bad(r): return bool(re.search(avoid,r[1],re.I))
            def leave(r): return bool(re.search(r"goodbye|farewell|must be going|change the subject|never ?mind|leave|nothing|that's all|none for now",r[1],re.I))
            c=[r for r in reps if prefer and re.search(prefer,r[1],re.I) and r[1] not in mine] or [r for r in reps if tag+r[1] not in picked and not bad(r) and not leave(r)] or [r for r in reps if leave(r)] or [r for r in reps if not bad(r)] or reps
            if [r[1].strip() for r in reps]==['Yes','No']: c=reps[1:] if prefer and re.search('^No$',prefer) else reps[:1]
            time.sleep(.35); k=int(c[0][0])
            if k>5:
                for xy in ((1816,996),(1718,980)): click(*xy); time.sleep(.5)
                k-=len(reps)-5
            key(str(k)); picked.add(tag+c[0][1]); mine.add(c[0][1]); open(pk,'a').write(tag+c[0][1]+'\n'); handled=i; time.sleep(.7)
        else:
            idle+=1
            if busy() and idle%5==0 and 'Look: ' in b and re.search(r'^      > ',b,re.M): key('1'); time.sleep(.8); continue
            if reps and i==handled and idle%4: time.sleep(.3); continue
            click(600,120); time.sleep(.5)
            if idle%3==0 and not reps and busy(): key('1'); time.sleep(.5)
    dice(300); print('  (time up, talk goes on)')
def use(x,y,prefer=None):
    """eye on: click a thing, press its green USE diamond, talk through what follows"""
    for dx,dy in ((0,0),(16,0),(-16,0),(0,-16),(0,16),(30,-10),(-30,10)):
        click(x+dx,y+dy); time.sleep(1.1)
        if busy(): break
    else: print('nothing opens'); return
    shot('_u'); a=np.array(__import__('PIL.Image').Image.open(WORK+'/shots/_u.png').convert('RGB')).astype(int)
    m=(a[...,1]>110)&(a[...,0]<40)&(a[...,2]<60); 
    ys,xs=np.nonzero(m)
    if len(xs)<30: print('no use',len(xs)); shot('use',scale='50%'); return
    click(int(np.median(xs)),int(np.median(ys))); time.sleep(1.2)
    chat(50,**({'prefer':prefer} if prefer else {})); state()
def foes():
    out=[]
    for n in names():
        if n[1]>3:
            try: out.append((n[2],struct.unpack('<h',g.read(game.far_pointer(g,ds,game.CREATURES_PTR)+n[1]*game.CREATURE_SIZE,2))[0]))
            except Exception: pass
    return out
def auto(secs):
    t0=time.time(); cp=game.far_pointer(g,ds,game.CREATURES_PTR); was=gd.fight_on(); quiet=0
    while time.time()-t0<secs:
        on=gd.fight_on()
        for m in range(4):
            at=cp+m*game.CREATURE_SIZE+0x21; f=g.read(at,1)[0]
            if on and not f&0x20: g.write(at,bytes([f|0x20]))
        if on: was=1; quiet=0
        elif was:
            quiet+=1
            if quiet>4: break
        time.sleep(.4)
        if not was and time.time()-t0>4: break
        if busy():
            box=globals().get('BOXN',0)+1; globals()['BOXN']=box
            if box>10: globals()['BOXN']=0; print('a box is open'); break
        else: globals()['BOXN']=0
    for m in range(4):
        at=cp+m*game.CREATURE_SIZE+0x21; f=g.read(at,1)[0]; g.write(at,bytes([f&~0x20]))
    state()
def save(row,name):
    setmode(1); key('F1'); time.sleep(1.3); click(700,272+54*(row-1)); time.sleep(.5)
    sh('xdotool','key','End')
    for i in range(36): sh('xdotool','key','BackSpace')
    sh('xdotool','type','--delay','90',name); time.sleep(.4); shot('save',scale='50%'); click(1424,272); time.sleep(2); print('saved',row,name,'map',busy())
def cmd(a):
    w=a.split(); c=w[0]; r=w[1:]
    if c=='st': state()
    elif c=='dice': dice(int(r[0]) if r else 40)
    elif c=='shot': shot(r[0],*(r[1:3]))
    elif c=='small': shot(r[0],scale='50%')
    elif c=='click': click(float(r[0]),float(r[1]),int(r[2]) if len(r)>2 else 1)
    elif c=='g': click(*gx(float(r[0]),float(r[1])),int(r[2]) if len(r)>2 else 1)
    elif c=='m': click(*mx(float(r[0]),float(r[1])),int(r[2]) if len(r)>2 else 1)
    elif c=='move': move(float(r[0]),float(r[1]))
    elif c=='key':
        for k in r: key(k); time.sleep(.3)
    elif c=='type': sh('xdotool','type','--delay','120',' '.join(r))
    elif c=='w': time.sleep(float(r[0]))
    elif c=='mode': print(setmode({'walk':1,'look':2,'attack':4,'item':3}[r[0]]),mode())
    elif c=='walk': print('walk',walk(int(r[0]),int(r[1]),int(r[2]) if len(r)>2 else 1)); 
    elif c=='go':  # to a person
        L=find(' '.join(r)); 
        if not L: print('nobody',r)
        else: n=L[0]; print(n); print('walk',walk(n[3]>>4,n[4]>>4,2))
    elif c=='reload':  # reload pN|N: close what is open, then load
        for _ in range(6):
            if not busy(): break
            click(600,120); time.sleep(.8)
            if busy(): key('Escape'); time.sleep(1.3)
        cmd('load '+r[0]); time.sleep(.5); state()
    elif c=='box':  # wait for a box, SECS
        t=time.time()
        while time.time()-t<float(r[0]) and not busy(): time.sleep(.1)
        print('box',busy(),round(time.time()-t,1))
    elif c=='use': use(float(r[0]),float(r[1]),' '.join(r[2:]) or None)
    elif c=='usem': use(*mx(float(r[0]),float(r[1])),' '.join(r[2:]) or None)
    elif c=='follow':  # follow INDEX SECS: walk after somebody till a box
        t=time.time(); last=None
        while time.time()-t<float(r[1]) and not busy():
            q=[n for n in names() if n[1]==int(r[0])]
            if not q: print('gone'); break
            gx_,gy_=q[0][3],q[0][4]; last=(gx_>>4,gy_>>4); p=gd.party_position()
            if max(abs(gx_-p[0]),abs(gy_-p[1]))>28:
                x,y=mx(gx_+14,gy_+20)
                if y<70: y=70
                click(x,y)
            time.sleep(.22)
        print('followed to',last); state()
    elif c=='who':
        p=gd.party_position()
        for n in names():
            if n[1]>3: print('  ',n[1],n[2],'sq',n[3]>>4,n[4]>>4,'obj',n[5],'d',max(abs(n[3]-p[0]),abs(n[4]-p[1]))>>4)
    elif c=='catch':  # stand still till a wanderer comes onto the picture, then the eye (time stops) and a click
        t=time.time()
        while time.time()-t<float(r[1]):
            n=find(r[0])[0]; x,y=mx(n[3],n[4]-12)
            if 300<x<1400 and 220<y<650: break
            time.sleep(.1)
        print(setmode(2)); n=find(r[0])[0]; x,y=mx(n[3],n[4]-12); print(n,x,y); click(x,y); time.sleep(.7)
    elif c=='leave':  # leave C R KEY : walk there, step on till the question, answer yes, wait for the new area
        a0=gd.region(); walk(int(r[0]),int(r[1]),1,45)
        for i in range(12):
            if busy() or gd.region()!=a0: break
            if i%3==2: click(*{'Down':(960,1100),'Up':(960,40),'Left':(12,560),'Right':(1920,560)}.get(r[2],(960,560))); time.sleep(.5)
            else: key(r[2]); time.sleep(.35)
        key('y'); t=time.time()
        while time.time()-t<12 and gd.region()==a0: time.sleep(.3)
        t=time.time()
        while time.time()-t<20 and (gd.region()==0 or struct.unpack('<H',g.read(ds*16+0xBC9,2))[0]==4): time.sleep(.3)
        time.sleep(2); dice(); state()
    elif c=='qload':  # after a defeat box or on the title menu: load row N of the QUICK page (or 'pN' row of page 1)
        if busy(): click(960,540); time.sleep(8)
        click(960,590); time.sleep(3)
        if r[0][0]=='p': click(700,272+54*(int(r[0][1:])-1))
        else: click(1424,875); time.sleep(1.2); click(700,272+54*(int(r[0])-1))
        time.sleep(1); shot('load',scale='50%'); click(1424,272); time.sleep(12); state()
    elif c=='load':
        if not busy(): key('F2'); time.sleep(2)
        if r[0][0]=='p': click(700,272+54*(int(r[0][1:])-1))
        else: click(1424,875); time.sleep(1.2); click(700,272+54*(int(r[0])-1))
        time.sleep(1); shot('load',scale='50%'); click(1424,272); time.sleep(10); dice(); state()
    elif c=='rest':   # rest X Y (picture point of the ring's middle)
        X,Y=int(r[0]),int(r[1]); setmode(2)
        for dx,dy in ((-32,16),(32,16),(0,24),(-24,-10),(24,-10)):
            click(X+dx,Y+dy,1,.17); time.sleep(1.5)
            if busy(): break
        print('box',busy()); key('1'); time.sleep(11); dice(12); state()
    elif c=='altclick':
        move(int(r[0]),int(r[1])); sh('xdotool','keydown','alt'); time.sleep(1); click(int(r[0]),int(r[1])); time.sleep(.4); sh('xdotool','keyup','alt'); time.sleep(.5); print('mode',mode(),'busy',busy())
    elif c=='alt':
        move(int(r[0]),int(r[1])); sh('xdotool','keydown','alt'); time.sleep(1); shot('alt',scale='50%'); sh('xdotool','keyup','alt')
    elif c=='take':   # take NAME [CELLX CELLY]: Alt name, box's take button, into Tezral's cell
        if len(r)>3: cmd('altclick %s %s'%(r[3],r[4])); shot('try',scale='50%')
        else: cmd('try '+r[0])
        from PIL import Image
        im=np.asarray(Image.open(WORK+'/shots/try.png').convert('RGB')).astype(int)
        gmask=(im[...,1]>110)&(im[...,0]<70)&(im[...,2]<90); gmask[:170]=0; gmask[215:]=0
        xs=np.where(gmask.sum(0)>2)[0]; 
        if len(xs)==0: print('no green'); return
        groups=[[xs[0]]]
        for x in xs[1:]:
            if x-groups[-1][-1]>14: groups.append([x])
            else: groups[-1].append(x)
        print('green',[ (min(q),max(q)) for q in groups]); q=groups[0]; ys=np.where(gmask[:,min(q):max(q)+1].sum(1)>0)[0]
        click((min(q)+max(q)),ys.min()+ys.max()); time.sleep(1); print('mode',mode())
        if len(r)>2: key('i'); time.sleep(1.5); click(int(r[1]),int(r[2])); time.sleep(.8); shot('take',scale='50%'); key('Escape'); time.sleep(.8); print('mode',mode())
    elif c=='rod':   # rod X Y DEST-REGEX: right-click the rod's cell, USE, travel
        setmode(1); key('i'); time.sleep(1.6); click(int(r[0]),int(r[1]),3); time.sleep(1); click(1798,180); time.sleep(2)
        t0=time.time(); f=WORK+'/dice.txt'; a0=gd.region(); done=0
        while time.time()-t0<30 and gd.region()==a0:
            tx=open(f,errors='replace').read(); b=tx[tx.rindex('\n  >> '):]; reps=re.findall(r'^      (\d)\. (.*)$',b,re.M)
            if reps and '      > ' not in b:
                p=[k for k,t in reps if re.search(r[2],t,re.I)] or [k for k,t in reps if re.search('wish for travel',t)] or [k for k,t in reps if re.search('exactly can you do|are the obelisks|What can I wish',t)]
                if not p: print('no reply fits',reps); break
                k=int(p[0])
                if k>5:
                    for xy in ((1816,996),(1718,980)): click(*xy); time.sleep(.5)
                    k-=len(reps)-5
                key(str(k)); time.sleep(1)
            else: click(600,120); time.sleep(.6)
        time.sleep(4); dice(14); state()
    elif c in('useit','takeit'):   # after a look box is up: press its last (use) or first (take) green button
        shot('box',scale='50%')
        from PIL import Image
        im=np.asarray(Image.open(WORK+'/shots/box.png').convert('RGB')).astype(int)
        gm_=(im[...,1]>110)&(im[...,0]<70)&(im[...,2]<90); gm_[:150]=0; gm_[230:]=0
        xs=np.where(gm_.sum(0)>2)[0]
        if len(xs)==0: print('no green button'); return
        gr=[[xs[0]]]
        for x in xs[1:]:
            if x-gr[-1][-1]>14: gr.append([x])
            else: gr[-1].append(x)
        q=gr[-1] if c=='useit' else gr[0]; ys=np.where(gm_[:,min(q):max(q)+1].sum(1)>0)[0]
        click(min(q)+max(q),ys.min()+ys.max()); time.sleep(1.5); print(len(gr),'buttons; mode',mode(),'busy',busy()); dice()
    elif c=='levels':  # pick through the level-up windows, taking other choices each time
        k=0; idle=0
        while k<int(r[0]) and idle<4:
            if not busy(): idle+=1; time.sleep(.7); continue
            idle=0; shot('lv%d'%k,scale='50%')
            from PIL import Image
            im=Image.open(WORK+'/shots/lv%d.png'%k).convert('RGB'); a=im.getpixel((300,345)); b=im.getpixel((265,215)); d_=im.getpixel((345,185))
            import random
            if a[0]>200 and a[1]>120: click(720+95*(k%6),410+100*(k%2)); kind='spell'
            elif any(im.getpixel((x,160))[2]>110 and im.getpixel((x,160))[1]<90 and im.getpixel((x,160))[0]>110 for x in range(364,400,2)): click(765+95*(k%5),350+100*(k%2)); kind='power'
            else: click(540+170*(k%5),200); kind='weapon?'
            print(k,kind,a); k+=1; time.sleep(2.3)
        state()
    elif c=='auto': auto(float(r[0]))
    elif c=='save': save(int(r[0]),' '.join(r[1:]))
    elif c=='try':   # try NAME-REGEX [col row]: walk to the thing, press the look eye on it, picture
        from dsloader import usable as U
        L=[m for m in U.marks(gd) if re.search(r[0],m.name,re.I)]
        if len(r)>2: L.sort(key=lambda m:abs((m.x>>4)-int(r[1]))+abs((m.y>>4)-int(r[2])))
        else: p=gd.party_position(); L.sort(key=lambda m:abs(m.x-p[0])+abs(m.y-p[1]))
        if not L: print('no such thing')
        else:
            m=L[0]; print(m.kind,m.name,m.x>>4,m.y>>4); p=gd.party_position()
            if abs(m.x-p[0])+abs(m.y-p[1])>150: setmode(1); print("walk",walk(m.x>>4,m.y>>4,7,35))
            setmode(2); mo=mode()
            sh('xdotool','keydown','alt'); time.sleep(.8)
            for up in (m.up+3,m.up-1,m.up+7,6,14):
                x,y=mx(m.x,m.y-up)
                click(x,y); time.sleep(.8)
                if busy() or mode()!=mo: break
            if not busy() and mode()==mo:
                for ax,ay in ((8,8),(4,4),(8,0),(0,8),(-6,0),(12,6)):
                    x,y=mx(m.x+ax,m.y+ay); click(x,y); time.sleep(.6)
                    if busy() or mode()!=mo: break
            sh('xdotool','keyup','alt'); time.sleep(.4); print('busy',busy(),'mode',mode()); shot('try',scale='50%'); dice()
    elif c=='things':
        from dsloader import usable as U
        for m in U.marks(gd):
            if not r or re.search(r[0],m.name+' '+m.kind,re.I): print('  ',m.kind,repr(m.name),'sq',m.x>>4,m.y>>4,'px',m.x,m.y)
    elif c=='goto':  # goto C R [near]: walk, reading out any box on the way
        n=int(r[2]) if len(r)>2 else 3; t=time.time()
        for i in range(4):
            if gd.fight_on() or time.time()-t>45: break
            if busy(): cmd('chat 12')
            if walk(int(r[0]),int(r[1]),n,max(5,50-(time.time()-t))): break
        dice(10); state()
    elif c=='lootall':  # every body near: pointer on it, T
        from dsloader import usable as U
        for m in U.marks(gd):
            if m.kind!='body' or (r and str(m.thing) not in r): continue
            p=gd.party_position()
            if abs(m.x-p[0])+abs(m.y-p[1])>60: setmode(1); walk(m.x>>4,m.y>>4,2,20)
            x,y=mx(m.x,m.y-4); sh('xdotool','mousemove',str(int(x)),str(int(y))); time.sleep(.4); key('t'); time.sleep(.8)
            print('loot',m.thing,m.x>>4,m.y>>4)
        dice(14)
    elif c=='foes': print(foes())
    elif c=='usem': setmode(2); a_=mx(float(r[0]),float(r[1])); cmd('use %f %f'%a_)
    elif c=='use':  # look at picture point, press the hand if the box has one
        setmode(2); click(float(r[0]),float(r[1])); time.sleep(.9); p=findpic(HERE+'/hand.png'); print('hand',p)
        if p: click(*p); time.sleep(1.3)
    elif c=='tk': tk(r[0].replace('_',' '),*([float(r[1])] if len(r)>1 else []),**({'prefer':' '.join(r[2:])} if len(r)>2 else {}))
    elif c=='chat': chat(*([float(r[0])] if r else []),**({'prefer':' '.join(r[1:])} if len(r)>1 else {}))
    elif c in('say','cont'):
        f=WORK+'/dice.txt'; n0=os.path.getsize(f)
        if c=='say': key(r[0])
        else: click(600,120)
        for i in range(12):
            time.sleep(.25)
            if '>>' in open(f,errors='replace').read()[n0+0:]: break
            if not busy(): break
        time.sleep(.3); dice()
        if not busy(): print('  (talk over)')
    elif c=='talkat':
        setmode(2); x,y=mx(int(r[0])*16+8,int(r[1])*16); click(x,y); time.sleep(.8); print('at',x,y,'busy',busy())
    elif c=='talk':  # look pointer on the person, then the Look box's lips
        L=find(' '.join(r)); n=L[0]; setmode(2); x,y=mx(n[3],n[4]-12); click(x,y); time.sleep(.6); print(n,'at',x,y)
    else: print('?',a)
if __name__=='__main__':
    for a in argv:
        for b in a.split(' ; '):
            if b.strip(): cmd(b.strip())
