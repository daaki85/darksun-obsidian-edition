# The old helpers' source (obsidian-edition before the move) in OLD: git archive <base> obsidian-edition/dos | tar -x -C /tmp/mp/old --strip-components=2
"""Old (obsidian-edition a468b74b) and new helpers run KIT_FORBIDS (KIT_FORBIDS_ONE), NS_SETUP and SCROLL_LEARN on the
same game memory and registers: same registers, flags, game memory and helper variables. A part is named to run it
alone (sl-kits, sl-spells, wake-kits, wake-scrolls); none, all."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module; globals().update(vars(import_module('2026-12-20-helper-room-equiv-lib')))
from collections import Counter
SHEET_SEG, TYPES_SEG, KNOWN = 0x2000, 0x2400, 0x3D62 - 0x47E0   # (clear of the helper, the stack and DS)
parts = sys.argv[1:] or ['sl-kits', 'sl-spells', 'wake-kits', 'wake-scrolls']
def w(mem, seg, off, v): struct.pack_into('<H', mem, seg * 16 + off, v & 0xFFFF)
def tally(label, entry, cases, a, regs, prep, key, **kw):
    print(' ', label, dict(Counter(key(run(NEW + a, entry, s, regs(random.Random(s)), prep, **kw)[0]) for s in range(cases))))

# KIT_FORBIDS_ONE: each kit (AL), item type (DX), hand, spec and half-giant's rule; a sheet of real classes and levels,
# item type records of real flags
def kits(a, size, types_at, sheet_race, classes, levels):
    def prep(mem, sym, rnd):
        T = TSR * 16
        struct.pack_into('<HH', mem, GDS * 16 + types_at, 0, TYPES_SEG)
        for t in range(160):
            at = TYPES_SEG * 16 + t * size
            for off in FLAG_BYTES[a]:
                mem[at + off] = rnd.choice([0, 1, 2, 4, 0x10, 0x11, 0x40, 0x41, 0x80, 0x81, 0xC1, rnd.getrandbits(8)])
        s = SHEET_SEG * 16
        mem[s + sheet_race] = rnd.choice([1, 2, 3, 4, 5, 5, 6, 7])
        for i in range(3):
            mem[s + classes + i] = rnd.randrange(0, 19) if i == 0 or rnd.random() < 0.5 else 0
            mem[s + levels + i] = rnd.randrange(0, 21)
        w(mem, TSR, sym['kit_where'], rnd.randrange(3))
        w(mem, TSR, sym['rules'], rnd.getrandbits(16)); w(mem, TSR, sym['rules_hi'], rnd.getrandbits(16) | 1)
        mem[T + sym['kf_spec']] = rnd.random() < 0.3
        mem[T + sym['kf_off_hand']] = rnd.random() < 0.3
    def regs(rnd):
        g = {k: rnd.getrandbits(16) for k in ('CX', 'SI', 'DI', 'FS')}
        g.update(AX=rnd.randrange(0, 40) | rnd.getrandbits(8) << 8, BX=0, ES=SHEET_SEG, DX=rnd.randrange(0, 160))
        return g
    v = [(n, 1) for n in ('kf_sphere', 'kf_chosen', 'cu_kind', 'cu_flags', 'cu_mat')]
    compare(a + ' KIT_FORBIDS_ONE', a, 'kit_forbids_one', 1500, regs, prep, vars=v)
    tally('forbidden:', 'kit_forbids_one', 400, a, regs, prep, lambda o: bool(o['FLAGS'] & 1))
    tally('a specialized kind:', 'kit_forbids_one', 400, a, regs, prep, lambda o: o['kf_chosen'][0], vars=v)
FLAG_BYTES = {'dsclog.asm': (0, 8, 0x0F), 'dsclog2.asm': tuple(range(0, 0x14))}
if 'sl-kits' in parts:
    kits('dsclog.asm', 0x14, equ(NEW + 'dsclog.asm', 'ITEM_TYPES'), 0x18, 0x21, 0x24)
if 'wake-kits' in parts:
    e = lambda n: equ(NEW + 'dsclog2.asm', n)
    kits('dsclog2.asm', e('CU_TYPE_SIZE'), e('ITEM_TYPES_PTR'), e('SH_RACE'), e('SH_CLASSES'), e('SH_LEVELS'))

if 'sl-spells' in parts:
    def prep_ns(mem, sym, rnd):
        T = TSR * 16
        mem[T + sym['rules']] = rnd.getrandbits(8) | (32 if rnd.random() < 0.8 else 0)
        mem[T + sym['ns_state']] = rnd.choice([0xFF, rnd.getrandbits(8), mem[T + sym['rules']] & 32])
        mem[T + sym['seg_moved']] = rnd.randrange(2)
        w(mem, TSR, sym['objects_on'], rnd.randrange(2))
        w(mem, TSR, sym['area_seg'], rnd.choice([0, 0x2800]))
    regs = lambda rnd: {k: rnd.getrandbits(16) for k in ('AX', 'BX', 'CX', 'DX', 'SI', 'DI', 'BP', 'ES', 'FS')}
    compare('dsclog.asm NS_SETUP', 'dsclog.asm', 'ns_setup', 300, regs, prep_ns, vars=[('ns_state', 1)], flags_mask=0)

if 'wake-scrolls' in parts:
    a = 'dsclog2.asm'
    S = lambda n: equ(NEW + a, n)
    def prep_scroll(mem, sym, rnd):
        struct.pack_into('<HHHH', mem, GDS * 16 + S('SHEETS_PTR'), 0, SHEET_SEG, 0, TYPES_SEG)  # (CREATURES_PTR after it)
        who = rnd.choice([0, 1, 2, 3, 3, 9])
        w(mem, GDS + 0x3E71 - 0x47E0, S('USE_WHO_OFF'), who)
        for m in range(10):
            mem[TYPES_SEG * 16 + m * 0x31 + 0x1C] = rnd.randrange(3, 27)
            w(mem, TYPES_SEG, m * 0x31 + 4, m)
            for i in range(3):
                mem[SHEET_SEG * 16 + m * S('SHEET_SIZE') + S('SH_CLASSES') + i] = rnd.choice([11, 18, 17, 0, 3])
                mem[SHEET_SEG * 16 + m * S('SHEET_SIZE') + S('SH_LEVELS') + i] = rnd.randrange(1, 21)
        starts = sorted(rnd.sample(range(1, 115), 9))
        for i, v in enumerate(starts): mem[GDS * 16 + 0x656 + 2 + i] = v
        for i in range(15 * 10): mem[(GDS + KNOWN) * 16 + 0x39C + i] = rnd.getrandbits(8) & rnd.getrandbits(8) & rnd.getrandbits(8)
        w(mem, SSEG, 0x1100 - 4, rnd.randrange(0, 125))
        w(mem, TSR, sym['rules'], rnd.getrandbits(16) | 256)
        w(mem, TSR, sym['rules_hi'], rnd.getrandbits(16) | (4 if rnd.random() < 0.9 else 0) | 1)
        mem[TSR * 16 + sym['learn_msg']] = 0
    def regs(rnd):
        g = {k: rnd.getrandbits(16) for k in ('CX', 'DX', 'SI', 'DI', 'FS')}
        g.update(AX=0 if rnd.random() < 0.9 else 1, BX=rnd.randrange(0, 60), ES=GDS + KNOWN, BP=0x1100)
        return g
    v = [('learn_seq', 2), ('learn_who', 1), ('learn_spell', 1), ('learn_int', 1), ('learn_chance', 1), ('learn_roll', 1),
         ('learn_result', 1), ('learn_msg', 1), ('learn_es', 2), ('learn_bx', 2), ('learn_mask', 1), ('learn_read', 1),
         ('learn_read_chance', 1), ('learn_spell_hi', 1), ('learnt_tries', 2)]
    compare(a + ' SCROLL_LEARN', a, 'scroll_learn', 240, regs, prep_scroll, frame='int', vars=v)
    tally('AX, message:', 'scroll_learn', 100, a, regs, prep_scroll, lambda o: (o['AX'], o['learn_msg'][0]), frame='int', vars=v)
