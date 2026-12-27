"""Short 1's upright cut: the 1993 screen above, the wide picture opening under it on the hit; then each shot at full height."""
import sys
from short import *
B=5/12; HIT=8*B; ZOOM=HIT+13*B; FIGHT=ZOOM+6*B; WAKE=FIGHT+8*B; PLACES=WAKE+6*B; END=PLACES+10*B; DUR=END+3.6
BOX=(640,128,640,400)
stock=Clip('stock_open',.5,(320,200)); wide=Clip('sl_open',14.6)
bg=Image.open('/tmp/trailer/wd.png').convert('RGB').filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*.3)); bg=upright(bg,960)
A=ucap('Dark Sun|in 1993',y=1290); A2=ucap('This is all|you could see',y=1290); N=caption('Now: eight times as much',78,1010,w=UW,h=UH,maxw=960)
CAPS=dict(z=ucap('Zoom with the|mouse wheel'),f=ucap('Fight across the|whole field'),w=ucap('Wake of the|Ravager too',y=330),p=ucap('On every map'))
def lerp(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b))
def compare(t,s,w):
    fr=bg.copy(); u=ease(t/.6) if t>=0 else 0
    x,y,ww,hh=[int(round(v)) for v in lerp((0,420,1080,810),(150,390,780,585),u)]
    fr.paste(s.resize((ww,hh),Image.NEAREST),(x,y))
    d=ImageDraw.Draw(fr); G=(255,196,60)
    if t>=0:
        for i in range(8): d.rectangle((x-1-i,y-1-i,x+ww+i,y+hh+i),outline=G)
        v=ease((t-.1)/.6); h=int(608*v)//2*2
        if h>8:
            p=w.resize((1080,608),Image.LANCZOS).crop((0,304-h//2,1080,304+h//2)); Y=1140+304-h//2; fr.paste(p,(0,Y))
            if v>.98:
                k=1080/1920; b=[BOX[0]*k,1140+BOX[1]*k,(BOX[0]+BOX[2])*k,1140+(BOX[1]+BOX[3])*k]
                if t<4.2:
                    for i in range(6): d.rectangle((b[0]-i,b[1]-i,b[2]+i,b[3]+i),outline=G)
    return fr
def frames():
    clips={}
    def cl(n,at,k):
        if k not in clips: clips[k]=Clip(n,at)
        return clips[k].next()
    a=ucap('Dark Sun:|Obsidian|Edition',150,480); b=caption('The wide view comes with|Dark Sun Recompiled',62,1090,(255,255,255),w=UW,h=UH,maxw=940); c=caption('A free mod: you need|both original games',62,1290,(255,255,255),w=UW,h=UH,maxw=940)
    for i in range(int(DUR*FPS)):
        t=i/FPS
        if t<ZOOM:
            s=stock.next() if t<4 else stock.last; w=wide.next() if t>=HIT else None
            fr=compare(t-HIT,s,w)
            if t<4*B: put(fr,A,t)
            elif t<HIT: put(fr,A2,t-4*B)
            else: put(fr,N,t-HIT-.35)
        elif t<FIGHT: fr=upright(cl('sl_open',7.95,'z'),960); put(fr,CAPS['z'],t-ZOOM)
        elif t<WAKE:
            f=cl('sl_fight2',1.95,'f1') if t<FIGHT+4*B else cl('sl_fight2',17.1,'f2'); fr=upright(f,900); put(fr,CAPS['f'],t-FIGHT)
        elif t<PLACES: fr=upright(cl('rav_street',1.15,'w'),975); put(fr,CAPS['w'],t-WAKE)
        elif t<END:
            q=(t-PLACES)/(2*B); k=min(int(q+1e-6),4); n,at,cx=[('pl_pyramid',1.3,960),('pl_village',2.6,1100),('rav_volcano',4.4,1000),('pl_market',1.2,940),('pl_wild',1.6,940)][k]
            fr=upright(cl(n,at,'p%d'%k),cx-90+180*(q-k)); put(fr,CAPS['p'],t-PLACES)
        else:
            fr=bg.copy()
            for cc,at in ((a,0),(b,.45),(c,.45)): put(fr,cc,t-END-at)
        yield fr
if __name__=='__main__':
    out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_9.xmi.wav',34.13-HIT,DUR,(UW,UH))
    for fr in frames(): out.write(fr)
    out.close(); print('dur',DUR)
