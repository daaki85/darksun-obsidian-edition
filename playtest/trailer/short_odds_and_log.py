"""Short 6: the odds before the swing and the combat log, wide or upright (short_odds_and_log.py OUT.mp4 [upright] [--still T ...]).
Beat 5/12 s of RESOURCE.GFF's GSEQ 14: a build before 72.07 s (the first chance shown) and the last hit 48 beats on, 92.07 (the end card)."""
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=5/12; HIT=8*B
def cap(wide,up,top=False): return caption(up,96,130,maxw=960,w=UW,h=UH) if UP else caption(wide,84,34 if top else None)
def view(fr,cx,cy,h,size=(SW,SH)):
    """h rows of a picture round (cx, cy), filling SIZE."""
    w=h*size[0]/size[1]; x=min(max(cx-w/2,0),fr.width-w); y=min(max(cy-h/2,0),fr.height-h)
    return fr.resize(size,Image.BICUBIC,box=(x,y,x+w,y+h))
def split(fr,cx,cy,h,top):
    """The upright cut with the log: the fight above, the log's panel (from its row TOP) whole below it."""
    lw=UW; lh=round((1080-top)*UW/898); y=1600-lh
    out=view(fr.reduce(8),180,110,60).filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.4))
    out.paste(view(fr,cx,cy,h,(UW,y)),(0,0)); out.paste(fr.resize((lw,lh),Image.BICUBIC,box=(1022,top,1920,1080)),(0,y)); return out
def at(b): return HIT+b*B
LOG=690; TALL=434; PAIR=(970,400)
WIDE=(1300,649,862)   # (the fight and the log together)
SHOTS=[ # start, clip, its second, wide view, upright view (four numbers: with the log), caption
 (0,'stock_swing',1.35,(820,560,640),(800,560,900),cap('In 1993, you swung and hoped','In 1993, you|swung and hoped')),
 (at(0),'odds1',2.25,(985,440,420),(966,346,682),cap('Now point at a foe and see your chance','Now point at a foe|and see your chance')),
 (at(7),'odds4',12.05,WIDE,(*PAIR,560,LOG),cap('Or press Tab to pick one','Or press Tab|to pick one',True)),
 (at(11),'odds4',14.75,WIDE,(*PAIR,560,LOG),cap('Every roll goes in the combat log','Every roll goes in|the combat log',True)),
 (at(17),'odds4',48.7,WIDE,(*PAIR,560,LOG),cap('Down to the last bonus','Down to the|last bonus',True)),
 (at(24),'odds4',55.1,WIDE,(740,410,420,TALL),cap('Show only the damage, or the saves','Show only the damage,|or the saves',True)),
 (at(31),'odds4',64.5,WIDE,(872,400,560,LOG),cap('It warns you before a risky step','It warns you before|a risky step',True)),
 (at(41),'odds_rav',21.4,WIDE,(1540,453,470,LOG),cap('In Wake of the Ravager too','In Wake of|the Ravager too',True)),
]
END=at(48); DUR=END+3.5
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('Know your odds|in both games',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('Know your odds in both games',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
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
        v=s[4] if UP else s[3]; fr=split(fr,*v) if len(v)==4 else view(fr,*v)
        put(fr,said[5],t-said[0]); return fr
    fr=BG.copy()
    for c,d in zip(CARDS,(0,.42,.42)): put(fr,c,t-END-d)
    return fr
c=Clip('odds1',2.5); BG=view(c.next(),985,440,700).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.35)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=opened(s,t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_14.xmi.wav',72.07-HIT,DUR,(SW,SH),rate='5M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,round(END,2))
