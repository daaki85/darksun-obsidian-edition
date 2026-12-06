# swapline.py [MATCH TEXT]: reads DSCLOG's text swap (the arena ring's line, ring.py) in the running game, or sets it to show TEXT for the next dialogue line starting with MATCH (memory only).
import sys, os, struct
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PT)
args = sys.argv[1:]; sys.argv = [sys.argv[0]]
__file__ = os.path.join(PT, 'live.py'); exec(open(__file__).read())
mem = g.read(0, 0x110000)
hdr = next(i for i in range(0xA0000, 0x100000, 16) if mem[i:i + 8] == b'DSCLOGvf')
w = lambda a: struct.unpack_from('<H', mem, a)[0]
on, seq, off = w(hdr + 190), w(hdr + 192), w(hdr + 194)
base = hdr + off  # (the header at the segment's start)
print('hdr %05X on %d seq %d off %04X' % (hdr, on, seq, off))
print('match', mem[base:base + 64].split(b'\0')[0]); print('text', mem[base + 64:base + 64 + 240].split(b'\0')[0])
if args:
    g.write(base, args[0].encode().ljust(64, b'\0')); g.write(base + 64, args[1].encode() + b'\0')
    g.write(hdr + 190, struct.pack('<H', 1)); print('set')
