"""Short 2: day and night, wide or upright (short_day_night.py OUT.mp4 [upright] [--still T ...]).
Beat 5/12 s of RESOURCE.GFF's GSEQ 8 from 86.23 s: its big hits (89.56, 109.56 s) are nightfall and the end card."""
import sys, glob
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=5/12; NIGHT=8*B; LIGHT=NIGHT+12*B; WALK=LIGHT+9*B; GUARD=WALK+6*B; WAKE=GUARD+6*B; DAWN=WAKE+7*B; END=56*B; DUR=END+3.6
def cap(wide,up,size=92,y=None,uy=1290): return ucap(up,y=uy) if UP else caption(wide,size,y)
C=dict(a=cap('Dark Sun in 1993','Dark Sun|in 1993'),b=cap('The sun never set','The sun|never set'),n=cap('Now night falls','Now|night falls'),
 l1=cap('Carry a torch','Carry|a torch'),l2=cap('A lantern','A lantern'),l3=cap('Or an Eternal Light coin','Or an Eternal|Light coin'),
 w=cap('Your light goes with you','Your light|goes with you'),g=cap('Guards in Draj stop you after dark','Guards in Draj|stop you|after dark',76,560,1180),
 r=cap('Wake of the Ravager too','Wake of the|Ravager too'),d=cap('Until the sun comes up','Until the sun|comes up'))
def view(fr,cx,cy,h):
    """h rows of a wide picture round (cx, cy), filling this cut's shape."""
    w=h*SW/SH; x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    return fr.resize((SW,SH),Image.BICUBIC,box=(x,y,x+w,y+h))
class Lapse:
    """The clock's pictures a quarter hour apart (lapse.py), each melting into the next."""
    def __init__(s,name): s.f=sorted(glob.glob(RAW+name+'/*.png')); s.c={}
    def pic(s,i):
        if i not in s.c: s.c={k:v for k,v in s.c.items() if k>=i-1}; s.c[i]=Image.open(s.f[i]).convert('RGB')
        return s.c[i]
    def at(s,u):
        x=min(1,max(0,u))*(len(s.f)-1); i=int(x)
        return s.pic(i) if i==len(s.f)-1 or x==i else Image.blend(s.pic(i),s.pic(i+1),x-i)
pens,tyr,isles=Lapse('tl_pens'),Lapse('tl_tyr'),Lapse('tl_isles')
def still(name,at): c=Clip(name,at); im=c.next(); c.close(); return im
BACK=pens.pic(0).filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*.3)); BACK=view(BACK,960,540,1080)
def old(s,t):
    """The 1993 screen in its own 4:3 shape, pushed in on slowly."""
    z=1+.04*t/NIGHT; w,h=320/z,200/z; b=((320-w)/2,(200-h)/2,(320+w)/2,(200+h)/2)
    if UP: fr=BACK.copy(); fr.paste(s.resize((1080,810),Image.BILINEAR,box=b),(0,420)); return fr
    fr=Image.new('RGB',(W,H)); fr.paste(s.resize((1440,1080),Image.BILINEAR,box=b),(240,0)); return fr
def talk(fr):
    """The guard's box. Upright, his portrait and his line are each lifted out of it large enough to read on a phone."""
    if not UP: return fr
    im=view(fr.resize((192,108)).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BICUBIC),960,540,1080).point(lambda v:int(v*.45))
    d=ImageDraw.Draw(im)
    for box,w,y in (((92,64,304,308),460,330),((352,60,1650,154),1064,900)):
        p=fr.crop(box); h=round(w*p.height/p.width); x=(SW-w)//2; im.paste(p.resize((w,h),Image.LANCZOS),(x,y)); d.rectangle((x-6,y-6,x+w+5,y+h+5),outline=(255,196,60),width=6)
    return im
def follow(q):
    """The column of draj_walk's leader q seconds into the shot."""
    return float(np.interp(q,(0,.3,1.4,2.3),(1010,980,690,520)))
clips={}
def cl(n,at,size=(W,H)):
    if n not in clips:
        for k in [k for k in clips if k!='stock_pens']: clips.pop(k).close()
        clips[n]=Clip(n,at,size)
    return clips[n].next()
END_BG=view(isles.pic(18),850,480,900).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.4))
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('Day and night|in both games',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('Day and night in both games',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
def frame(t):
    if t<NIGHT:
        fr=old(cl('stock_pens',1,(320,200)),t)
        put(fr,C['a'],t) if t<4*B else put(fr,C['b'],t-4*B)
    elif t<LIGHT:
        q=t-NIGHT; u=(q-.25)/3.4
        fr=view(pens.at(u) if u<1 else cl('pens_night',.5),920,480,950-40*q/5); put(fr,C['n'],q-.1)
    elif t<WALK:
        k=int((t-LIGHT)/(3*B)+1e-6)+1; q=t-LIGHT-(k-1)*3*B
        fr=view(cl('light_%d'%k,.6),950,530,(760 if UP else 620)-14*q); put(fr,C['l%d'%k],q)
    elif t<GUARD: fr=view(cl('draj_walk',1.1),follow(t-WALK) if UP else 900,540 if UP else 440,1080 if UP else 880); put(fr,C['w'],t-WALK)
    elif t<WAKE: fr=talk(cl('draj_guard',1.5)); put(fr,C['g'],t-GUARD-.1)
    elif t<DAWN: q=t-WAKE; fr=view(tyr.at((q-.15)/2.3),1010 if UP else 960,520,1000-10*q); put(fr,C['r'],q)
    elif t<END: q=t-DAWN; fr=view(isles.at((q-.15)/3.0),960 if UP else 850,480,960-20*q); put(fr,C['d'],q)
    else:
        fr=END_BG.copy()
        for c,at in zip(CARDS,(0,.45,.45)): put(fr,c,t-END-at)
    return fr
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]): frame(t); frame(t+.3).save('%s_%05.2f.png'%(sys.argv[1],t))
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_8.xmi.wav',89.56-NIGHT,DUR,(SW,SH),rate='5.4M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,[round(x,2) for x in (NIGHT,LIGHT,WALK,GUARD,WAKE,DAWN,END)])
