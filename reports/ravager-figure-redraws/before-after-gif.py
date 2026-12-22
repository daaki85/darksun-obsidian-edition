"""Cut a catalogue figure GIF (rows: the sequel's, Shattered Lands', the redraw) down to the
sequel's row and the redraw's, relabelled for the manual.

    python before-after-gif.py IN.gif OUT.gif
"""
import sys
from PIL import Image, ImageDraw, ImageFont

SEP = (90, 90, 96)
BG = (58, 58, 62)
LABEL_W = 118
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)


def frames(path):
    im = Image.open(path)
    out = []
    for i in range(im.n_frames):
        im.seek(i)
        out.append((im.convert('RGB'), im.info.get('duration', 180)))
    return out


def main(src, dst):
    fr = frames(src)
    first = fr[0][0]
    W, H = first.size
    seps = [y for y in range(H)
            if all(first.getpixel((x, y)) == SEP for x in range(0, W, 7))]
    top = (0, seps[0])                 # the sequel's row
    bottom = (seps[1] + 1, seps[2])    # the redraw's row (the middle row is Shattered Lands')
    x0 = 262
    x1 = max(x for f, _ in fr for x in range(x0, W) for y in range(0, H, 2)
             if f.getpixel((x, y)) not in (BG, SEP)) + 24
    h1, h2 = top[1] - top[0], bottom[1] - bottom[0]
    outs = []
    for f, d in fr:
        im = Image.new('RGB', (LABEL_W + x1 - x0, h1 + 1 + h2), BG)
        im.paste(f.crop((x0, top[0], x1, top[1])), (LABEL_W, 0))
        im.paste(f.crop((x0, bottom[0], x1, bottom[1])), (LABEL_W, h1 + 1))
        g = ImageDraw.Draw(im)
        g.line((0, h1, im.width, h1), fill=SEP)
        g.text((10, h1 // 2 - 8), "The sequel's", font=FONT, fill=(235, 220, 160))
        g.text((10, h1 + 1 + h2 // 2 - 8), 'Redrawn', font=FONT, fill=(235, 220, 160))
        outs.append((im, d))
    pal = outs[0][0].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    q = [o.quantize(palette=pal, dither=Image.Dither.NONE) for o, _ in outs]
    q[0].save(dst, save_all=True, append_images=q[1:], loop=0,
              duration=[d for _, d in outs], optimize=True, disposal=1)


if __name__ == '__main__':
    main(*sys.argv[1:3])
