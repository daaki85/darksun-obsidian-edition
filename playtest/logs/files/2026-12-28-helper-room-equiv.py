"""Old (claude/next-release 88234a08b) and new helpers run the routines this branch moved to the tails on the same random
game memory and registers: same registers, flags, game memory and helper variables (each read where its build keeps it).
OLD: git archive 88234a08b obsidian-edition/dos | tar -x -C /tmp/mp/old --strip-components=2"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module; globals().update(vars(import_module('2026-12-20-helper-room-equiv-lib')))
import struct, random
from test_tail_reads import build as sections
WHERE = {}
def where(folder, a, name):
    key = folder + a
    if key not in WHERE:
        syms = sections(a, folder)[1]
        exe, flat = build(folder + a)
        paras = flat['TAIL_PARAS'] if 'TAIL_PARAS' in flat else struct.unpack_from('<H', exe, struct.unpack_from('<H', exe, 8)[0] * 16 + 1836)[0]
        WHERE[key] = syms, paras
    syms, paras = WHERE[key]
    sec, *off = syms[name]
    return TSR * 16 + (paras * 16 if sec.startswith('tail') else 0) + off[-1]
def one(folder, a, entry, seed, regs, prep, vars, extra=None):
    def p(mem, sym, rnd):
        prep(lambda n, v: mem.__setitem__(slice(where(folder, a, n), where(folder, a, n) + len(v)), v), mem, rnd)
    out, changed, mu, sym = run(folder + a, entry, seed, regs, p)
    for n, size in vars: out[n] = bytes(mu.mem_read(where(folder, a, n), size))
    if extra: out['extra'] = extra(mu, folder, a)
    return out, changed
def same(label, a, entry, cases, regs, prep, vars, extra=None, fix=None):
    moved = 0
    for seed in range(cases):
        g = regs(random.Random(seed))
        x, y = one(OLD, a, entry, seed, g, prep, vars, extra), one(NEW, a, entry, seed, g, prep, vars, extra)
        ox, oy = x[0], y[0]
        assert oy['GS'] == ox['GS'] == 0x1234
        if fix: fix(x, y)
        assert ox == oy, (label, seed, str({k: (ox[k], oy[k]) for k in ox if ox[k] != oy[k]})[:400])
        assert x[1] == y[1], (label, seed, 'memory')
        assert ox['end'] == 'ret', ox['end']
        moved += bool(x[1]) or bool(ox.get('extra') and ox['extra'][2]) or any(isinstance(v, bytes) and any(v) for v in ox.values())
    print(f'{label}: the same in {cases} cases ({moved} did something)')
def noflags(x, y):  # (nothing marked: the flags as they came, which TAIL_GO, its way there, changes; the caller sets its own)
    x[0].pop('FLAGS'); y[0].pop('FLAGS')
w = lambda mem, seg, off, *v: struct.pack_into('<%dH' % len(v), mem, seg * 16 + off, *[i & 0xFFFF for i in v])
anyreg = lambda rnd: {k: rnd.getrandbits(16) for k in ('AX', 'BX', 'CX', 'DX', 'SI', 'DI', 'ES', 'FS')}
E1 = lambda a, n: int(re.search(r'^' + n + r'\s+equ\s+([^;\n]+)', open(NEW + a).read(), re.M).group(1), 0)

# FORMATION_MARK, FORMATION_UNMARK (SL): a map of tiles, things round the leader
a = 'dsclog.asm'
def formation(put, mem, rnd):
    things, stride, tiles, draw = 0x6694, 32, 0x2000, 0x2800
    w(mem, GDS, 0x556, 0 if rnd.random() < .95 else 0, tiles if rnd.random() < .95 else 0); w(mem, GDS, 0x6690, 0, draw)
    lead = rnd.randrange(4); w(mem, GDS - (0x4356 - 0x3781), 0x369, lead)
    lx, ly = rnd.randrange(40, 2000), rnd.randrange(40, 1500)
    for t in range(0x140):
        at = GDS * 16 + things + t * stride
        mem[at] = 0 if rnd.random() < .8 else 0xA0
        n = 0xFFFF if rnd.random() < .1 else rnd.randrange(600)
        struct.pack_into('<H', mem, at + 1, n)
        near = rnd.random() < .1 or t == lead
        struct.pack_into('<hh', mem, at + 9, lx + rnd.randrange(-140, 140) * (t != lead) if near else rnd.randrange(2100), ly + rnd.randrange(-140, 140) * (t != lead) if near else rnd.randrange(1600))
        mem[(GDS - (0x4356 - 0x3972)) * 16 + 0xC36 + t * 3] = rnd.randrange(3)
    for n in range(600): mem[draw * 16 + n * 8 + 5] = 4 if rnd.random() < .8 else 0
    for i in range(128 * 98): mem[tiles * 16 + i] = rnd.getrandbits(8) & (0xFF if rnd.random() < .1 else 0xBF)
    put('fm_count', b'\0\0')
FM = [('fm_count', 2), ('fm_lx', 2), ('fm_ly', 2), ('fm_draw', 2)]
same('SL FORMATION_MARK', a, 'formation_mark', 150, anyreg, formation, FM)
def marked(put, mem, rnd):
    formation(put, mem, rnd); n = rnd.randrange(17)
    put('fm_count', struct.pack('<H', n)); put('fm_offs', struct.pack('<16H', *rnd.sample(range(12544), 16)))
same('SL FORMATION_UNMARK', a, 'formation_unmark', 100, anyreg, marked, FM + [('fm_offs', 32)], fix=noflags)

# SEG_MOVE (SL): DOS's 62h a stub; the segment table right or not
STUB, LOAD, T = 0x8F00, 0x6000, 0x4137
def segs(put, mem, rnd):
    mem[STUB * 16:STUB * 16 + 4] = bytes([0xBB]) + struct.pack('<H', LOAD - 16) + b'\xCF'
    put('old21', struct.pack('<HH', 0, STUB)); put('seg_moved', bytes([rnd.random() < .1]))
    for sel, seg, size in ((0x3B0, 0x3CB4, 0x18B0), (0x3B8, 0x3E3F, 0x60), (0x3C0, 0x3E45, 0x192), (0x3A8, 0x3C81, 45 * 18)):
        w(mem, LOAD + T, sel, LOAD + seg + (rnd.random() < .02), size + (rnd.random() < .02))
def table(mu, folder, a):
    spaces = [bytes(mu.mem_read(where(folder, a, n), s)) for n, s in (('seg_space', 512), ('area_space', 49 * 18))]
    base = (where(folder, a, 'seg_space') // 16, where(folder, a, 'area_space') // 16)
    seg = lambda s: struct.unpack('<H', mu.mem_read((LOAD + T) * 16 + s, 2))[0]
    moved = mu.mem_read(where(folder, a, 'seg_moved'), 1)[0]
    return (spaces, moved, [seg(0x3B8) - base[0], seg(0x3C0) - base[0], seg(0x3A8) - base[1], struct.unpack('<H', mu.mem_read(where(folder, a, 'area_seg'), 2))[0] - base[1]] if moved and seg(0x3A8) - LOAD not in (0x3C81, 0x3C82) else 0)
def pointers(x, y):  # (the table's own segments, compared from the buffers' place in EXTRA: the tail's code is longer)
    for s in (0x3B8, 0x3C0, 0x3A8):
        for i in range(2):
            at = (LOAD + T) * 16 + s + i; x[1].pop(at, None); y[1].pop(at, None)
same('SL SEG_MOVE', a, 'seg_move', 300, anyreg, segs, [], table, pointers)

# DSCLOG2's
a = 'dsclog2.asm'
FARSEG = 0x2000
D = [('d_blocks', 36)] + [(n, 2) for n in ('d_rx', 'd_ry', 'd_dens', 'd_core', 'd_yy', 'd_ey', 'd_xmax')] + [('d_extab', 24), ('d_thrcore', 24), ('d_built', 1)]
same('Wake DUST_BUILD', a, 'dust_build', 20, anyreg, lambda put, mem, rnd: put('far_seg', struct.pack('<H', FARSEG)), D)
def union(put, mem, rnd):
    put('d_dirty', bytes([rnd.random() < .9]))
    cx, cy = rnd.randrange(1700), rnd.randrange(1300)
    src = open(NEW + a).read()
    w(mem, GDS, E1(a, 'CAM_X'), cx); w(mem, GDS, E1(a, 'CAM_Y'), cy)
    x, y = rnd.randrange(-60, 360), rnd.randrange(-60, 240)
    for n, v in (('d_x0', cx + x), ('d_x1', cx + x + rnd.randrange(80)), ('d_y0', cy + y), ('d_y1', cy + y + rnd.randrange(60))): put(n, struct.pack('<H', v & 0xFFFF))
    w(mem, SSEG, 0x1100 - 0x12, rnd.randrange(200), rnd.randrange(200), rnd.randrange(320), rnd.randrange(320))
same('Wake DUST_UNION', a, 'dust_union', 1500, anyreg, union, [('d_dirty', 1)])
def pages(put, mem, rnd):
    seg = GDS - DG + PG
    for p in range(8):
        w(mem, seg, 0xC04 + p * 2, 0x40 if p and rnd.random() < .5 else 0)
        w(mem, seg, 4 + p * 2, rnd.randrange(p) * 2 if p and struct.unpack_from('<H', mem, seg * 16 + 0xC04 + p * 2)[0] else 0xA000 + p)
from test_dsclog_room import build_map
eq = build_map('dsclog2.asm')[1]; DG, PG = eq['DGROUP'], eq['PAGES_SEG']
same('Wake PAGE_SETUP', a, 'page_setup', 400, lambda r_: dict(anyreg(r_), BX=r_.randrange(8)), pages,
     [(n, 2) for n in ('game_ds', 'clip_x0', 'clip_y0', 'clip_x1', 'clip_y1', 'v_seg', 'v_y0', 'v_x0', 'v_row')])
