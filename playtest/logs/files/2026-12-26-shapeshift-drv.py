"""drv.py: one test game driven from Python. D(1|2|3) is its game: its tree, work folder and display."""
import json, os, struct, subprocess, sys, time
N = int(os.environ.get('GAME_NO', '1'))
TREE = '/home/user/darksun-obsidian-edition' if N == 1 else f'/home/user/g{N}'
WORK = '/tmp/playtest' if N == 1 else f'/tmp/pt{N}'
DISP = f':{54 + N}'
KIT = TREE + '/playtest'
if N == 4: os.environ.update(PT_TARGET='recomp', DSUN='/home/user/darksun-recompiled/build/cmake/dsun')  # (Recompiled)
os.environ.update(PLAYTEST_WORK=WORK, PT_DISPLAY=DISP, DISPLAY=DISP, DS_GAME=WORK + '/inst', GAME_NO=str(N))
OUT = WORK + '/out'; os.makedirs(OUT, exist_ok=True)
os.chdir(KIT); sys.path.insert(0, TREE + '/obsidian-edition'); sys.path.insert(0, KIT)
from dsloader import game, gpl
try: from dsloader import shapeshift
except ImportError: shapeshift = None  # (a build before it)
class D:
    def sh(self, *a, t=100):
        r = subprocess.run([str(x) for x in a], capture_output=True, text=True, timeout=t); return (r.stdout + r.stderr).strip()
    def py(self, tool, *a, t=60): return self.sh(sys.executable, tool, *a, t=t)
    def start(self, save='pens-after-arena'):
        out = self.sh('sh', 'loadsave.sh', save, t=170); self.attach(); return out.splitlines()[-1]
    def attach(self):
        env = {'__file__': KIT + '/live.py'}
        exec(open(KIT + '/live.py').read(), env)
        self.g, self.ds, self.gd = env['g'], env['ds'], env['gd']
        self.hdr = next(i for i in range(0xA0000, 0x100000, 16) if self.g.read(i, 8) == b'DSCLOGvf')
        if N == 4:
            self.W = self.sh('xdotool', 'search', '--all', '--name', 'Recompiled').split()[0]
            self.sh('xdotool', 'windowmove', self.W, '0', '0'); self.sh('xdotool', 'windowsize', self.W, '1930', '1113'); time.sleep(.5)
        else: self.W = self.sh('xdotool', 'search', '--class', 'dosbox').split()[0]
        self.sh('xdotool', 'windowfocus', self.W); return self
    # reads
    def cr(self, m): return game.far_pointer(self.g, self.ds, game.CREATURES_PTR) + m * game.CREATURE_SIZE
    def st(self, m): return game.far_pointer(self.g, self.ds, game.SHEETS_PTR) + struct.unpack_from('<H', self.gd.creature(m), 4)[0] * game.SHEET_SIZE
    def th(self, m): return self.ds * 16 + 0x6694 + 32 * m
    def hp(self, m): return struct.unpack('<h', self.g.read(self.cr(m), 2))[0]
    def most(self, m): return struct.unpack('<H', self.g.read(self.st(m) + game.SHEET_MAX_HP, 2))[0]
    def sethp(self, m, now, most=None):
        self.g.write(self.cr(m), struct.pack('<h', now))
        if most: self.g.write(self.st(m) + game.SHEET_MAX_HP, struct.pack('<H', most))
    def live(self): return struct.unpack('<H', self.g.read(self.hdr + 1906, 2))[0]
    def turn(self): return self.gd.whose_turn()
    def fight(self): return bool(self.gd.fight_on())
    def zero(self): self.g.write(game.longs_pointer(self.gd) + 4 * shapeshift.LONG, b'\0\0\0\0')  # (no change used today)
    def used(self):
        n, = struct.unpack('<I', self.g.read(game.longs_pointer(self.gd) + 4 * shapeshift.LONG, 4)); return hex(n), [(n >> 5 * i & 7, n >> 5 * i + 3 & 3) for i in range(4)]
    def effects(self, m=None):
        base = (self.gd.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
        n = self.gd._word(game.EFFECT_COUNT)
        return [struct.unpack('<hhhBBBB', self.g.read(base + i * 10, 10)) for i in range(n) if m is None or struct.unpack('<h', self.g.read(base + i * 10, 2))[0] == m]
    def snap(self, m):
        return dict(creature=self.g.read(self.cr(m), game.CREATURE_SIZE), sheet=self.g.read(self.st(m), game.SHEET_SIZE), thing=self.g.read(self.th(m), 32),
                    items=self.py('itemlists.py').splitlines()[m] if True else '', ac=self.gd.counted_ac(m), fx=self.effects(m), used=self.used(), time=self.gd.game_time(), live=self.live())
    def diff(self, a, b, label=''):
        out = [f'-- {label}']
        for k in ('creature', 'sheet', 'thing'):
            d = [f'+{i:02X}h {x:02X}>{y:02X}' for i, (x, y) in enumerate(zip(a[k], b[k])) if x != y]
            out.append(f'  {k}: ' + (', '.join(d) or 'same'))
        for k in ('items', 'ac', 'fx', 'used', 'live'):
            if a[k] != b[k]: out.append(f'  {k}: {a[k]} > {b[k]}')
        print('\n'.join(out), flush=True)
    def who(self):
        print('fight', self.fight(), 'turn', self.turn(), 'live', self.live(), 'used', self.used(), 'time', self.gd.game_time())
        for m in range(4):
            c, s = self.gd.creature(m), self.g.read(self.st(m), game.SHEET_SIZE)
            print(' ', m, self.gd.creature_name(m), f'{self.hp(m)}/{self.most(m)}', 'status', c[0x1C], 'ac', self.gd.counted_ac(m), 'move', c[0x1B], 'scores', list(c[0x22:0x28]), 'lists', c[8:14].hex(), 'kind', c[0x16], 'pic', self.g.read(self.th(m) + 0x18, 2).hex(), 'fx', [e[3] for e in self.effects(m)], flush=True)
    def foes(self):
        r = []
        for n in range(4, 60):
            c = self.gd.combatant_creature(n)
            if c is None or c < 4: continue
            rec = self.gd.creature(c)
            if len(rec) >= game.CREATURE_SIZE and struct.unpack_from('<h', rec, 0)[0] > 0: r.append((n, c, self.gd.creature_name(c), struct.unpack_from('<h', rec, 0)[0]))
        return r
    # hands
    def key(self, k, wait=0.6):
        self.sh('xdotool', 'windowfocus', self.W); self.sh('xdotool', 'keydown', k); time.sleep(0.12); self.sh('xdotool', 'keyup', k); time.sleep(wait)
    def click(self, x, y, how='left', wait=0.8):
        if N == 4: return self.at(165 + 5 * x, 68 + 5 * y, how, wait)
        self.py('click.py', x, y, how); time.sleep(wait)
    def at(self, X, Y, how='left', wait=0.8):
        """The wide window's own pixel (Recompiled at 1920x1080, its frame counted)."""
        x0, y0 = map(int, __import__('re').findall(r'[xy]:(\d+)', self.sh('xdotool', 'getmouselocation')))
        for i in range(1, 13): self.sh('xdotool', 'mousemove', x0 + (X - x0) * i // 12, y0 + (Y - y0) * i // 12); time.sleep(.02)
        time.sleep(.2)
        if how != 'none': b = '3' if how == 'right' else '1'; self.sh('xdotool', 'mousedown', b); time.sleep(.15); self.sh('xdotool', 'mouseup', b)
        time.sleep(wait)
    def shot(self, name):
        p = f'{OUT}/{name}.png'; self.sh('import', '-window', 'root', '-crop', '1920x1080+5+28' if N == 4 else '320x240+0+0', '+repage', p); return p
    def log(self): return open(WORK + '/dice.txt').read().splitlines()
    def mark(self): self._m = len(self.log())
    def new(self, label=''):
        L = self.log()[self._m:]; self._m += len(L); print(f'-- log {label}'); print('\n'.join('  | ' + x for x in L), flush=True); return L
    def until(self, f, t=20, every=0.2):
        end = time.time() + t
        while time.time() < end:
            if f(): return True
            time.sleep(every)
        return False
    def to_turn(self, m, t=60, act='g'):
        """On to member M's turn, the others on guard."""
        end = time.time() + t; last = None
        while time.time() < end:
            if not self.fight(): return False
            n = self.turn()
            if n == m: time.sleep(0.5); return True
            if 0 <= n < 4: self.key(act, 1.0)
            else: time.sleep(0.4); self.talk()
        return False
    def talk(self):
        """A foe's talk box at the top ("Help! Somebody sound the alarm!") clicked away; it stops the fight."""
        from PIL import Image
        self.shot('_t'); im = Image.open(OUT + '/_t.png').convert('RGB'); im = im.resize((320, 240)) if im.width != 320 else im
        px = [im.getpixel((x, 55)) for x in range(120, 300, 12)]
        if N != 4 and all(b >= r and 80 < b < 190 for r, g, b in px): self.click(150, 120); time.sleep(.8); return True
    def free(self, name=None):
        """The Paralyzed that hold() gave taken off (every foe, or those called NAME)."""
        base = (self.gd.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
        n = self.gd._word(game.EFFECT_COUNT); recs = [self.g.read(base + i * 10, 10) for i in range(n)]
        who = {c for c, i, nm, h in self.foes()} if name is None else {f[0] for f in self.foes() if f[2] == name} | {f[1] for f in self.foes() if f[2] == name}
        recs = [r for r in recs if not (r[6] == 34 and struct.unpack_from('<h', r)[0] in who)] if name else [r for r in recs if r[6] != 34]
        self.g.write(base, b''.join(recs)); self.g.write(self.ds * 16 + game.EFFECT_COUNT, struct.pack('<H', len(recs)))
    def end_turn(self, m):
        self.key('g', 1.0)
    def button(self, shot=None, t=8):
        """The USE screen, and the Shapeshift button in it."""
        self.key('u', 1.2)
        if shot: self.click(156, 146, 'none', 0.6); self.shot(shot)
        was = self.live(), self.turn(), len(self.log()); self.click(156, 146)
        self.until(lambda: (self.live(), self.turn()) != was[:2], t); time.sleep(1.2)
        return self.live()
    def attack(self, t=9):
        self.key('Tab', 0.7); self.key('Return', t)
    def druid(self, m, level, kit=0, cls=6, hp=None, most=None):
        print(self.py('kitset.py', m, cls, level, kit)); self.sethp(m, hp or 45, most or 60)
    def slots(self, m): self.py('setmem.py', *(f'slots={m}:{l}:{n}' for l, n in ((1, 4), (2, 3), (3, 2), (4, 1))))
    def spawn(self, *objs, at=('0x05', 88, 32), fight=True):
        """OBJS (object, x, y) put down and the fight begun, the party at AT first."""
        def op(code, *a): return gpl.encode_op(gpl.Op(0, code, [('n', v) for v in a]))
        out = b''.join(op(0x25, -o, 1, x, y, 6, 0) for o, x, y in objs)
        if fight: out += b''.join(op(0x22, 18, -o, 2, 0) + op(0x08, -o) for o in dict.fromkeys(o for o, _, _ in objs)) + op(0x35)
        r = self.py('startat.py', *at, '--run', out.hex()).splitlines()[-1:]; self.until(self.fight, 6); time.sleep(1); return r
    def go(self, *at): return self.py('startat.py', *at).splitlines()[-1:]
    def hold(self, on=True):
        """Every foe Paralyzed (their turns pass at once)."""
        base = (self.gd.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
        n = self.gd._word(game.EFFECT_COUNT); recs = [self.g.read(base + i * 10, 10) for i in range(n)]
        for c, *_ in self.foes():
            if not any(struct.unpack_from('<h', r)[0] == c and r[6] == 34 for r in recs): recs.append(struct.pack('<hhhBBBB', c, c, 0, 34, 0, 0, 0))
        recs.sort(key=lambda r: struct.unpack_from('<h', r)[0])
        self.g.write(base, b''.join(recs)); self.g.write(self.ds * 16 + game.EFFECT_COUNT, struct.pack('<H', len(recs)))
    def ready(self, *druids, foes=((149, 107, 24),), at=('0x29', 104, 21), hp=300, level=7, kit=0, hold=True):
        """DRUIDS (members) made earth druids of LEVEL and KIT, a held fight begun."""
        for m in range(4): self.sethp(m, hp, hp)
        for m in druids: self.py('kitset.py', m, 6, level, kit); self.slots(m)
        self.sethp(0, hp, hp); print(self.spawn(*foes, at=at), 'fight', self.fight(), self.foes())
        for n, c, name, h in self.foes(): self.sethp(c, 400)
        if hold: self.hold()
    def names(self, k): return self.gd.effect_name(k) if hasattr(self.gd, 'effect_name') else k
    def expire(self, owner, effect):
        """OWNER's EFFECT's timer made due now, first in the queue."""
        D = self.ds * 16; u = lambda a, f: struct.unpack('<' + f, self.g.read(a, struct.calcsize('<' + f)))
        h = [e[4] for e in self.effects(owner) if e[3] == effect]
        o, s = u(D + 0x2FBE, 'HH'); q = s * 16 + o; c = u(D + 0x2FC6, 'H')[0]; ev = [self.g.read(q + 17 * i, 17) for i in range(c)]
        k = [i for i, e in enumerate(ev) if e[4] == 7 and struct.unpack_from('<h', e, 5)[0] == owner and e[7] in h]
        if not k: print('no timer for', effect, h, len(ev)); return
        e = ev.pop(k[0]); ev.insert(0, struct.pack('<I', 1) + e[4:]); self.g.write(q, b''.join(ev)); time.sleep(1)
    def inv(self, m, name): self.key('i', 1.3); self.click(20, (22, 63, 104, 146)[m], 'left', .8); self.shot(name)
    def use_page(self, pages, first=True):
        """The USE screen, its KIND button pressed until it says so, then LEVEL pressed PAGES times."""
        self.key('u', 1.2)
        for _ in range(pages): self.click(196, 171, 'left', .5)
    def gear(self): return self.py('itemlists.py').splitlines()
    def msg(self):
        while subprocess.run(['sh', 'msgbox.sh']).returncode == 0 and self.key('1', 1.0) is None: pass
