"""Short 3: a druid changes shape, wide or upright (short_shapeshift.py OUT.mp4 [upright] [--still T ...]).
Beat 6/13 s of RESOURCE.GFF's GSEQ 13: it drops at 49.3 s, comes back in hard at 50.76 (the first change) and at 69.22 (the end card)."""
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=6/13; HIT=3.36; USE=1.88
def cap(wide,up,small=None,size=92,y=None,uy=1290):
    return caption(up,104,uy,maxw=940,small=small,w=UW,h=UH) if UP else caption(wide,size,y,small=small)
def view(fr,cx,cy,h):
    """h rows of a wide picture round (cx, cy), filling this cut's shape."""
    w=h*SW/SH; x=min(max(cx-w/2,0),W-w); y=min(max(cy-h/2,0),H-h)
    return fr.resize((SW,SH),Image.BICUBIC,box=(x,y,x+w,y+h))
# (start in beats after the hit, clip, its second, the view wide, the view upright, caption or None: the last one stays, then the seconds after which its picture stands)
CH=(1000,790,560),(845,740,760)
def at(b): return HIT+b*B
WY=cap('Become a wyvern','Become|a wyvern','From 7th level'); WY2=cap('Its sting is poisoned','Its sting|is poisoned')
MA=cap('A mastyrial','A mastyrial','From 12th level'); MA2=cap('Two pincers, a bite and a sting','Two pincers,|a bite|and a sting')
JA=cap('A jaguar','A jaguar','With the Shapeshifter kit'); JA2=cap('Claws and a bite','Claws|and a bite')
DR=cap('Or a fire drake','Or a|fire drake','In Wake of the Ravager, from 17th level')
SHOTS=[(0,'sh_wyv3',2.35,(900,640,640),(840,640,860),cap('Play a druid','Play a druid',uy=1480)),
 (USE,'sh_wyv3',5.6,(1000,790,580),(960,690,780),cap('Press Shapeshift','Press|Shapeshift',y=60,uy=250)),
 (USE+.88,'sh_wyv3',6.92,(1000,790,580),(960,690,780),None,.3),
 (at(0),'sh_wyv3',7.42,*CH,WY),(at(6),'sh_wyv3',18.1,(800,470,560),(850,470,780,630),WY2),(at(8),'sh_wyv3',19.96,(940,480,520),(950,470,700),None),
 (at(11),'sh_mast3',7.42,*CH,MA),(at(16),'sh_mast3',16.0,(800,470,560),(850,470,780,640),MA2),(at(18),'sh_mast3',22.62,(940,480,520),(950,470,700),None),
 (at(20),'sh_jag3',7.38,*CH,JA),(at(25),'sh_jag3',16.95,(1130,560,560),(1210,540,780,1030),JA2),(at(27),'sh_jag3',19.24,(1300,560,520),(1300,540,700),None),
 (at(29),'sh_drake2',7.66,(1290,530,600),(1300,600,740),DR),(at(35),'sh_drake2',15.3,(1500,530,600),(1500,600,740,1330),None)]
END=at(40); DUR=END+3.6
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('Shapeshift|in both games',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('Shapeshift in both games',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
now=None; clip=None; last=None
def frame(t):
    global now,clip,last
    if t<END:
        k=max(i for i,s in enumerate(SHOTS) if t>=s[0]-1e-6); s=SHOTS[k]
        if k!=now:
            if clip: clip.close()
            now,clip=k,Clip(s[1],s[2])
        c=next(x for x in reversed(SHOTS[:k+1]) if x[5]); cx,cy,h,*frm=s[4] if UP else s[3]; q=t-s[0]
        if frm: cx=frm[0]+(cx-frm[0])*min(1,q/.75)  # (the upright view goes along with a charge)
        fr=last=view(clip.last.copy() if s[6:] and q>s[6] else clip.next(),cx,cy,h*(1-.02*q)); put(fr,c[5],t-c[0]); return fr
    fr=BG.copy()
    for c,d in zip(CARDS,(0,.45,.45)): put(fr,c,t-END-d)
    return fr
c=Clip('sh_drake2',9.5); BG=view(c.next(),1300,480,700).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.4)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=Clip(s[1],s[2]+t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_13.xmi.wav',50.75-HIT,DUR,(SW,SH),rate='5.6M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,[round(s[0],2) for s in SHOTS],round(END,2))
