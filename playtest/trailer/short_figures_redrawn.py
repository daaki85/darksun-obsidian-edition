"""Short 10: Wake of the Ravager's figures redrawn to match Shattered Lands, wide or upright (short_figures_redrawn.py OUT.mp4 [upright] [--still T ...]).
Beat 5/12 s of RESOURCE.GFF's GSEQ 18: quiet before 106.23 s (the redraws) and quiet again before 126.23 (the end card).
old_* and new_*: the same creatures on the same squares of Tyr, without and with the redrawn figures (RAV_DOS, ravload_recomp.sh)."""
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=5/12; HIT=8*B
def cap(wide,up,y=None,uy=130): return caption(up,96,uy,maxw=960,w=UW,h=UH) if UP else caption(wide,88,y)
def view(fr,cx,cy,h,size=(SW,SH)):
    """h rows of a picture round (cx, cy), filling SIZE."""
    w=h*size[0]/size[1]; x=min(max(cx-w/2,0),fr.width-w); y=min(max(cy-h/2,0),fr.height-h)
    return fr.resize(size,Image.BICUBIC,box=(x,y,x+w,y+h))
PART=(UW,UH//2) if UP else (W//2,H)
def pair(name,cx,cy,old,ox=0):
    """Both games' figure at once, beside each other (wide) or one over the other: (CX, CY) in new_b, OLD rows and OX columns off in old_b."""
    def make(frs):
        out=Image.new('RGB',(SW,SH)); 
        for k,(fr,x,y) in enumerate(((frs[0],cx+ox,cy+old),(frs[1],cx,cy))):
            out.paste(view(fr,x,y,250 if UP else 290,PART),(0,k*PART[1]) if UP else (k*PART[0],0))
        d=ImageDraw.Draw(out); d.rectangle((0,UH//2-3,UW,UH//2+2) if UP else (W//2-3,0,W//2+2,H),fill=(20,16,14)); return out
    return make
def tag(text,k):
    """ORIGINAL or REDRAWN in the corner of its half."""
    c=caption(text,56,40+k*PART[1] if UP else 40,(255,255,255),w=PART[0],h=SH,maxw=700); return (c[0],c[1]+(0 if UP else k*PART[0]),c[2])
TAGS=[tag('Original',0),tag('Redrawn',1)]
def at(b): return HIT+b*B
N=('old_b','new_b')
SHOTS=[ # start, clip or both, its second, wide view, upright view or the pair, caption
 (0,'old_b',1,(1020,452,600),(1350,452,700),cap('Wake of the Ravager drew its figures anew','Wake of the Ravager|drew its figures anew')),
 (at(0),'new_b',1,(1020,500,600),(1350,500,700),cap('Now they match Shattered Lands','Now they match|Shattered Lands')),
 (at(8),N,1,pair('hulk',1446,505,-50,-6),None,cap('Umber hulk','Umber hulk',uy=1700)),
 (at(12),N,2,pair('mound',1254,545,-52),None,cap('Shambling mound','Shambling mound',uy=1700)),
 (at(16),N,1,pair('golem',800,555,-52),None,cap('Obsidian golem','Obsidian golem',uy=1700)),
 (at(20),N,2,pair('skeleton',634,505,-52,-6),None,cap('Skeleton warrior','Skeleton warrior',uy=1700)),
 (at(24),N,3,pair('thugs',1815,290,-52),None,cap('And the people of Tyr','And the people of Tyr',uy=1700)),
 (at(28),'old_a',1,(900,515,740),(780,420,760),cap('Magma golem, yuan-ti, mind flayer','Magma golem,|yuan-ti, mind flayer')),
 (at(31),'new_a',1,(900,515,740),(780,420,760),cap('Smaller, darker, sharper','Smaller, darker,|sharper')),
 (at(37),'w_fight',7.3,(850,400,640),(900,400,700),cap('Walking and fighting too','Walking and|fighting too')),
 (at(43),'w_fight',18.45,(850,400,640),(900,400,700),None),
]
WIPES=(at(0),at(31))
END=at(48); DUR=END+3.5
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('Wake of the Ravager,|redrawn',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('Wake of the Ravager, redrawn',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
def opened(s,q=0): return [Clip(n,s[2]+q) for n in (s[1] if type(s[1]) is tuple else (s[1],))]
def drawn(s,frs): return s[3](frs) if callable(s[3]) else view(frs[0],*(s[4] if UP else s[3]))
now=None; clip=None; last=None; under=None
def frame(t):
    global now,clip,last,under
    if t<END:
        k=max(i for i,s in enumerate(SHOTS) if t>=s[0]-1e-6); s=SHOTS[k]
        if k!=now:
            for c in clip or (): c.close()
            now,clip,under=k,opened(s),last
        said=next(x for x in reversed(SHOTS[:k+1]) if x[5]); fr=drawn(s,[c.next() for c in clip])
        u=(t-s[0])/.45
        if s[0] in WIPES and u<1 and under:  # (the redraw comes in from the left, behind a bright line)
            x=int(SW*u*u*(3-2*u)); fr.paste(under.crop((x,0,SW,SH)),(x,0)); ImageDraw.Draw(fr).rectangle((x-3,0,x+3,SH),fill=(255,214,140))
        last=fr.copy()
        if type(s[1]) is tuple:
            for c in TAGS: put(fr,c,1)
        put(fr,said[5],t-said[0]); return fr
    fr=BG.copy()
    for c,d in zip(CARDS,(0,.42,.42)): put(fr,c,t-END-d)
    return fr
c=Clip('new_a',2); BG=view(c.next(),960,540,900).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.35)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=opened(s,t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_18.xmi.wav',106.23-HIT,DUR,(SW,SH),rate='5M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,round(END,2))
