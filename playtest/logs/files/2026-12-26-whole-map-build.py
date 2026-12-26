"""Builds one whole map in the area editor's real windows, sl or wotr: a talk, a shop, a foe with its own numbers and spells,
a trigger, a quest and a door. After each step every page is opened and closed again, and nothing may be asked or change.
Saved, opened again and compared. See ../2026-12-26-whole-map.md. Run: DISPLAY=:61 python3.12 THIS sl"""
import sys
import importlib, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
globals().update(vars(importlib.import_module('2026-12-26-whole-map-drive')))
from tkinter import ttk
g=sys.argv[1]
P={'sl':dict(folder='/tmp/games/sl',src=2,n=98,talk=('Wind Druid',(57,63)),shop=('Caravan Master',(65,63)),foe=('258',(44,75)),
             inside=((59,57),(63,57)),enter=(61,60),outside=((59,57),(63,57)),leave=(61,60),trip=((38,67),(52,68)),
             cls=None),
   'wotr':dict(folder='/tmp/games/rav',src=50,n=91,talk=('365',(68,78)),shop=('323',(74,79)),foe=('369',(88,79)),
             inside=((62,78),(62,81)),enter=(65,80),outside=((62,78),(62,81)),leave=(65,80),trip=((78,77),(79,81)))}[g]
SAVE=pathlib.Path(f'/tmp/trial/areas/{g}/area-{P["n"]}.json'); SAVE.parent.mkdir(parents=True,exist_ok=True)
filedialog.asksaveasfilename=lambda **k: str(SAVE)
def quiet(label, n):
    if len(boxes)!=n: print('*** BOX while', label, boxes[n:])
def story(d): return next(w for w in d.tops() if w.title()=='Area scripts')
TABS=['Items','Quest flags','Triggers','Rest','This map','Visits','Nightfall','Hours','Quests','Original scenes','Read scripts','Placement']
def tour(d, label, end='Cancel'):
    """open Scripts, every tab, close: nothing may be asked and nothing may change"""
    n, was, past = len(boxes), json.dumps(d.ed.layout), len(d.ed.steps.past)
    yield d.press('Scripts')
    for t in TABS: yield d.press(t, story(d))
    for t in ('Sheet',):
        try: d.button(t)
        except LookupError: continue
        yield d.press(t); next(w for w in d.every(d.top()) if isinstance(w,ttk.Notebook)).select(2); yield 80; yield d.press('Spells of its own') ; yield d.key('<Escape>'); yield d.key('<Escape>')
        print('   after sheet', d.title())
    for t in ('When attacked','When killed','First sight','Catching a thief','Talk before the shop'):
        try: d.button(t)
        except LookupError: continue
        yield d.press(t); yield d.press('Back')
    yield d.press(end)
    quiet(label, n)
    if d.tops(): print('*** still open', d.title()); d.shot('open'); 
    if json.dumps(d.ed.layout)!=was: print('*** LAYOUT CHANGED by', label, '\n', was, '\n', json.dumps(d.ed.layout))
    if len(d.ed.steps.past)!=past: print('*** UNDO STEP by', label)
    print('tour', label, end, 'ok')
def place(d, who, sq):
    d.fill(d.ed.number_field, who); yield 50
    yield d.press('Find', d.root); print(d.ed.status.get())
    d.see(*sq); yield 100
    yield d.mouse(sq); print('  placed', d.ed.selected is not None and d.ed.placed[d.ed.selected])
def text(d): return d.kind(tk.Text)[0]
def entries(d): return d.kind(tk.Entry)
def find_item(d, words, lists=0):
    e=next(e for e in entries(d) if e.master.winfo_children() and any(isinstance(x,tk.Listbox) or isinstance(x,tk.Frame) for x in e.master.winfo_children()) ) if False else None
def steps(d):
    d.ed.folder(P['folder']); yield 1200
    yield d.press('Close'); yield d.menu('File','New map')
    lb=d.kind(tk.Listbox)[0]; i=next(i for i in range(lb.size()) if lb.get(i).split()[0]==str(P['src'])); yield d.pick(lb,i); yield d.press('Choose'); yield d.press('Create'); yield 800
    yield d.press('Objects', d.root); yield 300
    # nothing touched yet
    yield from tour(d,'empty map')
    if '-names' in sys.argv:
        for n,name in sorted(d.ed.stock.names.items()):
            if ('RDFF',n) in d.ed.stock.objects:
                from dsloader import dataitems
                r=dataitems.records(d.ed.stock.objects['RDFF',n])[0]
                if r[0].kind==2: print(n,name,len(r))
        os._exit(0)
    # the talker
    yield from place(d,*P['talk']); yield from tour(d,'talker placed'); yield from tour(d,'talker placed','Apply')
    yield d.press('Scripts'); yield d.press('Quest flags')
    for f in ('Asked','Raider dead','Paid'):
        d.fill(entries(d)[0], f); yield 50; yield d.press('Add flag')
    yield d.press('Placement'); yield d.press('Talk')
    d.fill(text(d), TALK); yield 100; d.shot(g+'-talk')
    yield d.press('Try the talk'); yield 200; d.shot(g+'-try'); print(d.title()); yield d.key('<Escape>'); print(d.title())
    yield d.press('Apply'); print(d.ed.layout.get('actors'))
    yield from tour(d,'talker'); yield from tour(d,'talker','Apply')
    # the merchant
    yield from place(d,*P['shop']); yield d.press('Scripts'); yield d.press('Merchant')
    d.shot(g+'-shop0')
    from dsloader.areaeditpicker import Items
    src=d.kind(Items)[0]; yield 4000; d.shot(g+'-shop')
    for w in P.get('goods',('Long Sword','Chatkcha')):
        d.fill(src.search,w); yield 300
        rows=src.get_children(); print('   found', len(rows), src.item(rows[0])); src.selection_set(rows[0]); yield 60; yield d.press('Add item')
    yield d.press('Talk before the shop'); yield d.press('Put in an example'); d.shot(g+'-counter'); yield d.press('Back')
    yield d.press('Apply'); print(d.ed.layout['actors'][-1])
    yield from tour(d,'merchant'); yield from tour(d,'merchant','Apply')
    # the raider: its sheet and its spells
    yield from place(d,*P['foe']); yield d.press('Scripts'); yield d.press('Attack on sight')
    d.fill(entries(d)[0],'Raiders') ; yield 50
    yield d.press('Sheet'); d.shot(g+'-sheet')
    sheet=d.top(); labels={}
    for w in d.every(sheet):
        if isinstance(w,ttk.Notebook): nb=w
    panes=[nb.nametowidget(t) for t in nb.tabs()]
    def field(pane,name):
        kids=pane.winfo_children()
        for a,b in zip(kids,kids[1:]):
            if isinstance(a,tk.Label) and lab(a).split('  ')[0]==name: return b
        raise LookupError((name,[lab(k) for k in kids if isinstance(k,tk.Label)]))
    def lab(w): return str(getattr(w,'words',None) or w.cget('text'))
    print([ (type(k).__name__,lab(k) if isinstance(k,tk.Label) else k.get() if hasattr(k,'get') else '') for k in panes[0].winfo_children()][:12])
    for pane,name,value in ((0,'name','Old Raider'),(0,'STR','17'),(1,'hp','23'),(1,'max hp','23')):
        try: b=field(panes[pane],name)
        except LookupError as e: print(e); continue
        nb.select(pane); yield 60; print('  ',name,b.get(),'->',value); d.fill(b,value)
    yield 50; nb.select(2); yield 100; d.shot(g+'-magic'); yield d.press('Spells of its own')
    a,b=d.kind(tk.Listbox); rows=[a.get(i) for i in range(a.size())]
    for w in P.get('spells',('Magic Missile','Burning Hands')):
        i=next((i for i,r in enumerate(rows) if w.lower() in r.lower()),0); yield d.pick(a,i); yield d.press('Add')
    d.shot(g+'-spells'); yield d.press('Keep spells'); yield d.press('Keep changes'); print(d.title())
    yield d.press('When killed'); d.fill(text(d),'set Raider dead\nmessage The road is quiet again.'); yield d.press('Back')
    yield d.press('Apply'); print(d.ed.layout['actors'][-1])
    yield from tour(d,'raider'); yield from tour(d,'raider','Apply')
    # the chest: made-up item
    # the trigger
    yield d.menu('Story','New trigger'); d.see(*P['trip'][0]); yield 100; yield d.mouse(*P['trip']); print(d.title())
    d.fill(text(d),'if Asked\nunless Raider dead\nmessage Smoke rises ahead. The raider is close.'); yield 50; yield d.press('Apply'); print(d.ed.layout['triggers'])
    # the quest
    yield d.press('Scripts'); yield d.press('Quests'); yield d.press('New')
    e=entries(d); print('quest boxes',len(e)); 
    for b,t in zip(e,('The raider','','A man asked the party to stop a raider.','The raider is dead and the reward is paid.','Asked','Paid','Raider dead, Paid')): d.fill(b,t)
    d.shot(g+'-quest'); yield d.press('Triggers'); yield d.press('Quests'); print([x.get() for x in entries(d)]); yield d.press('Apply'); print(d.ed.layout['quests'])
    # the door
    yield d.press('Doorway'); lb=d.kind(tk.Listbox)[0]; print(d.title()); i=next(i for i in range(lb.size()) if lb.get(i).split()[0]==str(P['src'])); yield d.pick(lb,i); yield d.press('Choose'); yield 300
    for k in ('inside','enter','outside','leave'):
        sq=P[k]; sq=sq if isinstance(sq[0],tuple) else (sq,)
        d.see(*sq[0]); yield 150; print('  ',d.ed.prompt.cget('text')); yield d.mouse(*sq); yield 300
    print(d.ed.layout.get('door')); d.shot(g+'-door')
    yield from tour(d,'end'); yield from tour(d,'end','Apply')
    n=len(boxes); yield d.press('Check area'); yield 1500; print(d.title(), [l.get(0,'end') for l in d.kind(tk.Listbox)]); d.shot(g+'-check'); yield d.press('Close')
    yield d.press('Save'); yield 800; print(d.ed.status.get(), SAVE.exists()); saved=json.dumps(d.ed.layout); quiet('save',n)
    # open again
    n=len(boxes); d.ed.load(SAVE); yield 1000; quiet('load',n); print('same after load', json.dumps(d.ed.layout)==saved)
    yield d.press('Objects',d.root)
    for (who,sq) in (P['talk'],P['shop'],P['foe']):
        d.see(*sq); yield 80; yield d.mouse(sq); print('sel',d.ed.selected)
        yield from tour(d,f'{who} reopened'); yield from tour(d,f'{who} reopened','Apply')
    print('same after tours', json.dumps(d.ed.layout)==saved); text1=SAVE.read_text()
    yield d.press('Save'); yield 500; print('same file', SAVE.read_text()==text1)
    n=len(boxes); print('discard asks:', d.ed.discard()); quiet('leaving a saved map',n)
    print('ALL BOXES', boxes)
TALK='''Line Raiders took the south road. Will you help?
Answer @done It is done. The raider is dead.
if Raider dead
unless Paid
Answer @yes We will see to it.
unless Asked
set Asked
Answer end Not today.

Line @yes Good. Go south.

Line @done Then take this, with my thanks.
money 50
set Paid
'''
from dsloader.editormenu import Menu
cap=Menu.caption
def caption(self,w,text,*a,**k): w.words=text; return cap(self,w,text,*a,**k)
Menu.caption=caption
run(steps)
