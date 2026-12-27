"""short.py: the frame-by-frame composer of the one-feature shorts. A short is a list of shots on the music's beat grid."""
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1920,1080,60
SAND=(240,206,150); F='/tmp/trailer/fonts/'; RAW='/tmp/trailer/raw/'
def font(n,s): return ImageFont.truetype(F+n+'.ttf',s)
class Clip:
    def __init__(s,name,at,size=(W,H)):
        s.size=size; s.n=size[0]*size[1]*3; s.last=None
        s.p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(at),'-i',RAW+name+'.mkv','-vf','fps=%d'%FPS,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=10**8)
    def next(s):
        b=s.p.stdout.read(s.n)
        if len(b)==s.n: s.last=Image.frombuffer('RGB',s.size,b,'raw','RGB',0,1)
        return s.last.copy()
    def close(s): s.p.kill()
def caption(text,size=92,y=None,color=SAND,small=None,maxw=1720,w=W,h=H):
    """A caption layer cut to its own box: (picture, x, y). Lines split by |."""
    lines=text.split('|')
    while True:
        f=font('MarcellusSC-400',size)
        if max(f.getlength(l) for l in lines)<=maxw: break
        size-=2
    items=[(l,f,color) for l in lines]
    if small: items.append((small,font('AlegreyaSans-700',int(size*.5)),(255,255,255)))
    hs=[int(g.size*1.12) for _,g,_ in items]; tot=sum(hs); pad=70
    y=h-64-tot if y is None else y
    im=Image.new('RGBA',(w,tot+2*pad),(0,0,0,0)); m=Image.new('L',im.size,0); d=ImageDraw.Draw(m); yy=pad
    for (l,g,c),k in zip(items,hs):
        d.text(((w-g.getlength(l))/2,yy),l,font=g,fill=255,stroke_width=10,stroke_fill=255); yy+=k
    m=m.filter(ImageFilter.GaussianBlur(11)).point(lambda v:min(255,int(v*1.5)))
    im.paste((8,5,3,235),(0,0),m); d=ImageDraw.Draw(im); yy=pad
    for (l,g,c),k in zip(items,hs):
        d.text(((w-g.getlength(l))/2,yy),l,font=g,fill=c,stroke_width=3,stroke_fill=(20,12,6)); yy+=k
    return im,0,y-pad
def put(fr,cap,t,rise=.12):
    """The caption at t seconds after its start: it comes up in a few frames."""
    if t<0: return
    im,x,y=cap; a=min(1,t/rise); dy=int((1-a)**2*26)
    if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    fr.paste(im,(x,y+dy),im)
ease=lambda u: 1-(1-min(1,max(0,u)))**3
class Out:
    def __init__(s,path,music,mstart,dur,size=(W,H),crf=17,fade=1.2,rate='9M'):
        s.size=size
        s.p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%size,'-r',str(FPS),'-i','-','-ss',str(mstart),'-t',str(dur),'-i',music,
          '-af',f'aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st={dur-fade}:d={fade},loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000','-c:v','libx264','-preset','medium','-crf',str(crf),'-maxrate',rate,'-bufsize','18M','-pix_fmt','yuv420p',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-t',str(dur),'-movflags','+faststart',path],stdin=subprocess.PIPE)
    def write(s,im): s.p.stdin.write(im.tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()
UW,UH=1080,1920   # the upright cut: YouTube's Shorts feed; its buttons cover the right edge and the lowest fifth
def upright(fr,cx,z=1.0):
    """A wide picture filling the upright one: the full height round column cx (z > 1: closer)."""
    h=1080/z; w=h*9/16; x=min(max(cx-w/2,0),W-w); y=(1080-h)/2
    return fr.resize((UW,UH),Image.BICUBIC,box=(x,y,x+w,y+h))
def ucap(text,size=104,y=1290,color=SAND): return caption(text,size,y,color,maxw=940,w=UW,h=UH)
