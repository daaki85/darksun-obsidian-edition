"""Short 9: travel on the world map, wide or upright (short_world_map_travel.py OUT.mp4 [upright] [--still T ...]).
Beat 0.478 s of RESOURCE.GFF's GSEQ 22: the last, loudest 24.85 s, from 111.37 to its closing chord at 136.22 (the end card).
The map's page is under the desktop's own pointer, which the screen grab leaves out: it is drawn where it was (short_pointer.py's NAME.json)."""
import json
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=24.85/52; HIT=8*B
def cap(wide,up,y=None,uy=130): return caption(up,96,uy,maxw=960,w=UW,h=UH) if UP else caption(wide,88,y)
def view(fr,cx,cy,h,size=(SW,SH)):
    """h rows of a picture round (cx, cy), filling SIZE."""
    w=h*size[0]/size[1]; x=min(max(cx-w/2,0),fr.width-w); y=min(max(cy-h/2,0),fr.height-h)
    return fr.resize(size,Image.BICUBIC,box=(x,y,x+w,y+h))
def page(fr,x0,y0,x1,y1,b0=0,b1=0):
    """The upright map: its page's part (X0, Y0, X1, Y1) across the picture, the page's bar from B0 to B1 under it."""
    out=view(fr.reduce(8),110,75,60).filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.5))
    parts=[(x0,y0,x1,y1)]+([(b0,992,b1,1072)] if b1 else []); hs=[int((p[3]-p[1])*UW/(p[2]-p[0])) for p in parts]; y=(2020-sum(hs))//2
    for p,k in zip(parts,hs): out.paste(fr.resize((UW,k),Image.BICUBIC,box=p),(0,y)); y+=k
    return out
PAGE={'tv2':(3.22,11.05),'tv_tab':(2.42,12.08),'tv_wake':(2.15,7.52)}
_a=Clip('tv2',.6); ARROW=_a.next().crop((1101,760,1151,825)); _a.close(); MASK=Image.new('L',ARROW.size)
for r,w in enumerate((2,3,4,5,6,7,8,9,10,10,4,3,2)): MASK.paste(255,(0,r*5,w*5,r*5+5))
WAY={n:json.load(open(f'/tmp/trailer/raw/{n}.json')) for n in PAGE}
def pointer(fr,name,t):
    """The pointer on a page of the map, at T seconds of the clip."""
    if name in PAGE and PAGE[name][0]<=t<=PAGE[name][1]:
        _,x,y=min(WAY[name],key=lambda p:abs(p[0]-t)); fr.paste(ARROW,(x,y),MASK)
def at(b): return HIT+b*B
SHOTS=[ # start, clip, its second, wide view, upright view (more numbers: with the page's bar), caption
 (0,'tv_walk',1.75,(960,520,900),(900,520,960),cap('The wastes are a long walk','The wastes are|a long walk')),
 (at(0),'tv2',3.3,(720,500,960),(320,290,1110,1000),cap('Now there is a map of where you have been','Now there is a map|of where you\u2019ve been',y=70)),
 (at(8),'tv_tab',4.3,(960,540,1080),(330,80,1560,860),cap('And of the great cities beyond','And of the great|cities beyond',y=70)),
 (at(13),'tv2',7.65,(960,540,1080),(320,290,1110,1000,910,1590),cap('Pick a place and choose Travel','Pick a place|and set out',y=70)),
 (at(20),'tv2',22.25,(700,500,860),(400,520,960),cap('The party goes there on its own','The party goes|there on its own')),
 (at(25),*(('tv_tab',34.2) if UP else ('tv2',33.15)),(960,420,840),(1130,600,960),None),
 (at(30),'tv_tab',34.2+(5*B if UP else 0),(1080,600,860),(1130,600,960),None),
 (at(34),'tv_way',3.75,(960,540,1080),(950,540,1000),cap('But foes can stop you on the way','But foes can stop|you on the way')),
 (at(43),'tv_wake',4.55,(960,540,1080),(30,380,830,920,650,1330),cap('In Wake of the Ravager too','In Wake of|the Ravager too',y=70)),
 (at(48),'tv_wake',18.3,(1440,560,840),(1640,560,960),None),
]
END=HIT+24.85; DUR=END+3.5
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('Travel on the world map,|in both games',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('Travel on the world map, in both games',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
def opened(s,q=0): return Clip(s[1],s[2]+q,(320,200) if s[1].startswith('stock') else (W,H))
now=None; clip=None
def frame(t):
    global now,clip,n
    if t<END:
        k=max(i for i,s in enumerate(SHOTS) if t>=s[0]-1e-6); s=SHOTS[k]
        if k!=now:
            if clip: clip.close()
            now,clip=k,opened(s)
        said=next(x for x in reversed(SHOTS[:k+1]) if x[5]); fr=clip.next()
        if fr.width==320: fr=fr.resize((1600,1200),Image.NEAREST)  # (the 4:3 screen's tall dots)
        pointer(fr,s[1],s[2]+t-s[0]); v=s[4] if UP else s[3]; fr=page(fr,*v) if len(v)>3 else view(fr,*v)
        put(fr,said[5],t-said[0]); return fr
    fr=BG.copy()
    for c,d in zip(CARDS,(0,.42,.42)): put(fr,c,t-END-d)
    return fr
c=Clip('tv2',5); BG=view(c.next(),960,540,900).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.35)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=opened(s,t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_22.xmi.wav',111.37-HIT,DUR,(SW,SH),rate='5M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,round(END,2))
