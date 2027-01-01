"""Numbered marks on a picture: marks.py IN OUT RADIUS n,x,y ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
def mark(im, r, marks):
    S=4
    for n,x,y in marks:
        d=(r+4)*2*S; t=Image.new("RGBA",(d,d),(0,0,0,0)); g=ImageDraw.Draw(t); c=d//2
        g.ellipse((c-r*S,c-r*S,c+r*S,c+r*S),fill=(253,216,94,255)); q=round(r*.9*S)
        g.ellipse((c-q,c-q,c+q,c+q),fill=(20,20,20,255))
        g.text((c,c),str(n),font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",round(r*1.2*S)),fill=(253,216,94,255),anchor="mm")
        t=t.resize((d//S,d//S),Image.LANCZOS); im.paste(t,(x-d//S//2,y-d//S//2),t)
    return im
