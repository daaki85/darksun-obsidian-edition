# The old helpers' source (obsidian-edition before the move) in OLD: git archive <base> obsidian-edition/dos | tar -x -C /tmp/mp/old --strip-components=2
"""Old (obsidian-edition edad1cc0) and new helpers run the routines this branch moved to the tails on the
same random game memory and registers: same registers, flags, game memory and helper variables."""
import sys, random, struct, re
sys.path.insert(0, '/home/user/darksun-obsidian-edition/obsidian-edition/tests')
from test_dsclog_drawing import build
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE, UcError
from unicorn import x86_const as r
NEW = '/home/user/darksun-obsidian-edition/obsidian-edition/dos/'
OLD = '/tmp/mp/old/'
TSR, GDS, SSEG, HLT_SEG = 0xA000, 0x5000, 0x3800, 0x0F00
MEM = 0x110000
REGS = ('AX', 'BX', 'CX', 'DX', 'SI', 'DI', 'BP', 'SP', 'DS', 'ES', 'FS')

def equ(asm, name):
    return int(re.search(r'^' + name + r'\s+equ\s+([^;\n]+)', open(asm).read(), re.M).group(1).split()[0], 0)

def setup(asm, seed, prep):
    exe, sym = build(asm)
    image = bytearray(exe[struct.unpack_from('<H', exe, 8)[0] * 16:])
    if 'TAIL_PARAS' in sym:
        tail = TSR + sym['TAIL_PARAS']
    else:
        tail = TSR + struct.unpack_from('<H', image, 1836)[0]
    struct.pack_into('<H', image, 1834, tail)
    rnd = random.Random(seed)
    mem = bytearray(rnd.randbytes(MEM))
    mem[TSR * 16:TSR * 16 + len(image)] = image
    mem[HLT_SEG * 16:HLT_SEG * 16 + 0x10000] = b'\xF4' * 0x10000
    rnd2 = random.Random(seed * 31 + 7)
    prep(mem, sym, rnd2)
    return mem, sym, len(image)

def run(asm, entry, seed, regs, prep, frame='near', stop=None, vars=(), flags_mask=0x8D5):
    mem, sym, ilen = setup(asm, seed, prep)
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, MEM)
    sp = 0x1000
    if frame == 'near':
        sp -= 2; struct.pack_into('<H', mem, SSEG * 16 + sp, 0x0000)  # (back to HLT_SEG? no: a near RET -> CS:0)
    else:  # an INT's frame: IP, CS, FLAGS, back to the HLT segment
        sp -= 6; struct.pack_into('<HHH', mem, SSEG * 16 + sp, 0x100, HLT_SEG, 0x0002)
    mu.mem_write(0, bytes(mem))
    if frame == 'near':
        mu.mem_write(TSR * 16 + 0, b'')  # (CS:0 is the helper's header; a near RET there: stopped by the hook)
    for k, v in regs.items():
        mu.reg_write(getattr(r, 'UC_X86_REG_' + k), v)
    mu.reg_write(r.UC_X86_REG_CS, TSR); mu.reg_write(r.UC_X86_REG_DS, GDS); mu.reg_write(r.UC_X86_REG_SS, SSEG)
    mu.reg_write(r.UC_X86_REG_SP, sp); mu.reg_write(r.UC_X86_REG_GS, 0x1234)
    for k in ('BP',):
        if k not in regs: mu.reg_write(r.UC_X86_REG_BP, 0x1100)
    end = {'why': None}
    stops = {TSR * 16 + 0: 'ret'}
    if stop:
        for name in stop: stops[TSR * 16 + sym[name]] = name
    def hook(uc, addr, size, _):
        if addr in stops and not (addr == TSR * 16 + sym[entry]):
            end['why'] = stops[addr]; uc.emu_stop()
        elif addr // 16 >= HLT_SEG and addr < (HLT_SEG + 0x1000) * 16:
            end['why'] = 'iret@%X' % (addr - HLT_SEG * 16); uc.emu_stop()
    mu.hook_add(UC_HOOK_CODE, hook)
    try:
        mu.emu_start(TSR * 16 + sym[entry], 0xFFFFF, count=2_000_000)
    except UcError as e:
        end['why'] = 'error ' + str(e)
    out = {k: mu.reg_read(getattr(r, 'UC_X86_REG_' + k)) for k in REGS}
    out['FLAGS'] = mu.reg_read(r.UC_X86_REG_EFLAGS) & flags_mask
    out['GS'] = mu.reg_read(r.UC_X86_REG_GS)
    out['end'] = end['why']
    for v, n in vars:
        out[v] = bytes(mu.mem_read(TSR * 16 + sym[v], n))
    after = bytes(mu.mem_read(0, MEM))
    lo, hi = TSR * 16, TSR * 16 + ilen
    slo, shi = SSEG * 16 + 0x0C00, SSEG * 16 + sp   # (the stack under the entry's SP: scratch)
    pages = [p for p in range(0, MEM, 0x400) if after[p:p + 0x400] != mem[p:p + 0x400]]
    changed = {a: after[a] for p in pages for a in range(p, p + 0x400) if after[a] != mem[a] and not (lo <= a < hi) and not (slo <= a < shi)}
    return out, changed, mu, sym

def same_but_pointers(a, b):
    """Addresses where the game memory differs, but for words that point at the same helper label (an
    offset into the segment: the code moved, so its strings' offsets did)."""
    so, sn = a[3], b[3]
    diff = sorted(ad for ad in set(a[1]) | set(b[1]) if a[1].get(ad) != b[1].get(ad))
    labels = sorted((v, k) for k, v in so.items() if k in sn and '.' not in k and v < 0x10000)
    import bisect
    bad, seen = [], set()
    for ad in diff:
        if ad in seen: continue
        for w in (ad, ad - 1):
            mo, mn = a[2].mem_read(w, 2), b[2].mem_read(w, 2)
            vo, vn = struct.unpack('<H', mo)[0], struct.unpack('<H', mn)[0]
            i = bisect.bisect_right(labels, (vo, 'zzzz')) - 1
            if i >= 0:
                lv, lk = labels[i]
                if vn - sn[lk] == vo - lv and vo - lv < 64:
                    seen.update((w, w + 1)); break
        else:
            bad.append(hex(ad))
    return bad

def compare(label, asm_name, entry, cases, regs_of, prep, **kw):
    did = 0
    for seed in range(cases):
        regs = regs_of(random.Random(seed))
        a = run(OLD + asm_name, entry, seed, regs, prep, **kw)
        b = run(NEW + asm_name, entry, seed, regs, prep, **kw)
        ra, rb = dict(a[0]), dict(b[0])
        assert rb['GS'] == 0x1234, (label, seed, 'GS not kept', hex(rb['GS']))
        ra.pop('GS'); rb.pop('GS')
        assert ra == rb, (label, seed, ra, rb)
        bad = same_but_pointers(a, b)
        assert not bad, (label, seed, 'game memory differs', bad[:6])
        did += 1 if a[1] or any(v != b'\0' * len(v) for k, v in ra.items() if isinstance(v, bytes)) else 0
    print(f'{label}: the same in {cases} cases ({did} changed memory); last ended: {a[0]["end"]}')
    return a, b
