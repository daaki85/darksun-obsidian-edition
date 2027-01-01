"""film.py: the editor's real windows driven for a film. Generators of waits (ms); the pointer glides, words are typed, and
captions go to a marks file with their times. FAST=1 runs without the waits."""
import sys, os, json, time, math
sys.path.insert(0, '/tmp/film/tools')
from drv import *
from dsloader.editormenu import Menu
FAST = bool(os.environ.get('FAST'))
cap = Menu.caption
def caption(self, w, text, *a, **k): w.words = text; return cap(self, w, text, *a, **k)
Menu.caption = caption
class F(D):
    def __init__(s, root):
        super().__init__(root); s.marks = []; s.free = 0; s.px = (1000, 400); s.rec = None; s.brisk = False
    # the film
    def film(s, name):
        s.name = name
        if FAST: return
        s.rec = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','x11grab','-draw_mouse','1','-framerate','30','-video_size','1600x800','-i',os.environ['DISPLAY'],
            '-c:v','libx264rgb','-qp','0','-preset','ultrafast',f'/tmp/film/raw/{name}.mkv'], stdin=subprocess.PIPE)
        s.t0 = time.time()
    def cut(s):
        """the end of a clip"""
        yield from s.rest(); yield 500
        if s.rec:
            s.marks.append(('end', time.time()-s.t0)); s.rec.stdin.write(b'q'); s.rec.stdin.flush(); s.rec.wait()
            json.dump(s.marks, open(f'/tmp/film/raw/{s.name}.json','w'), indent=1); s.rec = None
        s.marks = []; s.free = 0
    def now(s): return time.time()-s.t0 if s.rec else 0
    def rest(s):
        left = s.free - time.time()
        if left > 0 and not FAST: yield int(left*1000)
    def say(s, text, more=0, least=0):
        """a caption: the one before has its time first, to read it at 13 letters a second and then look at the window"""
        yield from s.rest()
        s.marks.append(('say', s.now(), text)); s.free = time.time() + max(least, 1.0 + len(text)*0.062 if s.brisk else 2.0 + len(text)*0.056) + more
        yield 250
    def skip(s, factor):
        """from here on the film runs FACTOR times as fast (1: as it was)"""
        s.marks.append(('speed', s.now(), factor))
    def zoom(s, by=1, w=None, x=.5, y=.5):
        """the picture grows BY times round the widget W (1: whole again)"""
        if w: s.zc = (w.winfo_rootx()+w.winfo_width()*x, w.winfo_rooty()+w.winfo_height()*y)
        s.marks.append(('zoom', s.now(), by, *getattr(s, 'zc', (800, 400))))
    # the pointer
    def glide(s, x, y, *then):
        x0, y0 = s.px; far = math.hypot(x-x0, y-y0); n = 1 if FAST else max(6, min(34, int(far/22)))
        cmd = ['xdotool']
        for i in range(1, n+1):
            u = i/n; u = u*u*(3-2*u); cmd += ['mousemove', str(int(x0+(x-x0)*u)), str(int(y0+(y-y0)*u)), 'sleep', '0.014']
        subprocess.Popen(cmd + list(then)); s.px = (x, y); return int(n*19) + 60
    def push(s, w):
        w.update_idletasks()
        x, y = w.winfo_rootx()+w.winfo_width()//2, w.winfo_rooty()+w.winfo_height()//2
        over = w.winfo_containing(x, y)
        if over is not w: print('   COVERED', w['text'], 'by', over)
        return s.glide(x, y, 'sleep', '0.3', 'click', '1') + 300
    def reveal(s, w):
        """the page rolled until W shows; whether it had to"""
        w.update_idletasks(); c = w
        while c is not None and not (isinstance(c, tk.Canvas) and c is not w and c.cget('yscrollcommand')): c = c.master
        if c is None: return False
        top, high, y, h = c.winfo_rooty(), c.winfo_height(), w.winfo_rooty(), w.winfo_height()
        by = y+h-top-high+8 if y+h > top+high else y-top-8 if y < top else 0
        if not by: return False
        whole = float(str(c.cget('scrollregion')).split()[3]) if c.cget('scrollregion') else c.bbox('all')[3]
        c.yview_moveto(c.yview()[0] + by/whole); c.update_idletasks(); return True
    def press(s, text, within=None, nth=0):
        b = s.button(text, within, nth)
        if s.reveal(b) and not FAST: s.root.after(350, lambda: s.push(b)); return 350+900
        return s.push(b) + (250 if FAST else 450)
    def press0(s, text, within=None, nth=0): return s.push(s.button(text, within, nth)) + (250 if FAST else 450)
    def over(s, w, dx=None):
        w.update_idletasks(); return s.glide(w.winfo_rootx()+(w.winfo_width()//2 if dx is None else dx), w.winfo_rooty()+w.winfo_height()//2)
    def menu(s, name, label):
        """the menu opened at its name in the bar, and its line clicked"""
        drop = s.ed.bar.menus[name]; i = next(i for i in range(drop.index('end')+1) if drop.type(i) != 'separator' and drop.entrycget(i,'label') == label)
        head = next(w for w in s.every() if w.winfo_class() in ('Menubutton','Button','Label') and w.winfo_viewable() and (str(w.cget('text')) == name or getattr(w,'words',None) == name) and w.winfo_rooty() < 130)
        yield s.push(head) + 250
        if not drop.winfo_ismapped(): print('   MENU', name, 'not open'); drop.invoke(i); yield 300; return
        x, y = drop.winfo_rootx()+70, drop.winfo_rooty()+drop.yposition(i)+10
        yield s.glide(x, y, 'sleep', '0.2', 'click', '1') + (300 if FAST else 700)
    def see(s, col, row, slow=False):
        super().see(col, row)
    def pan(s, col, row, n=24):
        """the view carried to a square"""
        m, z = s.ed.map, s.ed.zoom
        if FAST: s.see(col, row); yield 60; return
        x0, y0 = m.xview()[0], m.yview()[0]; s.see(col, row); x1, y1 = m.xview()[0], m.yview()[0]
        m.xview_moveto(x0); m.yview_moveto(y0)
        for i in range(1, n+1):
            u = i/n; u = u*u*(3-2*u); m.xview_moveto(x0+(x1-x0)*u); m.yview_moveto(y0+(y1-y0)*u); yield 28
    def drag(s, pts, hold=True):
        """press at the first map square, along the others, let go at the last (squares may be fractions)"""
        m = s.ed.map; ox, oy = m.winfo_rootx(), m.winfo_rooty()
        at = [s.at(c*16+8, r*16+8) for c, r in pts]; at = [(ox+x, oy+y) for x, y in at]
        t = s.glide(*at[0]); yield t + 60
        cmd = ['xdotool','mousedown','1','sleep','0.08']; x0, y0 = at[0]
        for x, y in at[1:]:
            n = max(4, int(math.hypot(x-x0, y-y0)/(40 if FAST else 9)))
            for i in range(1, n+1): cmd += ['mousemove', str(int(x0+(x-x0)*i/n)), str(int(y0+(y-y0)*i/n)), 'sleep', '0.014']
            x0, y0 = x, y
        p = subprocess.Popen(cmd + ['sleep','0.1','mouseup','1']); s.px = (x0, y0)
        while p.poll() is None: yield 50
        yield 300 if FAST else 600
    def tap(s, sq): 
        m = s.ed.map; x, y = s.at(sq[0]*16+8, sq[1]*16+8); return s.glide(m.winfo_rootx()+x, m.winfo_rooty()+y, 'sleep','0.1','click','1') + 450
    def fillin(s, w, text, cps=22):
        """a box clicked, emptied and typed in"""
        if s.reveal(w): yield 300
        yield s.glide(w.winfo_rootx()+min(60, w.winfo_width()//2), w.winfo_rooty()+min(14, w.winfo_height()//2), 'sleep','0.05','click','1') + 80
        s.fill(w, ''); big = isinstance(w, tk.Text)
        if FAST: s.fill(w, text); yield 40; return
        step = max(1, round(cps/33))
        for i in range(0, len(text), step):
            w.insert('insert' if big else 'end', text[i:i+step])
            if not big: w.icursor('end')
            if big: w.see('insert')
            if big and '\n' in text[i:i+step]: w.event_generate('<KeyRelease>', keysym='a')
            yield max(28, int(1000*step/cps))
        w.event_generate('<KeyRelease>', keysym='a'); yield 120
    def fillin_more(s, w, text, cps):
        """more words after those typed"""
        w.mark_set('insert', 'end-1c'); rows = text.split('\n')
        for row in rows[:-1]:
            if FAST: w.insert('insert', row+'\n'); continue
            for i in range(0, max(1, len(row)), 6):
                w.insert('insert', row[i:i+6]); w.see('insert'); yield max(30, int(6000/cps))
            w.insert('insert', '\n'); w.see('insert'); w.event_generate('<KeyRelease>', keysym='a'); yield 30
        w.event_generate('<KeyRelease>', keysym='a'); yield 120
    def choose(s, lb, i):
        """a row of a list clicked"""
        lb.see(i); lb.update_idletasks(); b = lb.bbox(i)
        return s.glide(lb.winfo_rootx()+min(b[0]+70, lb.winfo_width()-30), lb.winfo_rooty()+b[1]+b[3]//2, 'sleep','0.1','click','1') + 300
    def combo(s, c, start):
        """a drop-down opened and its line taken (the names shown, where the list keeps numbers)"""
        if s.reveal(c): yield 300
        vals = list(map(str, c['values'])); i = next(i for i, v in enumerate(vals) if v.startswith(str(start)))
        yield s.glide(c.winfo_rootx()+c.winfo_width()-10, c.winfo_rooty()+c.winfo_height()//2, 'sleep','0.08','click','1') + 350
        pop = c.tk.call('ttk::combobox::PopdownWindow', c); lst = f'{pop}.f.l'
        try:
            c.tk.call(lst, 'see', i); c.tk.call('update', 'idletasks'); b = c.tk.splitlist(c.tk.call(lst, 'bbox', i))
            x = int(c.tk.call('winfo','rootx',lst))+30; y = int(c.tk.call('winfo','rooty',lst))+int(b[1])+int(b[3])//2
            yield s.glide(x, y, 'sleep','0.12','click','1') + 300
        except Exception as e: print('   COMBO', e)
        if c.winfo_exists() and str(c.tk.call(c, 'get')) != vals[i]: print('   COMBO set', c.get(), '->', vals[i]); c.current(i); c.event_generate('<<ComboboxSelected>>'); yield 80
    def story(s): return next(w for w in s.tops() if w.title() == 'Area scripts')
    def text(s): return s.kind(tk.Text)[0]
    def entries(s, w=None): return s.kind(tk.Entry, w)
    def find(s, number):
        yield from s.fillin(s.ed.number_field, str(number)); yield s.press('Find', s.root)
    def items(s):
        from dsloader.areaeditpicker import Items
        return s.kind(Items)[0]
    def additem(s, word, button='Add item', n=0):
        src = s.items(); yield from s.fillin(src.search, word); yield 700
        rows = src.get_children(); print('   found', word, [src.item(r)['text'] or src.item(r)['values'] for r in rows[:4]])
        src.see(rows[n]); src.update_idletasks(); b = src.bbox(rows[n])
        yield s.glide(src.winfo_rootx()+b[0]+60, src.winfo_rooty()+b[1]+b[3]//2, 'sleep','0.1','click','1') + 300
        if button: yield s.press(button)
def run(steps, size='1600x800+0+0'):
    root = tk.Tk(); root.geometry(size); d = F(root); it = steps(d)
    def cb(*a): print('   CALLBACK ERROR'); traceback.print_exception(*a)
    root.report_callback_exception = cb
    def nxt():
        try: wait = next(it)
        except StopIteration: print('DONE'); root.destroy(); return
        except Exception:
            traceback.print_exc(); print('TITLES', d.title()); d.shot('fail')
            if d.rec: d.rec.stdin.write(b'q'); d.rec.stdin.flush(); d.rec.wait()
            os._exit(1)
        root.after(int(wait or 60), nxt)
    root.after(400, nxt); root.mainloop()
