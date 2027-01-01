"""Drives the real editor window: events on real widgets, every message box recorded. Steps are generators."""
import sys, os, json, subprocess, traceback, pathlib
sys.path.insert(0, '/tmp/mod')
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from dsloader import editor, areaeditstory, areas, areacheck
OUT = pathlib.Path('/tmp/film/out'); OUT.mkdir(parents=True, exist_ok=True)
boxes, answers = [], []
ask = messagebox.askyesno  # (the real one, for the question about a new flag)
def record(kind, default):
    def box(title, text='', **k):
        a = answers.pop(0) if answers else default
        boxes.append((kind, title, text, a)); print(f'   BOX {kind}: {title}: {text!r} -> {a}', flush=True)
        return a
    return box
for kind, d in (('showerror','ok'),('showinfo','ok'),('showwarning','ok'),('askyesno',False),('askyesnocancel',None),('askokcancel',False)):
    f = record(kind, d); setattr(messagebox, kind, f)
told = messagebox.askyesno
messagebox.askyesno = lambda title, text='', **k: (ask if title.startswith('A new ') else told)(title, text, **k)
class D:
    def __init__(s, root): s.root = root; s.ed = editor.Editor(root); s.logf = []
    def every(s, w=None):
        found = [w or s.root]
        for x in found: found += x.winfo_children()
        return found
    def tops(s): return [w for w in s.every() if isinstance(w, tk.Toplevel) and w.winfo_viewable()]
    def top(s): return s.tops()[-1]
    def title(s): return [t.title() for t in s.tops()]
    def button(s, text, within=None, nth=0):
        got = [w for w in s.every(within or (s.top() if s.tops() else None)) if isinstance(w, tk.Button) and w['text'] == text and w.winfo_viewable()]
        if len(got) <= nth: raise LookupError(f'no button {text!r} in {s.title()}: ' + str(sorted({w["text"] for w in s.every(within or (s.top() if s.tops() else None)) if isinstance(w, tk.Button)})))
        return got[nth]
    def push(s, w):  # a real click of the X pointer
        w.update_idletasks()
        x, y = w.winfo_rootx()+w.winfo_width()//2, w.winfo_rooty()+w.winfo_height()//2
        over = w.winfo_containing(x, y)
        if over is not w: print('   COVERED', w['text'], 'by', over)
        subprocess.Popen(['xdotool','mousemove',str(x),str(y),'sleep','0.03','click','1'])
    def press(s, text, within=None, nth=0): s.push(s.button(text, within, nth)); return 350
    def kind(s, cls, within=None): return [w for w in s.every(within or (s.top() if s.tops() else None)) if type(w) is cls and w.winfo_viewable()]
    def fill(s, w, text):
        w.focus_force(); w.delete(*(('1.0','end') if isinstance(w, tk.Text) else (0,'end'))); w.insert('1.0' if isinstance(w, tk.Text) else 0, text); w.event_generate('<KeyRelease>', keysym='a')
    def key(s, key, w=None): 
        w = w or s.top() if s.tops() else s.root
        w.focus_force(); s.root.after(1, lambda: w.event_generate(key)); return 150
    def menu(s, name, label):
        drop = s.ed.bar.menus[name] if hasattr(s.ed,'bar') else next(w for w in s.every() if hasattr(w,'menus')).menus[name]
        drop.tk.call(str(drop['postcommand'])) if False else None
        for i in range(drop.index('end')+1):
            if drop.type(i) != 'separator' and drop.entrycget(i,'label') == label:
                s.root.after(1, lambda: drop.invoke(i)); return 250
        raise LookupError(label)
    def see(s, col, row):
        m, z = s.ed.map, s.ed.zoom
        m.xview_moveto(((col+.5)*16 - m.winfo_width()/z/2)/areas.COLS/16); m.yview_moveto(((row+.5)*16 - m.winfo_height()/z/2)/areas.ROWS/16)
        s.root.update_idletasks()
    def at(s, x, y):
        m, z = s.ed.map, s.ed.zoom
        return int(x*z - m.canvasx(0)), int(y*z - m.canvasy(0))
    def mouse(s, *squares, px=None):
        """press at the first, drag through, let go at the last (squares, or map pixels in px)."""
        pts = px or [(c*16+8, r*16+8) for c, r in squares]
        m = s.ed.map; pts = [s.at(*p) for p in pts]; ox, oy = m.winfo_rootx(), m.winfo_rooty()
        cmd = ['xdotool','mousemove',str(ox+pts[0][0]),str(oy+pts[0][1]),'sleep','0.05','mousedown','1','sleep','0.05']
        for p in pts[1:]: cmd += ['mousemove',str(ox+p[0]),str(oy+p[1]),'sleep','0.05']
        subprocess.Popen(cmd+['mouseup','1']); return 600
    def pick(s, lb, i):
        lb.see(i); lb.selection_clear(0,'end'); lb.selection_set(i); lb.activate(i); lb.event_generate('<<ListboxSelect>>'); return 100
    def combo(s, c, value): 
        vals = list(map(str, c['values'])); assert str(value) in vals, (value, vals); c.current(vals.index(str(value))); c.event_generate('<<ComboboxSelected>>'); return 100
    def shot(s, name): 
        s.root.update(); subprocess.run(['import','-window','root', str(OUT/f'{name}.png')], check=False); return 20
def run(steps, size='1440x900+0+0'):
    root = tk.Tk(); root.geometry(size)
    d = D(root); it = steps(d)
    def cb(*a): print('   CALLBACK ERROR'); traceback.print_exception(*a); 
    root.report_callback_exception = cb
    def nxt():
        try: wait = next(it)
        except StopIteration: print('DONE'); root.destroy(); return
        except Exception: traceback.print_exc(); print('TITLES', d.title()); d.shot('fail'); os._exit(1)
        root.after(wait or 80, nxt)
    root.after(400, nxt); root.mainloop()
