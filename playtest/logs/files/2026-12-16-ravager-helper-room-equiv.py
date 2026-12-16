"""Old and new DSCLOG2 run PROT_SCAN, CON_SHARE and WS_BUILD on the same random game memory: same results."""
import sys, os, random, struct
sys.path.insert(0, '/home/user/darksun-obsidian-edition/obsidian-edition/tests')
from test_dsclog_drawing import build
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INTR
from unicorn import x86_const as r
TSR = 0xA000; GDS = 0x5000; FSEG = 0x7000; STK = 0x3800; HLT_SEG = 0x0F00
VARS = {'prot_scan': ['p_flags','p_ring','p_ring2','p_cloak','p_robe','p_boots','p_girdle','p_amulet','p_gear','p_creature'],
        'con_share': ['mc_total','mc_count','mc_con_score'], 'ws_build': ['lit_most','best_d','best_c','lit_sum']}
SIZES = {'best_d': 4}
import re
SRC = open('/home/user/darksun-obsidian-edition/obsidian-edition/dos/dsclog2.asm').read()
PTRS = [int(re.search(r'^' + n + r'\s+equ\s+(0x[0-9A-Fa-f]+|\d+)', SRC, re.M).group(1), 0)
        for n in ('CREATURES_PTR', 'SHEETS_PTR', 'ITEMS_PTR', 'ITEM_TYPES_PTR')]
print('pointers at DS:', [hex(x) for x in PTRS])
def run(asm, name, seed, regs, rules, equip=None):
    exe, sym = build(asm)
    image = exe[struct.unpack_from('<H', exe, 8)[0] * 16:]
    rnd = random.Random(seed)
    mem = bytearray(rnd.getrandbits(8) for _ in range(0x110000))
    mu = Uc(UC_ARCH_X86, UC_MODE_16); mu.mem_map(0, 0x110000)
    mem[TSR*16:TSR*16+len(image)] = image
    mem[HLT_SEG*16] = 0xF4
    # far pointers in the game's DS into the 1 MB, kept below the helper and away from the stack
    _, eq = build(asm, equs=True) if False else (None, None)
    for ptr in PTRS:
        struct.pack_into('<HH', mem, GDS*16 + ptr, rnd.getrandbits(16), rnd.randrange(0x2000, 0x8000))
    if equip is not None:   # (Codex's control: a +3 cloak of protection chained to elven boots, creature EQUIP)
        lin = lambda at: (lambda off, seg: seg * 16 + off)(*struct.unpack_from('<HH', mem, GDS*16 + at))
        cr, items = lin(PTRS[0]) + equip * 0x31, lin(PTRS[2])
        for k in (8, 10, 12):
            struct.pack_into('<H', mem, cr + k, 5 if k == 8 else 9999)
        fighters = (GDS + 0x3F49 - 0x47E0) * 16 + 0x0C33 + 5 * 3
        struct.pack_into('<BH', mem, fighters, 1, 7)
        for i, (typ, slot, plus, nxt) in ((7, (103, 12, 3, 8)), (8, (122, 13, 0, 9999))):
            at = items + i * 0x17
            struct.pack_into('<H', mem, at + 0x04, nxt); struct.pack_into('<H', mem, at + 0x0A, typ)
            mem[at + 0x13] = slot; mem[at + 0x16] = plus; struct.pack_into('<H', mem, at + 0x10, 0)
            struct.pack_into('<H', mem, at, 0)
    mu.mem_write(0, bytes(mem))
    for p in ('rules', 'rules_hi'):
        mu.mem_write(TSR*16 + sym[p], struct.pack('<H', rules))
    sp = 0x200
    mu.mem_write(STK*16 + sp - 4, struct.pack('<HH', 0, HLT_SEG))  # (a far way back unused)
    mu.mem_write(STK*16 + sp - 2, struct.pack('<H', 0))
    # near call from the segment: push a return to a HLT placed in the segment's own spare byte? use the stack word
    ret_off = sym['image_end'] - 1 if False else None
    stub = 0xFFF0  # (the segment's last bytes, past IMAGE_END: free room; a HLT there)
    mu.mem_write(TSR*16 + stub, b'\xF4')
    sp -= 2; mu.mem_write(STK*16 + sp, struct.pack('<H', stub))
    for k, v in regs.items(): mu.reg_write(getattr(r, 'UC_X86_REG_' + k), v)
    mu.reg_write(r.UC_X86_REG_CS, TSR); mu.reg_write(r.UC_X86_REG_DS, GDS); mu.reg_write(r.UC_X86_REG_SS, STK)
    mu.reg_write(r.UC_X86_REG_SP, sp); mu.reg_write(r.UC_X86_REG_FS, FSEG)
    mu.reg_write(r.UC_X86_REG_GS, 0x1234)
    mu.emu_start(TSR*16 + sym[name], TSR*16 + stub, count=20_000_000)
    assert mu.reg_read(r.UC_X86_REG_CS)*16 + mu.reg_read(r.UC_X86_REG_IP) == TSR*16 + stub, 'did not come back'
    out = {k: mu.reg_read(getattr(r, 'UC_X86_REG_' + k)) for k in ('AX','BX','CX','DX','SI','DI','BP','SP','DS','ES','FS','GS')}
    for v in VARS[name]:
        out[v] = bytes(mu.mem_read(TSR*16 + sym[v], SIZES.get(v, 2 if v in ('p_creature','mc_total','mc_count','lit_most','lit_sum') else 1)))
    after = bytes(mu.mem_read(0, 0x110000))
    lo, hi = TSR*16, TSR*16 + len(image)
    changed = [a for a in range(0, 0x110000, 1) if (a < lo or a >= hi) and not (STK*16 <= a < STK*16+0x200) and after[a] != mem[a]] if name != 'ws_build' else None
    if name == 'ws_build':
        changed = after[FSEG*16:FSEG*16+0x10000]  # (the far block: DARK)
    return out, changed
def main():
    old, new = '/tmp/mp/old/dsclog2.asm', '/home/user/darksun-obsidian-edition/obsidian-edition/dos/dsclog2.asm'
    n = 0
    hit = {}
    for creature in (0, 3, 39):   # (Codex's review of #981: one equipped case each, so a broken item walk shows)
        regs = {'AX': 1, 'BX': 2, 'CX': 3, 'BP': 4, 'DI': 5, 'ES': 6, 'DX': creature, 'SI': 7}
        a = run(old, 'prot_scan', 1000 + creature, regs, 0xFFFF, creature)
        b = run(new, 'prot_scan', 1000 + creature, regs, 0xFFFF, creature)
        ra, rb = dict(a[0]), dict(b[0]); ra.pop('GS'); rb.pop('GS')
        assert ra == rb and a[1] == b[1], ('equipped', creature)
        assert b[0]['p_cloak'] == b'\x03' and b[0]['p_gear'][0] & 0x16 == 0x16 and b[0]['GS'] == 0x1234, b[0]
        print('equipped creature', creature, 'cloak', b[0]['p_cloak'][0], 'gear', hex(b[0]['p_gear'][0]), 'GS', hex(b[0]['GS']))
    for name, cases in (('prot_scan', 60), ('con_share', 60), ('ws_build', 4)):
        for seed in range(cases):
            rnd = random.Random(seed * 7 + 1)
            regs = {k: rnd.getrandbits(16) for k in ('AX','BX','CX','BP','DI','ES')}
            regs['DX'] = rnd.randrange(0, 40) if name == 'prot_scan' else rnd.getrandbits(16)
            regs['SI'] = rnd.randrange(0, 4) if name == 'con_share' else rnd.getrandbits(16)
            rules = 0xFFFF if seed % 5 else 0
            a = run(old, name, seed, regs, rules); b = run(new, name, seed, regs, rules)
            ra, rb = dict(a[0]), dict(b[0])
            ra.pop('GS'); rb.pop('GS')   # (GS: the new kept as it was; the old never touched it)
            assert ra == rb, (name, seed, ra, rb)
            assert a[1] == b[1], (name, seed, 'memory differs')
            n += 1
            hit[name] = hit.get(name, 0) + (b[0].get('mc_count', b'\0')[0] != 0 if name == 'con_share' else (b[0].get('p_flags', b'\0') != b'\0' or b[0].get('p_gear', b'\0') != b'\0') if name == 'prot_scan' else 1)
        print(name, 'same in', cases, 'cases; sample', {k: (v.hex() if isinstance(v, bytes) else v) for k, v in list(a[0].items())[:8]})
    print('all', n, 'cases the same; cases that did the work:', hit)
main()
