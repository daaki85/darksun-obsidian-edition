"""Short 7: the City of Draj, wide or upright (short_city_of_draj.py OUT.mp4 [upright] [--still T ...]).
Beat 5/12 s of RESOURCE.GFF's GSEQ 18: a build before 66.23 s (the market by day) and the next big hit 48 beats on, 86.23 (the end card)."""
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=5/12; HIT=8*B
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
 (0,'stock_fight',44.0,(860,560,760),(870,560,900),cap('In 1993, you broke out of Draj','In 1993, you|broke out of Draj')),
 (at(0),'dr_mkt',1.6,(960,540,1000),(960,520,900),cap('Now you can go back in','Now you can|go back in')),
 (at(6),'dr_mkt2',1.8,(960,560,860),(1080,520,860),cap('A new chapter, after the last battle','A new chapter,|after the last battle')),
 (at(11),'dr_mktn',1.6,(960,540,1000),(960,520,900),cap('Walk it by day or by night','Walk it by day|or by night')),
 (at(17),'dr_pool',1.6,(900,560,1000),(860,600,960),cap('Four new maps to walk','Four new maps|to walk')),
 (at(21),'dr_hemp',1.6,(1080,500,900),(1050,500,900),None),
 (at(25),'dr_hall',4.62,(960,540,1080),(960,540,430,1140,True),cap('Talk your way past the guards','Talk your way|past the guards',480)),
 (at(31),'dr_garden',28.9,(1060,540,760),(1050,540,860),cap('Fight for the great pyramid','Fight for|the great pyramid')),
 (at(36),'dr_crowd',1.6,(960,420,840),(960,430,860),cap('The arena has a crowd again','The arena has|a crowd again')),
 (at(40),'dr_brax3',8.0,(960,540,1080),(1180,680,700,1560),cap('And two hungry braxat','And two|hungry braxat',800)),
 (at(44),'dr_brax3',20.6,(1130,560,620),(1185,560,960),None),
]
END=at(48); DUR=END+3.5
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('The City of Draj,|in Shattered Lands',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('The City of Draj, in Shattered Lands',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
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
c=Clip('dr_mkt',3); BG=view(c.next(),960,540,900).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.35)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=opened(s,t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_18.xmi.wav',66.23-HIT,DUR,(SW,SH),rate='5M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,round(END,2))
