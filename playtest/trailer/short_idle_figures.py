"""Short 4: people and creatures move while they stand, wide or upright (short_idle_figures.py OUT.mp4 [upright] [--still T ...]).
Beat 5/12 s of RESOURCE.GFF's GSEQ 15: quiet from 90.6 s, in at 93.73 (they start to move) and a last hit at 109.56 (the end card)."""
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=5/12; HIT=3.13
def cap(wide,up,small=None,size=92,y=None,uy=1330):
    return caption(up,104,uy,maxw=940,small=small,w=UW,h=UH) if UP else caption(wide,size,y,small=small)
def view(fr,cx,cy,h):
    """h rows of a picture round (cx, cy), filling this cut's shape."""
    w=h*SW/SH; x=min(max(cx-w/2,0),fr.width-w); y=min(max(cy-h/2,0),fr.height-h)
    return fr.resize((SW,SH),Image.BICUBIC,box=(x,y,x+w,y+h))
def at(b): return HIT+b*B
# (start, clip, its second, the view wide, the view upright, caption)
SHOTS=[(0,'stock_pens',.5,(176,82,110),(186,88,150),cap('In 1993, they stood still','In 1993,|they stood still','Shattered Lands, the original game')),
 (at(0),'id_pens',4.0,(990,540,420),(990,560,560),cap('Now they breathe','Now they|breathe','On Dark Sun Recompiled')),
 (at(5),'id_market',.8,(1330,455,470),(1240,470,640),cap('Each in their own time','Each in their|own time')),
 (at(10),'id_des1',.3,(695,280,350),(675,310,470),cap('A wyvern beats its wings','A wyvern|beats its wings')),
 (at(14),'id_des1',1.0,(690,640,360),(670,650,520),cap('A mastyrial works its pincers','A mastyrial|works its pincers')),
 (at(18),'id_des1',2.7,(1230,330,320),(1140,390,480),cap('A jaguar swings its tail','A jaguar|swings its tail')),
 (at(22),'id_des2',5.0,(1340,645,340),(1245,660,480),cap("A fire elemental's flames burn","A fire elemental's|flames burn")),
 (at(26),'id_des2',8.8,(680,680,330),(680,690,440),cap("A silt spawn's arms writhe","A silt spawn's|arms writhe")),
 (at(30),'id_forest',4.6,(1310,685,340),(1330,700,480),cap("A mind flayer's tentacles stir","A mind flayer's|tentacles stir",'Wake of the Ravager')),
 (at(34),'id_des2',12.0,(930,560,860),(930,530,1000),cap('The desert is alive','The desert|is alive',uy=230))]
END=at(38); DUR=END+3.5
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('Figures that move|in both games',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('Figures that move in both games',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
def opened(s,q=0): return Clip(s[1],s[2]+q,(320,200) if s[1].startswith('stock') else (W,H))
now=None; clip=None
def frame(t):
    global now,clip
    if t<END:
        k=max(i for i,s in enumerate(SHOTS) if t>=s[0]-1e-6); s=SHOTS[k]
        if k!=now:
            if clip: clip.close()
            now,clip=k,opened(s)
        cx,cy,h=s[4] if UP else s[3]; q=t-s[0]
        fr=clip.next()
        if fr.width==320: fr=fr.resize((1600,1200),Image.NEAREST); cx,cy,h=5*cx,6*cy,6*h  # (the 4:3 screen's tall dots)
        fr=view(fr,cx,cy,h*(1-.02*q)); put(fr,s[5],q); return fr
    fr=BG.copy()
    for c,d in zip(CARDS,(0,.42,.42)): put(fr,c,t-END-d)
    return fr
c=Clip('id_des1',9.5); BG=view(c.next(),1000,520,800).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.4)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=opened(s,t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_15.xmi.wav',93.73-HIT,DUR,(SW,SH),rate='5.6M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,[round(s[0],2) for s in SHOTS],round(END,2))
