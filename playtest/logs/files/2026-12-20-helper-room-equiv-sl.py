import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from importlib import import_module; globals().update(vars(import_module('2026-12-20-helper-room-equiv-lib')))
A = 'dsclog.asm'
WHIRL_OBJECT, MAP_THINGS = 8433, 0x6694
def prep_whirl(mem, sym, rnd):
    t = TSR * 16 + sym['wt_table']
    for k in range(4):
        thing = rnd.choice([0xFFFF, rnd.randrange(0, 200)])
        struct.pack_into('<HHH', mem, t + 10 * k, thing, rnd.randrange(0, 2000), rnd.randrange(0, 2000))
        if thing != 0xFFFF and rnd.random() < 0.7:
            struct.pack_into('<H', mem, GDS * 16 + MAP_THINGS + thing * 32 + 0x1A, WHIRL_OBJECT)
    struct.pack_into('<H', mem, 0x46C, rnd.randrange(0, 0x10000))
    struct.pack_into('<H', mem, TSR * 16 + sym['wt_turned'], rnd.randrange(0, 0x10000))
    mem[TSR * 16 + sym['d_dirty']] = rnd.randrange(2)
WV = [('wt_table', 40), ('wt_turned', 2), ('d_now', 2), ('d_dirty', 1), ('d_x0', 2), ('d_x1', 2), ('d_y0', 2), ('d_y1', 2)]
regs = lambda rnd: {k: rnd.getrandbits(16) for k in ('AX', 'BX', 'CX', 'DX', 'SI', 'DI', 'BP', 'ES', 'FS')}
a, b = compare('SL WHIRL_TICK', A, 'whirl_tick', 200, regs, prep_whirl, stop=['dust_nudge'], vars=WV, flags_mask=0)
ends = {}
for seed in range(200):
    o = run(NEW + A, 'whirl_tick', seed, regs(random.Random(seed)), prep_whirl, stop=['dust_nudge'], vars=WV, flags_mask=0)[0]
    ends[o['end']] = ends.get(o['end'], 0) + 1
print('  new build ended at:', ends)

def prep_ns(mem, sym, rnd):
    mem[TSR * 16 + sym['rules']] = rnd.getrandbits(8) | (32 if rnd.random() < 0.8 else 0)
    mem[TSR * 16 + sym['ns_state']] = rnd.getrandbits(8)
    mem[TSR * 16 + sym['seg_moved']] = rnd.randrange(2)
    struct.pack_into('<H', mem, TSR * 16 + sym['objects_on'], rnd.randrange(2))
compare('SL NS_SETUP', A, 'ns_setup', 120, regs, prep_ns, vars=[('ns_state', 1)])

# EF_KIND_TEXT: the new copy's text is the old table's name, other registers kept
for si in range(22):
    o, _, mo, so = run(OLD + A, 'ef_kind_text', 1, {'SI': si, 'AX': 0x1111, 'CX': 0x2222, 'DI': 0x3333, 'ES': 0x4444}, lambda *x: None)
    n, _, mn, sn = run(NEW + A, 'ef_kind_text', 1, {'SI': si, 'AX': 0x1111, 'CX': 0x2222, 'DI': 0x3333, 'ES': 0x4444}, lambda *x: None)
    text = lambda mu, s: bytes(mu.mem_read(TSR * 16 + s, 24)).split(b'\0')[0]
    assert text(mo, o['SI']) == text(mn, n['SI']), (si, text(mo, o['SI']), text(mn, n['SI']))
    for k in ('AX', 'CX', 'DI', 'ES', 'BX', 'DX', 'BP', 'SP', 'DS', 'FS'):
        assert o[k] == n[k], (si, k)
print('SL EF_KIND_TEXT: all 22 names the same, e.g.', text(mn, n['SI']))
