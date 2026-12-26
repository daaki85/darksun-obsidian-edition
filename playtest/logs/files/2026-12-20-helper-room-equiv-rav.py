import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from importlib import import_module; globals().update(vars(import_module('2026-12-20-helper-room-equiv-lib')))
A = 'dsclog2.asm'
regs16 = lambda rnd, *ks: {k: rnd.getrandbits(16) for k in ks}
def w(mem, seg, off, v): struct.pack_into('<H', mem, seg * 16 + off, v & 0xFFFF)

# WC_ARCHER
def ptrs(mem, rnd):
    for at in (0x19C1, 0x19C5, 0x19C9):   # (the game's far pointers: kept off the helper's image)
        struct.pack_into('<HH', mem, GDS * 16 + at, rnd.getrandbits(15), rnd.randrange(0x1000, 0x3000))
def prep_wc(mem, sym, rnd):
    ptrs(mem, rnd)
    w(mem, SSEG, 0x1100 - 0x18, rnd.choice([3, 10, 38, rnd.getrandbits(16)]))
    if rnd.random() < 0.7:
        di = struct.unpack_from('<H', mem, SSEG * 16 + 0x0F00)[0]  # (unused)
def regs_wc(rnd):
    g = regs16(rnd, 'AX', 'BX', 'CX', 'DX', 'ES', 'FS')
    g.update(SI=rnd.choice([rnd.randrange(0, 300), 0xFFFF]), DI=rnd.randrange(0, 420), BP=0x1100)
    return g
def prep_wc2(mem, sym, rnd):
    prep_wc(mem, sym, rnd)
    for di in range(0, 420):
        if rnd.random() < 0.5:
            mem[(GDS + 0x3F49 - 0x47E0) * 16 + 0x0C33 + di * 3] = 2
            w(mem, GDS + 0x3F49 - 0x47E0, 0x0C33 + di * 3 + 1, rnd.randrange(0, 8))
V_WC = [('arrows_cast', 2), ('arrows_foe', 2), ('wc_archer_is', 2)]
compare('Wake WC_ARCHER', A, 'wc_archer', 300, regs_wc, prep_wc2, vars=V_WC)
cast = 0
for seed in range(300):
    o = run(NEW + A, 'wc_archer', seed, regs_wc(random.Random(seed)), prep_wc2, vars=V_WC)[0]
    cast += o['arrows_cast'] != b'\0\0' or o['arrows_foe'] != b'\0\0'
print('  cases that reached a caster:', cast)

# PSI_ASK
def prep_psi(mem, sym, rnd):
    T = TSR * 16
    for v in ('psi_keep', 'psi_due', 'psi_isp', 'psi_disc'):
        mem[T + sym[v]] = rnd.choice([0, rnd.randrange(1, 8)])
    w(mem, TSR, sym['psi_n'], rnd.randrange(0, 34))
    for i in range(34):
        mem[T + sym['psi_defs'] + i] = rnd.randrange(0, 34)
    mem[(GDS + 0x47B0 - 0x47E0) * 16 + 0x61] = 0xCB      # (the game's pop-up: a RETF)
    mem[GDS * 16 + 0x43EC] = rnd.randrange(0, 10)
def regs_psi(rnd):
    g = regs16(rnd, 'AX', 'BX', 'CX', 'DX', 'DI', 'ES', 'FS', 'BP')
    g['SI'] = rnd.randrange(0, 6)
    return g
V_PSI = [('psi_kept', 2), ('psi_asks', 2), ('psi_filled', 2), ('psi_mode', 1)]
compare('Wake PSI_ASK', A, 'psi_ask', 300, regs_psi, prep_psi, vars=V_PSI)

# TOME_READ (an interrupt's handler: back through IRET to the game's IP, moved by TM_USE or TM_SHOW)
def prep_tome(mem, sym, rnd):
    ptrs(mem, rnd)
    w(mem, SSEG, 0x1100 - 4, 318 if rnd.random() < 0.8 else rnd.getrandbits(16))
def regs_tome(rnd):
    g = regs16(rnd, 'AX', 'BX', 'CX', 'DX', 'SI', 'ES', 'FS')
    g.update(DI=21446 if rnd.random() < 0.8 else rnd.getrandbits(16), BP=0x1100)
    return g
compare('Wake TOME_READ', A, 'tome_read', 300, regs_tome, prep_tome, frame='int', vars=[('tomes_read', 2)])
ends = {}
for seed in range(300):
    o = run(NEW + A, 'tome_read', seed, regs_tome(random.Random(seed)), prep_tome, frame='int', vars=[('tomes_read', 2)])[0]
    ends[o['end'], o['tomes_read'] != b'\0\0'] = ends.get((o['end'], o['tomes_read'] != b'\0\0'), 0) + 1
print('  new build ended at (way back, a tome read):', ends)

# EF_KIND_TEXT: the old build had none; its table's names, as the old callers read them
exe, so = build(OLD + A)
img = exe[struct.unpack_from('<H', exe, 8)[0] * 16:]
for si in range(22):
    p = struct.unpack_from('<H', img, so['ef_kinds'] + 2 * si)[0]
    want = img[p:].split(b'\0')[0]
    n, _, mn, sn = run(NEW + A, 'ef_kind_text', 1, {'SI': si, 'AX': 0x1111, 'CX': 0x2222, 'DI': 0x3333, 'FS': 0x4444}, lambda *x: None)
    got = bytes(mn.mem_read(TSR * 16 + n['SI'], 24)).split(b'\0')[0]
    assert got == want, (si, got, want)
    assert (n['AX'], n['CX'], n['DI'], n['FS']) == (0x1111, 0x2222, 0x3333, 0x4444)
print('Wake EF_KIND_TEXT: all 22 names as the old table had them, e.g.', got)
