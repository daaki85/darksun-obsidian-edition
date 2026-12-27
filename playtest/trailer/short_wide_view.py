"""Short 1: the wide view. Beat = 0.41667 s of RESOURCE.GFF's GSEQ 9 from 30.81 s; its big hit (34.14 s) is the pull-back."""
import os, sys
from short import *
B=5/12; HIT=8*B; ZOOM=HIT+13*B; FIGHT=ZOOM+6*B; WAKE=FIGHT+8*B; PLACES=WAKE+6*B; END=PLACES+10*B; DUR=END+3.6
BOX=(640,128,640,400)  # what the 1993 screen covers in the wide picture at the widest zoom (320x200 of the map, 2 pixels each)
FULL=(240,0,1440,1080)
stock=Clip("stock_open",.5,(320,200))
wide=Clip('sl_open',14.6)
C=dict(a=caption('Dark Sun in 1993'),b=caption('This is all you could see'),c=caption('Now you see eight times as much'),
 z=caption('Zoom with the mouse wheel'),f=caption('Fight across the whole field'),w=caption('Wake of the Ravager too'),p=caption('On every map'))
def lerp(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b))
def reveal(t,s,w):
    """t seconds after the hit: the camera pulls back from the 1993 screen (4:3, bars at its sides) to the whole wide picture."""
    u=ease(t/1.0) if t>=0 else 0
    r=lerp(FULL,BOX,u); sx,sy=r[2]/BOX[2],r[3]/BOX[3]
    # the wide picture scaled about the box, so its own 1993 part lies under the old screen all the way
    fr=w.transform((W,H),Image.AFFINE,(1/sx,0,BOX[0]-r[0]/sx,0,1/sy,BOX[1]-r[1]/sy),Image.NEAREST) if t>=0 and u<1 else w if t>=0 else Image.new('RGB',(W,H))
    a=1 if t<2.2 else max(0,1-(t-2.2)/.35)
    x,y,ww,hh=[int(round(v)) for v in r]
    if a>0:
        old=s.resize((ww,hh),Image.NEAREST)
        if t<0: # a slow push on the old screen before the hit
            z=1+.035*max(0,-t)/HIT; k=(320-320/z)/2; q=(200-200/z)/2
            old=s.resize((ww,hh),Image.BILINEAR if z>1.001 else Image.NEAREST,box=(k,q,320-k,200-q))
        if a<1: old=Image.blend(fr.crop((x,y,x+ww,y+hh)),old,a)
        fr.paste(old,(x,y))
        if t>=0:
            d=ImageDraw.Draw(fr)
            if a==1:
                for i in range(13): d.rectangle((x-1-i,y-1-i,x+ww+i,y+hh+i),outline=(20,12,6) if i<2 or i>10 else (255,196,60))
    if .75<t<2.4: put(fr,TAG,t-.75)
    return fr
g=font('AlegreyaSans-700',46); TAG=Image.new('RGBA',(230,62),(0,0,0,0)); d=ImageDraw.Draw(TAG); d.rounded_rectangle((0,0,229,61),8,fill=(255,205,90,255)); d.text(((230-g.getlength('1993'))/2,3),'1993',font=g,fill=(30,16,6))
TAG=(TAG,BOX[0]-13,BOX[1]+BOX[3]+13)
def endcard():
    bg=Image.open('/tmp/trailer/wd.png').convert('RGB').filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.33))
    a=caption('Dark Sun:|Obsidian Edition',150,250); b=caption('The wide view comes with Dark Sun Recompiled',58,700,(255,255,255)); c=caption('A free mod: you need both original games',58,790,(255,255,255))
    return bg,(a,b,c)
def frames():
    N=int(DUR*FPS); clips={}
    def cl(n,at,k): 
        if k not in clips: clips[k]=Clip(n,at)
        return clips[k].next()
    bg,cards=endcard()
    for i in range(N):
        t=i/FPS
        if t<ZOOM:
            s=None if t>HIT+2.6 else stock.next() if t<4 else stock.last
            w=wide.next() if t>=HIT else None
            fr=reveal(t-HIT,s,w)
            if t<4*B: put(fr,C['a'],t-.05)
            elif t<HIT: put(fr,C['b'],t-4*B)
            elif t>HIT+1.1: put(fr,C['c'],t-HIT-1.1)
        elif t<FIGHT: fr=cl('sl_open',7.95,'z'); put(fr,C['z'],t-ZOOM)
        elif t<WAKE:
            fr=cl('sl_fight2',1.95,'f1') if t<FIGHT+4*B else cl('sl_fight2',17.1,'f2'); put(fr,C['f'],t-FIGHT)
        elif t<PLACES: fr=cl('rav_street',1.15,'w'); put(fr,C['w'],t-WAKE)
        elif t<END:
            k=int((t-PLACES)/(2*B)+1e-6); fr=cl(*[('pl_pyramid',1.3),('pl_village',2.6),('rav_volcano',4.4),('pl_market',1.2),('pl_wild',1.6)][min(k,4)],'p%d'%k); put(fr,C['p'],t-PLACES)
        else:
            fr=bg.copy(); 
            for c,at in zip(cards,(0,.45,.45)): put(fr,c,t-END-at)
        yield t,fr
if __name__=='__main__':
    out=Out(sys.argv[1],'/tmp/trailer/music/RESOURCE_9.xmi.wav',34.13-HIT,DUR)
    for t,fr in frames(): out.write(fr)
    out.close(); print('dur',DUR,'ends',HIT,ZOOM,FIGHT,WAKE,PLACES,END)
