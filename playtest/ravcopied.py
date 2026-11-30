"""ravcopied.py: which of the Loader's copies the running sequel ($WORK/rav.pid) has opened: DSCLOG2's COPIED word
(its header's +146), each bit named from dos/dsclog2.asm's COPIES table (the game file and the copy it was sent to).
  python3 ravcopied.py [FILE]   every copy, opened or not; with FILE (as RGN045.GFF) exit status 1 unless it was opened"""
import argparse, os, re, struct, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
ASM = os.path.join(PT, '..', 'obsidian-edition', 'dos', 'dsclog2.asm')


def table():
    """[(game file, copy path, bit)] from the asm's COPIES table and the paths in its tail."""
    src = open(ASM, encoding='latin-1').read()
    paths = dict(re.findall(r"^(\w+_copy) db '([^']+)'", src, re.M))
    return [(name, paths.get(label, '?'), int(bit))
            for name, label, bit in re.findall(r"db \d+, '([\w.]+)'\s+dw (\w+_copy), (\d+)", src)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('file', nargs='?')
    a = ap.parse_args()
    g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
    seg = struct.unpack('<H', g.read(0xF5 * 4 + 2, 2))[0]
    copied = struct.unpack('<H', g.read(seg * 16 + 146, 2))[0]
    rows = table()
    for name, path, bit in rows:
        print(f"{name:13} -> {path:17} bit {bit:4}  {'opened' if copied & bit else '-'}")
    if a.file:
        hit = [bit for name, _, bit in rows if name.upper() == a.file.upper()]
        sys.exit(0 if hit and copied & hit[0] else 1)


if __name__ == '__main__':
    main()
