# hostbase.py: connect(pid): the game's memory as live.py's connect, and when its search finds no BIOS
# date at FFFF5h (DOSBox 0.74-3, 2026-11-30: 16 bytes written over F000:FFF0 once the game ran, so
# dsloader's search for "01/01/92" found nothing), the guest's RAM found by DSCLOG's or DSCLOG2's header
# in DOSBox's memory instead (the header's own segment from its +1834 and +1836).
import argparse, struct
from dsloader.__main__ import connect as _connect


def host_base(pid):
    """The host address of the guest's address 0: the first header (of DSCLOG or DSCLOG2) whose
    guest RAM checks out (640 KB of base memory at 0:0413h; a copy of the program elsewhere in
    DOSBox's memory, the file as read, has none)."""
    with open('/proc/%d/mem' % pid, 'rb') as f:
        for line in open('/proc/%d/maps' % pid):
            a, b = (int(x, 16) for x in line.split()[0].split('-'))
            if not (1 << 20) <= b - a <= (1 << 28):
                continue
            try:
                f.seek(a)
                d = f.read(b - a)
            except OSError:
                continue
            for mark in (b'DSCLOGvf', b'DSCLOG2'):
                i = d.find(mark)
                while i >= 0:
                    seg = struct.unpack_from('<H', d, i + 1834)[0] - struct.unpack_from('<H', d, i + 1836)[0]
                    base = a + i - seg * 16
                    if a <= base and base + 0x415 <= b and struct.unpack_from('<H', d, base - a + 0x413)[0] == 640:
                        return base
                    i = d.find(mark, i + 1)
    return None


def connect(pid):
    try:
        return _connect(argparse.Namespace(pid=pid, host_base=None))
    except Exception:
        base = host_base(pid)
        if base is None:
            raise
        return _connect(argparse.Namespace(pid=pid, host_base=str(base)))
