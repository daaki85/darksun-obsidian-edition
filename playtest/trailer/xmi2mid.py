"""Convert a single-sequence XMI (Miles XMIDI) to a type-0 standard MIDI file."""
import struct, sys

def varlen(b):
    out = [b & 0x7f]; b >>= 7
    while b: out.append(0x80 | (b & 0x7f)); b >>= 7
    return bytes(reversed(out))

def find(data, tag, start=0):
    i = data.find(tag, start)
    if i < 0: raise SystemExit('no ' + tag.decode())
    return i

def convert(data):
    i = find(data, b'EVNT'); n, = struct.unpack('>I', data[i+4:i+8]); ev = data[i+8:i+8+n]
    p = 0; t = 0; events = []  # (time, order, bytes)
    seq = 0
    tempo_set = False
    while p < len(ev):
        # delay: bytes < 0x80 summed
        while p < len(ev) and ev[p] < 0x80:
            t += ev[p]; p += 1
        if p >= len(ev): break
        st = ev[p]; p += 1
        hi = st & 0xf0
        if st == 0xff:
            typ = ev[p]; p += 1
            ln = 0
            while True:
                c = ev[p]; p += 1; ln = (ln << 7) | (c & 0x7f)
                if c < 0x80: break
            body = ev[p:p+ln]; p += ln
            if typ == 0x2f: break
            if typ == 0x51:
                continue  # XMI plays at a fixed 120 ticks a second
            events.append((t, seq, bytes([0xff, typ]) + varlen(ln) + body)); seq += 1
        elif st in (0xf0, 0xf7):
            ln = 0
            while True:
                c = ev[p]; p += 1; ln = (ln << 7) | (c & 0x7f)
                if c < 0x80: break
            body = ev[p:p+ln]; p += ln
            events.append((t, seq, bytes([st]) + varlen(ln) + body)); seq += 1
        elif hi == 0x90:
            note, vel = ev[p], ev[p+1]; p += 2
            dur = 0
            while True:
                c = ev[p]; p += 1; dur = (dur << 7) | (c & 0x7f)
                if c < 0x80: break
            events.append((t, seq, bytes([st, note, vel]))); seq += 1
            events.append((t + dur, seq, bytes([0x80 | (st & 0xf), note, 0]))); seq += 1
        elif hi in (0xc0, 0xd0):
            events.append((t, seq, bytes([st, ev[p]]))); p += 1; seq += 1
        else:
            events.append((t, seq, bytes([st, ev[p], ev[p+1]]))); p += 2; seq += 1
    events.sort(key=lambda e: (e[0], e[1]))
    trk = bytearray(); last = 0
    # XMI ticks are 120 Hz; with tempo 500000 us/qn, division 60 gives 120 ticks/s.
    if not tempo_set:
        trk += varlen(0) + b'\xff\x51\x03' + (500000).to_bytes(3, 'big')
    for tm, _, b in events:
        trk += varlen(tm - last) + b; last = tm
    trk += varlen(0) + b'\xff\x2f\x00'
    div = 60
    return b'MThd' + struct.pack('>IHHH', 6, 0, 1, div) + b'MTrk' + struct.pack('>I', len(trk)) + trk

if __name__ == '__main__':
    open(sys.argv[2], 'wb').write(convert(open(sys.argv[1], 'rb').read()))
