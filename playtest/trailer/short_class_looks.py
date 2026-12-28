"""Short 5: a portrait and an outfit for every class, wide or upright (short_class_looks.py OUT.mp4 [upright] [--still T ...]).
Beat 5/12 s of RESOURCE.GFF's GSEQ 10: a breath before 66.23 s (the new portraits come in) and a last hit at 92.06 (the end card)."""
import sys
from short import *
UP='upright' in sys.argv; SW,SH=(UW,UH) if UP else (W,H)
B=5/12; HIT=8*B
def cap(wide,up,small=None,size=92,y=None,uy=110):
    return caption(up,104,uy,maxw=960,small=small,w=UW,h=UH) if UP else caption(wide,size,y,small=small)
def name(text): return caption(text,92,1450,(255,255,255),maxw=980,w=UW,h=UH) if UP else ()  # (the wide cut shows it in the class list)
def view(fr,cx,cy,h):
    """h rows of a picture round (cx, cy), filling this cut's shape."""
    w=h*SW/SH; x=min(max(cx-w/2,0),fr.width-w); y=min(max(cy-h/2,0),fr.height-h)
    return fr.resize((SW,SH),Image.BICUBIC,box=(x,y,x+w,y+h))
def framed(fr,box):
    """The upright cut's portrait: the piece BOX of the screen, whole, over a dark blur of the screen."""
    bg=view(fr.reduce(8),fr.width/16,fr.height/16,fr.height/8).filter(ImageFilter.GaussianBlur(24)).point(lambda v:int(v*.45))
    h=1080; w=round(h*(box[2]-box[0])/(box[3]-box[1])); bg.paste(fr.resize((w,h),Image.BICUBIC,box=box),((UW-w)//2,360)); return bg
SHADE=Image.new('L',(1,SH)); SHADE.putdata([max(0,min(215,int((y-SH+260)*2.4))) for y in range(SH)]); SHADE=SHADE.resize((SW,SH))
def at(b): return HIT+b*B
OLD=((800,450,899),(0,0,505,720)); NEW=((680,470,756),(12,134,424,628)); WALK=(400,540)
CLASSES=('Cleric','Druid','Fighter','Gladiator','Preserver','Psionicist','Ranger','Thief')
STOCK=dict(zip(CLASSES,(1.5,4.33,7.19,10.03,12.88,15.77,18.63,21.47))); MADE=dict(zip(CLASSES,(.84,4.45,8.04,11.64,15.25,18.86,22.46,26.06)))
RACES=(('Human Ranger',2.25),('Dwarf Cleric/Fighter',8.18),('Elf Preserver/Thief',14.09),('Half-elf Druid/Fighter',19.12),('Half-giant Gladiator',24.17),('Halfling Thief',29.23),('Mul Fighter/Psionicist',35.14),('Thri-kreen Druid',39.3))
WAKE=(('Human Preserver',2.26),('Half-elf Cleric/Ranger',11.8),('Half-giant Gladiator',16.84),('Halfling Druid',21.89))
GROUP=((960,500),(990,520),(1000,540),(1005,550),(990,500),(990,440),(990,520),(1000,440))
# (start, clip, its second, the view (cx, cy, h), what is said there or None: the last one stays, the name in the upright cut)
def add(start,clip,second,views,said=None,called=None): SHOTS.append((start,clip,second,views[UP],said,called and name(called)))
SHOTS=[]
for i,c in enumerate(('Cleric','Fighter','Preserver','Thief')): add(2*i*B,'stock_create',STOCK[c]+.15,OLD,None if i else cap('In 1993, every class looked the same','In 1993, every class|looked the same'),c)
for i,c in enumerate(CLASSES): add(at(2*i+2 if i else 0),'cr_new',MADE[c]+.15,NEW,None if i else cap('Now each class has its own portrait','Now each class|has its own portrait'),c)
for i,(x,y) in enumerate(GROUP): add(at(18+2*i),'of_%d'%(i+1),2.55,((x,y,WALK[0]),(x,y,WALK[1])),None if i else cap('And its own outfit on the map','And its own outfit|on the map'))
for i,(c,t) in enumerate(RACES): add(at(34+2*i),'cr_races',t+.2,NEW,{0:cap('Every race, and mixed classes too','Every race, and|mixed classes too'),4:cap('Over 290 portraits','Over 290|portraits')}.get(i),c)
for i,(c,t) in enumerate(WAKE): add(at(50+2*i),'cr_wake',t+.2,NEW,None if i else cap('In Wake of the Ravager too','In Wake of|the Ravager too'),c)
add(at(58),'of_6',2.6,((990,470,560),(990,500,700)),cap('See who is who at a glance','See who is who|at a glance'))
END=at(62); DUR=END+3.5
if UP: CARDS=[ucap('Dark Sun:|Obsidian|Edition',150,480),caption('A look for every class|in both games',62,1090,(255,255,255),w=UW,h=UH,maxw=940),caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)]
else: CARDS=[caption('Dark Sun:|Obsidian Edition',150,250),caption('A look for every class in both games',58,700,(255,255,255)),caption('A free mod: you need both original games',58,790,(255,255,255))]
def opened(s,q=0): return Clip(s[1],s[2]+q,(320,200) if s[1].startswith('stock') else (W,H))
now=None; clip=None
def frame(t):
    global now,clip
    if t<END:
        k=max(i for i,s in enumerate(SHOTS) if t>=s[0]-1e-6); s=SHOTS[k]
        if k!=now:
            if clip: clip.close()
            now,clip=k,opened(s)
        said=next(x for x in reversed(SHOTS[:k+1]) if x[4]); q=t-s[0]
        fr=clip.next()
        if fr.width==320: fr=fr.resize((1600,1200),Image.NEAREST)  # (the 4:3 screen's tall dots)
        fr=framed(fr,s[3]) if len(s[3])==4 else view(fr,*s[3])
        if not UP and s[5] is not None: fr.paste((14,12,22),(0,0),SHADE)  # (the scores under the caption, dimmed)
        put(fr,said[4],t-said[0])
        if s[5] and UP: put(fr,s[5],1)
        return fr
    fr=BG.copy()
    for c,d in zip(CARDS,(0,.42,.42)): put(fr,c,t-END-d)
    return fr
c=Clip('of_6',3); BG=view(c.next(),990,480,700).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.35)); c.close()
if __name__=='__main__':
    if '--still' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--still')+1:]):
            k=max(i for i,s in enumerate(SHOTS) if t>=s[0]); s=SHOTS[k]; now=k; clip=opened(s,t-s[0]); frame(t).save('%s_%05.2f.png'%(sys.argv[1],t)); now=None
    else:
        out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_10.xmi.wav',66.23-HIT,DUR,(SW,SH),rate='4.2M')
        for i in range(int(DUR*FPS)): out.write(frame(i/FPS))
        out.close(); print('dur',DUR,round(END,2))
