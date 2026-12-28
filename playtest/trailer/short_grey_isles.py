"""Short 8: the Grey Isles, wide or upright (short_grey_isles.py OUT.mp4 [upright] [--still T ...]).
Beat 0.49 s of RESOURCE.GFF's GSEQ 23: quiet before 76.82 s (the skimmer) and quiet again from 100.32 (the end card)."""
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=23.5/48; HIT=8*B
def cap(wide,up,y=None,uy=130): return caption(up,96,uy,maxw=960,w=UW,h=UH) if UP else caption(wide,88,y)
def view(fr,cx,cy,h,size=(SW,SH)):
    """h rows of a picture round (cx, cy), filling SIZE."""
    w=h*size[0]/size[1]; x=min(max(cx-w/2,0),fr.width-w); y=min(max(cy-h/2,0),fr.height-h)
    return fr.resize(size,Image.BICUBIC,box=(x,y,x+w,y+h))
def talk(fr,cx,cy,h,line,menu=False):
    """The upright cut of a talk: the talk box's left LINE pixels, the scene and the replies under each other."""
    out=view(fr.reduce(8),180,67,60).filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.4)); s=UW/line; y=430
    if menu: h=460
    for box in ((60,40,60+line,322),None,(60,756,60+line,1004) if menu else None):
        if box: k=int((box[3]-box[1])*s); out.paste(fr.resize((UW,k),Image.BICUBIC,box=box),(0,y)); y+=k
        elif y<1300: k=int(430*s) if menu else UH-y; out.paste(view(fr,cx,cy,h if not menu else 430,(UW,k)),(0,y)); y+=k
    return out
def at(b): return HIT+b*B
SHOTS=[ # start, clip, its second, wide view, upright view (more numbers: a talk), caption
 (0,'gi_ruins',1.3,(960,520,1000),(1000,560,960),cap('SSI planned the Grey Isles, then dropped them','SSI planned the Grey Isles,|then dropped them')),
 (at(0),'gi_ride',11.6,(960,500,900),(960,540,1080),cap('Now you can sail the silt','Now you can|sail the silt')),
 (at(7),'gi_cliff',1.3,(1000,560,860),(960,560,960),cap('From the edge of the Silt Sea','From the edge|of the Silt Sea')),
 (at(12),'gi_tunnel',1.3,(1000,480,900),(1000,480,900),cap('Down an old halfling road','Down an old|halfling road')),
 (at(17),'gi_vill',1.5,(960,500,900),(980,560,960),cap('Meet the ssurran tribe','Meet the|ssurran tribe')),
 (at(22),'gi_druid',.95 if UP else 2.0,(960,540,1080),(940,520,900),cap('The Druid\u2019s isle knows its own','The Druid\u2019s isle|knows its own')),
 (at(26 if UP else 29),'gi_sands',1.5,(960,420,840),(900,480,900),cap('Walk among giants','Walk among|giants')),
 (at(34),'gi_skim',9.0,(960,540,1080),(900,540,960),cap('Trade on the merchants\u2019 isle','Trade on the|merchants\u2019 isle')),
 (at(40),'gi_fight',13.6,(1040,440,880),(965,540,960),cap('And fight off the raiders','And fight off|the raiders')),
]
END=HIT+23.5; DUR=END+3.5
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('The Grey Isles,|in Shattered Lands',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('The Grey Isles, in Shattered Lands',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
def opened(s,q=0): return Clip(s[1],s[2]+q,(320,200) if s[1].startswith('stock') else (W,H))
now=None; clip=None
def frame(t):
    global now,clip
    if t<END:
        k=max(i for i,s in enumerate(SHOTS) if t>=s[0]-1e-6); s=SHOTS[k]
        if k!=now:
            if clip: clip.close()
            now,clip=k,opened(s)
        said=next(x for x in reversed(SHOTS[:k+1]) if x[5]); fr=clip.next()
        if fr.width==320: fr=fr.resize((1600,1200),Image.NEAREST)  # (the 4:3 screen's tall dots)
        v=s[4] if UP else s[3]; fr=talk(fr,*v) if len(v)>3 else view(fr,*v)
        put(fr,said[5],t-said[0]); return fr
    fr=BG.copy()
    for c,d in zip(CARDS,(0,.42,.42)): put(fr,c,t-END-d)
    return fr
c=Clip('gi_ride',14); BG=view(c.next(),960,540,900).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.35)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=opened(s,t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_23.xmi.wav',76.82-HIT,DUR,(SW,SH),rate='5M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,round(END,2))
