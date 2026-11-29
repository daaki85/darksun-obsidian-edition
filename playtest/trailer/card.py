"""card.py: transparent 1920x1080 PNGs for captions and title cards."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
F = '/tmp/trailer/fonts/'
W, H = 1920, 1080
SAND = (232, 196, 140)

def font(name, size):
    return ImageFont.truetype(F + name + '.ttf', size)

def shadowed(lines, out, y=None, band=True, sizes=None, fonts=None, colors=None, gap=18):
    """lines centred; y = top of the block (default: low on the screen)."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sizes = sizes or [64] * len(lines)
    fonts = fonts or ['MarcellusSC-400'] * len(lines)
    colors = colors or [SAND] * len(lines)
    fs = [font(f, s) for f, s in zip(fonts, sizes)]
    d = ImageDraw.Draw(img)
    hs = [d.textbbox((0, 0), l, font=f)[3] for l, f in zip(lines, fs)]
    total = sum(hs) + gap * (len(lines) - 1)
    if y is None:
        y = H - 110 - total
    if band == 'top':
        b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bot = y + total + 60
        for i in range(0, bot):
            a = min(215, int(215 * (bot - i) / 90))
            bd.line([(0, i), (W, i)], fill=(0, 0, 0, a))
        img = Image.alpha_composite(img, b)
    elif band:
        b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        top = y - 60
        for i in range(top, H):
            a = min(200, int(200 * (i - top) / 90))
            bd.line([(0, i), (W, i)], fill=(0, 0, 0, a))
        img = Image.alpha_composite(img, b)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    tx = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tx)
    yy = y
    for l, f, h, c in zip(lines, fs, hs, colors):
        w = td.textbbox((0, 0), l, font=f)[2]
        x = (W - w) // 2
        sd.text((x + 3, yy + 4), l, font=f, fill=(0, 0, 0, 255))
        td.text((x, yy), l, font=f, fill=c + (255,))
        yy += h + gap
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    img = Image.alpha_composite(img, sh)
    img = Image.alpha_composite(img, tx)
    img.save(out)

if __name__ == '__main__':
    shadowed(sys.argv[2:], sys.argv[1])
