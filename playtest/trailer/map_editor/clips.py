"""clips.py NAME: one clip of the tutorial. Each opens what the clip before saved (/tmp/film/stage/NAME.json)."""
import shutil
from film import *
from dsloader import areaeditsheet
STAGE = pathlib.Path('/tmp/film/stage'); STAGE.mkdir(exist_ok=True)
MAP = pathlib.Path('/tmp/mod/areas/sl/dry-well.json')
filedialog.asksaveasfilename = lambda **k: str(MAP)
def opened(d, before, at, mode='Objects'):
    """the map as the clip before left it, in view"""
    MAP.unlink(missing_ok=True)  # (the finished one holds the same saved numbers)
    d.ed.start(areas.Stock('/tmp/film/sl','sl'), json.load(open(STAGE/f'{before}.json'))); yield 900
    d.ed.stock.other  # (the sequel's art is known)
    yield d.press(mode, d.root); d.see(*at); yield 500
    subprocess.run(['xdotool','mousemove','1000','460']); d.px = (1000, 460)
def kept(d, name):
    json.dump(d.ed.layout, open(STAGE/f'{name}.json','w'), indent=1); d.shot(f'end-{name}')
    if boxes: print('BOXES', boxes)
def pick_piece(d, x0, y0, x1, y1):
    """the box dragged on the piece window's map (squares)"""
    c = d.top().canvas; c.xview_moveto(max(0,(x0-28))*16/2048); c.yview_moveto(max(0,(y0-10))*16/1568); c.update_idletasks(); yield 700
    ox, oy = c.winfo_rootx()-c.canvasx(0), c.winfo_rooty()-c.canvasy(0)
    yield d.glide(int(ox+x0*16+8), int(oy+y0*16+8)) + 50
    a, b = int(ox+x1*16+8), int(oy+y1*16+8); x, y = d.px; cmd = ['xdotool','mousedown','1','sleep','0.1']
    for i in range(1, 26): cmd += ['mousemove',str(int(x+(a-x)*i/25)),str(int(y+(b-y)*i/25)),'sleep','0.02']
    subprocess.Popen(cmd+['sleep','0.1','mouseup','1']); d.px = (a, b); yield 1300

def source(d, n):
    """New map, and the game's map N chosen in the list"""
    yield from d.menu('File', 'New map')
    lb = d.kind(tk.Listbox)[0]; rows = [lb.get(i) for i in range(lb.size())]
    yield d.choose(lb, next(i for i, r in enumerate(rows) if r.split()[0] == n)) + 300
def blank(d):
    """a map from nothing: the empty ground, a hill, a camp, plants and people on it"""
    MAP.unlink(missing_ok=True); d.ed.folder('/tmp/film/sl'); yield 2500; yield d.press('Close'); yield 300
    d.film('blank'); d.brisk = True
    yield from d.say('This is the area editor. File, New map begins a map.')
    yield from source(d, '5')
    yield from d.say('Press Start blank to begin with nothing but ground.')
    yield d.press('Start blank'); yield 500; yield d.press('Create'); yield 700; d.shot('blank0')
    yield from d.say('Here is the blank map: bare ground from edge to edge.')
    yield from d.pan(90, 70, 50); yield from d.pan(44, 40, 50); d.shot('blank1')
    yield from d.say('Hold Ctrl and drag to fill a box. We make it a sea of silt.')
    subprocess.run(['xdotool','keydown','ctrl']); d.skip(1.5); yield from d.drag([(7.3,23.4),(81,57)]); d.skip(1); subprocess.run(['xdotool','keyup','ctrl']); yield 500; d.shot('blank1b')
    yield from d.say('Draw, Cliffs raises an island. Silt is its low ground.')
    yield from d.menu('Draw', 'Cliffs'); yield 200; yield d.press('High ground'); yield 200; d.shot('cliffwin'); yield d.press('Pick on the map', nth=1); yield 300; yield d.tap((30, 50)); yield 500; d.shot('cliffwin2'); yield d.press('Draw'); yield 200; d.skip(1.5)
    yield from d.drag(HILL); d.skip(1); print('HILL', d.ed.status.get(), d.ed.prompt.cget('text')); yield 500; d.shot('blank1c'); yield d.key('<Escape>'); d.shot('blank2'); print(d.ed.status.get())
    yield from d.say('Copy a piece brings a camp from another map.')
    yield from d.menu('Draw', 'Copy a piece'); yield 300
    yield from d.combo(d.kind(ttk.Combobox)[0], '2 '); yield 400
    yield from pick_piece(d, 39, 18, 48, 31); yield d.press('Take it'); yield 200
    yield d.tap((46, 40)); yield 700; yield d.key('<Escape>'); d.shot('blank3'); print(d.ed.status.get())
    yield from d.say('Scatter grows plants where you draw.')
    yield from scatter(d, [(29,36),(36,32),(40,34),(36,40),(33,46),(44,47),(56,46),(57,36),(50,32)])
    d.shot('blank4')
    yield from d.say('Then put some people in.')
    yield d.press('Objects', d.root); yield from d.find('Villager'); yield d.tap((39, 42)); yield 300
    yield from d.find('Druid'); yield d.tap((52, 43)); yield 900; d.ed.select(None); d.shot('blank5')
    yield from d.cut(); kept(d, 'blank')
HILL = [(26,36),(30,31),(38,29),(50,29),(60,32),(63,38),(60,46),(50,49),(38,49),(29,45),(26,36)]
def scatter(d, line):
    from dsloader.areaeditscatter import CELL, ACROSS
    yield from d.menu('Draw', 'Scatter'); yield 500
    c = d.top().canvas if hasattr(d.top(),'canvas') else d.kind(tk.Canvas)[-1]; d.shot('scatter')
    for i in SCATTER: yield d.glide(c.winfo_rootx()+i%ACROSS*CELL+CELL//2, c.winfo_rooty()+i//ACROSS*CELL+CELL//2, 'sleep','0.1','click','1') + 450
    yield d.press('Many'); yield d.press('Draw'); yield 300; d.skip(2)
    yield from d.drag(line); d.skip(1); yield 900; yield d.key('<Escape>'); print(d.ed.status.get())
def newmap(d):
    MAP.unlink(missing_ok=True); d.ed.folder('/tmp/film/sl'); yield 2500; yield d.press('Close'); yield 300
    d.film('newmap'); d.brisk = True
    yield from d.say('You can also start from a copy of a game map. Our quest will use this shore.')
    yield from source(d, '5')
    yield d.press('Choose'); yield 500; yield d.press('Create'); yield 700
    yield from d.say('The land comes with it, and the story does not. That part is yours to write.')
    yield from d.pan(44, 84, 60); yield 300
    yield from d.menu('Edit', 'Map name'); yield 300
    yield from d.say('Name it, and the party\'s Journal will use the name.')
    yield from d.fillin(d.entries()[0], 'The Dry Well', 14); yield 500; d.shot('name')
    yield d.press('Apply'); yield 500
    yield from d.cut(); kept(d, 'newmap')

def land(d):
    yield from opened(d, 'newmap', (44, 82), 'Ground')
    d.film('land')
    yield from d.say('The quickest way to build is to copy. Draw, Copy a piece takes land and scenery from any map.')
    yield from d.menu('Draw', 'Copy a piece'); yield 400
    yield from d.combo(d.kind(ttk.Combobox)[0], '3 '); yield 800
    yield from d.say('This is Gedron. Drag a box round its well.')
    yield from pick_piece(d, 56, 69, 65, 77); d.shot('piece')
    yield d.press('Take it'); yield 500
    yield from d.say('The well hangs on the pointer. Click to set it down.')
    yield d.tap((57, 85)); yield 900; yield d.key('<Escape>'); print(d.ed.status.get())
    yield from d.say('You can also draw buildings. Draw, Walls has dungeons, ruins and town houses.')
    yield from d.menu('Draw', 'Walls'); yield 500
    yield d.press('House'); yield 700; d.shot('walls')
    yield from d.say('Choose House, press Draw and drag a box.')
    yield d.press('Draw'); yield 300
    yield from d.drag([(41, 74), (51, 82)]); yield 500
    yield from d.menu('Draw', 'Walls'); yield 300; yield d.press('Doorway'); yield 500
    yield from d.say('A Doorway opens the wall.'); yield d.press('Draw'); yield 300
    yield from d.drag([(45, 80), (47, 83)]); yield 500; yield d.key('<Escape>'); d.shot('house')
    yield from d.say('Cliffs draws high ground and crags. Go round the edge and the rock follows.')
    yield from d.menu('Draw', 'Cliffs'); yield 300; yield d.press('Crag'); yield 500; yield d.press('Draw'); yield 300
    yield from d.drag([(60,72),(64,70.5),(68,72),(69,75),(65,77),(61,76),(60,72)]); yield 600; yield d.key('<Escape>')
    yield from d.say('Scatter adds plants and stones in clumps, the way the game does.')
    yield from scatter(d, [(53,73),(58,73),(60,78),(68,79),(69,83),(62,82),(54,82),(53,73)])
    yield from d.say('Ground paints single tiles, borrowed from any map. Hold Ctrl to fill a box.')
    cb = d.kind(ttk.Combobox, d.root)[0]; yield from d.combo(cb, '3 '); yield 400
    yield from d.fillin(next(w for w in d.entries(d.root)), '168'); d.ed.brush.set('168'); yield 300
    subprocess.run(['xdotool','keydown','ctrl']); yield from d.drag([(45,84),(47,86)]); print(d.ed.status.get()); subprocess.run(['xdotool','keyup','ctrl']); yield 700; print(d.ed.status.get(), d.ed.brush.get())
    yield from d.say('Show blocking colors the squares nobody can walk on. Blocking lets you change them.')
    yield d.press('Show blocking'); yield 1800; d.shot('blocking'); yield from d.rest(); yield d.press('Show blocking')
    yield from d.cut(); kept(d, 'land')
TALK1 = '''Line Drink all you like! The well works again.
if Chain back

Line Have you got our chain?
if Asked
Answer @thanks Here is your chain.
if has @chain
take @chain
xp 500
set Chain back
Answer @raiders Where are the raiders?
Answer end Not yet.
'''
TALK2 = '''
Line Don't bother with the well. Raiders took its chain, and we can't draw a drop.
Answer @thanks We have your chain right here.
if has @chain
take @chain
money 200
xp 500
set Chain back
Answer @iron What good is a chain?
Answer @raiders Who were the raiders?
Answer @yes We'll get your chain back.
set Asked
Answer end Goodbye.

Line @iron It's iron! It was worth more than the whole village. Without it the bucket can't reach the water.
Answer @raiders Who took it?
Answer @yes We'll get your chain back.
unless Asked
set Asked
Answer end Goodbye.

Line @raiders Hadrak and his men. You can see their torches to the west. He's a defiler, and nobody here dares go near him.
Answer @iron What good is a chain?
Answer @yes We'll get your chain back.
unless Asked
set Asked
Answer end Goodbye.

Line @yes You'd do that? I have some ceramic put by. Bring me the chain and it's yours!

Line @thanks Our chain! I'll have the bucket down in no time. Here's all the ceramic I had put by.
'''
KEEPER, CHIEF, MEN, CHEST = (51,86), (21,87), ((26,86),(24,90)), (20,90)
SSURRAN = ((23.7,86.3),(19.3,86.8),(16,89),(19.1,90.3))
sheets = []
def watch(kind, kept):
    first = kind.__init__
    def init(self, *a, **k): kept.append(self); first(self, *a, **k)
    kind.__init__ = init
watch(areaeditsheet.Sheet, sheets)
def yes(d):
    """the editor's question about a new flag, answered Yes"""
    call = d.root.tk.call; box = str(d.story()) + '.__tk__messagebox'
    for _ in range(40):
        if int(call('winfo', 'exists', box)) and int(call('winfo', 'ismapped', box)): break
        yield 100
    found = [box]
    for w in found: found += d.root.tk.splitlist(call('winfo', 'children', w))
    b = next(w for w in found if 'utton' in call('winfo', 'class', w) and call(w, 'cget', '-text') in ('Yes', '&Yes')); d.shot('ask'); yield 900
    x, y = (int(call('winfo', 'root'+a, b)) + int(call('winfo', n, b))//2 for a, n in (('x', 'width'), ('y', 'height')))
    yield d.glide(x, y, 'sleep', '0.2', 'click', '1') + 700
def on_map(d, first, last):
    """a box dragged on the On the map window"""
    c = max(d.kind(tk.Canvas), key=lambda w: w.winfo_width()); ox, oy = c.winfo_rootx()-c.canvasx(0), c.winfo_rooty()-c.canvasy(0)
    yield d.glide(int(ox+first[0]*16+8), int(oy+first[1]*16+8)) + 100
    a, b = int(ox+last[0]*16+8), int(oy+last[1]*16+8); x, y = d.px; cmd = ['xdotool','mousedown','1','sleep','0.1']
    for i in range(1, 26): cmd += ['mousemove',str(int(x+(a-x)*i/25)),str(int(y+(b-y)*i/25)),'sleep','0.03']
    subprocess.Popen(cmd+['sleep','0.1','mouseup','1']); d.px = (a, b); yield 1500
def person(d):
    yield from opened(d, 'land', (50, 84))
    d.film('person')
    yield from d.say('Now the people. Objects holds everyone in the game. Find them by name.')
    yield from d.find('Villager'); yield 700
    yield from d.say('Click the picture, then the ground where they should stand.')
    yield d.tap(KEEPER); yield 900
    yield from d.say('With the villager chosen, press Scripts. Everything about a person is here.')
    yield d.press('Scripts'); yield 800; d.shot('placement')
    yield from d.say('But his quest needs a chain first. Items makes a new item out of any in the game.')
    yield d.press('Items'); yield 500
    yield from d.fillin(field(d, page(d), 'script key'), 'chain', 14)
    yield from d.say('Find base lists them all by name. A necklace will do.')
    yield d.press('Find base'); yield 800; yield from d.additem('Necklace', 'Choose', 2); yield 400
    yield from d.fillin(field(d, page(d), 'name'), 'Well Chain', 14)
    yield from d.say('Find picture shows the items of both games. This gray chain mail can pass for a chain.')
    yield d.press('Find picture'); yield 800; yield from d.additem('Chain Leg Armor', 'Choose'); yield 500; d.shot('picked')
    cs = d.kind(ttk.Combobox); print([c['values'][:3] for c in cs])
    yield from d.say('Marked as a quest item, it can\'t be sold by mistake.')
    yield from d.combo(next(c for c in cs if tuple(c['values']) == ('no','yes') and c is not next(x for x in cs if tuple(x['values']) == ('no','yes'))), 'yes')
    d.shot('chain'); yield d.press('Keep item'); yield 800
    yield from d.cut(); yield d.press('Apply'); kept(d, 'person')
def choose(d, n):
    """the placed person or thing of that number chosen"""
    d.ed.select(next(i for i, p in enumerate(d.ed.placed) if abs(p[4]) == n))
def field(d, pane, name):
    lab = lambda w: str(getattr(w,'words',None) or w.cget('text')); kids = pane.winfo_children()
    return next(b for a, b in zip(kids, kids[1:]) if isinstance(a, tk.Label) and (lab(a).split('  ')[0] == name or lab(a).startswith(name+' ') and '..' in lab(a) and not lab(a)[len(name)+1].isalnum()))
def tab(d, nb, i):
    def at(x):
        try: return nb.index(f'@{x},12')
        except tk.TclError: return None
    xs = [x for x in range(2, 600, 3) if at(x) == i]; yield d.glide(nb.winfo_rootx()+(xs[0]+xs[-1])//2, nb.winfo_rooty()+12, 'sleep','0.1','click','1') + 500
def raiders(d):
    yield from opened(d, 'talk', (30, 84))
    d.film('raiders')
    yield from d.say('The lizard men came with the copied map. Click one, and Delete takes it away.')
    for i, m in enumerate(SSURRAN):
        yield d.tap((m[0], m[1]-.9)); print('del', d.ed.stock.names.get(abs(d.ed.placed[d.ed.selected][4])))
        if not i: yield from d.rest(); d.skip(3)
        yield d.press('Delete', d.root)
    d.skip(1); yield 300
    yield from d.say('Every quest needs trouble. Put the chief and two of his men by the torches.')
    yield from d.find('Defiler'); yield 400; yield d.tap(CHIEF); yield 500
    yield from d.say('Two slave hunters will stand with him.')
    yield from d.find('Slave Hunter')
    for m in MEN: yield d.tap(m); yield 400
    for n, m in enumerate(MEN):
        if n: d.skip(1.6)
        yield d.tap((m[0], m[1]-.9)) if n == 0 else d.tap((m[0], m[1]-.9)); print('man', d.ed.placed[d.ed.selected])
        yield d.press('Scripts'); yield 300; yield d.press('Attack on sight'); yield 400
        if not n: yield from d.say('Attack on sight makes a foe. A group name makes them fight together.')
        if n: d.skip(1); yield from d.say('The second man joins the same group.')
        yield from d.fillin(d.entries()[0], 'Raiders', 16)
        if not n:
            yield from d.combo(next(c for c in d.kind(ttk.Combobox) if 'Torch' in c['values']), 'Torch')
            yield from d.say('What they carry here is what they drop. This one holds a torch at night.')
            yield from d.additem('Chatkcha'); d.shot('man')
        yield d.press('Apply'); yield 400
    yield from d.cut(); kept(d, 'raiders')
def chief(d):
    yield from opened(d, 'raiders', (30, 84)); choose(d, 258); yield 200
    d.film('chief')
    yield from d.say('Now the chief. He joins the same group, and carries the stolen chain.')
    yield d.press('Scripts'); yield 300; yield d.press('Attack on sight'); yield 400
    yield from d.fillin(d.entries()[0], 'Raiders', 16)
    yield from d.additem('Well Chain')
    yield from d.say('Sheet opens his character sheet. Change anything on it.')
    sheets.clear(); yield d.press('Sheet'); yield 700; top = d.top(); box = sheets[0].boxes
    nb = sheets[0].tabs; panes = [nb.nametowidget(t) for t in nb.tabs()]
    d.zoom(1.4, nb, .5, .42)
    yield from d.fillin(box['name'], 'Hadrak', 12); yield from d.combo(box['sex'], 'Male')
    yield from d.say('Character has the scores, the classes and the levels.')
    for k, v in (('STR','16'),('CON','16'),('INT','17')): yield from d.fillin(box[k], v, 12)
    yield from d.say('Hadrak is a defiler. We make him a psionicist too, both at level 6.')
    yield from d.fillin(box['level 1'], '6', 12); yield from d.combo(box['class 2'], 'Psionicist'); yield from d.fillin(box['level 2'], '6', 12)
    d.shot('abilities'); yield from tab(d, nb, 1)
    yield from d.say('Fighting has hit points, armor class, THAC0, saves and attacks.')
    yield from d.fillin(box['hp'], '42', 12)
    yield from d.say('One button fills in the THAC0 and saves of his classes.')
    yield d.press('Fill in THAC0 and saves'); yield 900; d.shot('fighting'); yield from tab(d, nb, 2)
    yield from d.say('Magic is where the powers are. Give him points to use them.')
    yield from d.fillin(box['psp'], '60', 12)
    yield from d.say('Choose a list of psionic powers. The text below tells you what is in it.')
    yield from d.combo(box['psionic set'], box['psionic set'].caption_of(4)); yield 600; d.shot('magic')
    yield from d.say('Or pick his spells one by one, the mod\'s new ones among them.')
    yield d.press('Spells of its own'); yield 700
    a, b = d.kind(tk.Listbox); rows = [a.get(i) for i in range(a.size())]; print(len(rows), rows[:80])
    for w in ('Magic Missile', 'Mirror Image', 'Stinking Cloud', 'Lightning Bolt'):
        if w == 'Mirror Image': d.skip(2)
        i = next((i for i, r in enumerate(rows) if w.lower() in r.lower()), None)
        if i is None: print('no spell', w); continue
        yield d.choose(a, i); yield 200; yield d.press('Add'); yield 200
    d.skip(1); d.shot('spells'); yield 1500; yield d.press('Keep spells'); yield 400
    yield from tab(d, nb, 3)
    yield from d.say('Gear is what he wears and holds. Find lists what goes in each place. He drops it when he falls.')
    d.shot('gear0'); print('gear', sheets[0].gear.keys())
    hand = sheets[0].gear['3']; yield d.press('Find', hand); yield 800; yield from d.additem('Quarterstaff', 'Choose'); yield 500
    d.shot('gear'); yield 700; yield d.press('Keep changes'); yield 500; print(d.title())
    d.zoom(); yield 500; yield from d.say('When killed runs when he dies. Here it tells the quest that Hadrak is gone.')
    yield d.press('When killed'); yield 400
    d.zoom(1.7, d.text()); yield from d.fillin(d.text(), 'set Hadrak dead\nmessage Hadrak falls, and a heavy iron chain with him.', 30); d.shot('killed'); yield 900; yield from d.rest(); d.zoom(); yield 600
    yield d.press('Back'); yield from yes(d)
    yield from d.cut(); yield d.press('Apply'); kept(d, 'chief')
def select(d, sq):
    yield d.tap((sq[0], sq[1]-.6)); print('selected', d.ed.selected is not None and d.ed.placed[d.ed.selected])
def talk(d):
    yield from opened(d, 'person', (50, 84)); choose(d, 73); yield 200
    yield d.press('Scripts'); yield 300
    d.film('talk')
    yield from d.say('Back on Placement, press Talk to write what the villager says.')
    yield d.press('Talk'); yield 700
    yield from d.say('Faces has every face in the game. Pick one for the talk.')
    yield d.press('Faces'); yield 1600; yield from d.rest(); yield from d.fillin(d.kind(tk.Entry)[0], 'villager', 14); yield 900; d.shot('faces')
    c = d.kind(tk.Canvas)[0]; yield d.glide(c.winfo_rootx()+OFF, c.winfo_rooty()+45, 'sleep', '0.2', 'click', '1') + 800; print(d.title())
    t = d.text(); yield from d.say('Line is their words. Answer is a reply, and where it leads.')
    d.zoom(1.9, t, .7, .4); yield from d.fillin(t, TALK1, 30); yield from d.say('Under them go the steps. set and if use flags, which remember what has happened.')
    yield from d.rest(); d.skip(5); yield from d.fillin_more(t, TALK2, 75); d.skip(1); t.see('1.0'); yield 800; d.shot('talk')
    yield from d.say('The list beside it follows each answer, so you can see nothing is left hanging.')
    yield d.over(d.kind(tk.Listbox)[0]); yield 900; d.zoom()
    yield from d.say('You don\'t have to know the words. Click a line and press Add.')
    b = t.bbox('8.0'); yield d.glide(t.winfo_rootx()+b[0]+60, t.winfo_rooty()+b[1]+8, 'sleep', '0.1', 'click', '1') + 500; print('line', t.get('insert linestart', 'insert lineend'))
    yield d.press('Add'); yield 700; w = d.top(); groups, names = d.kind(tk.Listbox)
    yield d.choose(groups, groups.get(0, 'end').index('The party')); yield 500
    yield from d.say('It lists everything a script can do. Here, the villager pays for the chain.')
    yield d.choose(names, names.get(0, 'end').index('Give ceramic pieces')); yield 500
    yield from d.fillin(d.kind(tk.Entry)[0], '200', 10); yield 700; d.shot('add'); yield from d.rest(); yield d.press('Add'); yield 700
    d.shot('added'); print('rows', t.get('1.0', '12.0')); yield from d.rest()
    yield from d.say('Try the talk plays the conversation here, without starting the game.')
    yield d.press('Try the talk'); yield 900; d.shot('try1'); 
    for n in (1, 1):  # (Who were the raiders?, then We'll get your chain back: the replies are pictures of their words)
        yield from d.rest(); w = [w for w in d.every(d.top()) if isinstance(w, tk.Label) and isinstance(getattr(w, 'photos', None), tuple)][n]; yield d.push(w) + 2400
    d.shot('try2')
    yield from d.rest(); yield d.key('<Escape>'); yield 300
    yield from d.say('Asked and Chain back are new, so the editor offers to make those flags for you.')
    yield d.press('Apply'); yield from yes(d); yield from yes(d); yield 600
    yield from d.cut(); kept(d, 'talk')
SCATTER = (0, 1, 4)
OFF = 60
WAKE = (54, 52)
def page(d):
    """the frame that holds the item boxes"""
    return d.entries()[0].master
def treasure(d):
    yield from opened(d, 'chief', (30, 84))
    d.film('treasure')
    yield from d.say('Next, treasure. Find a chest and set it down behind the chief.')
    yield from d.find('1564'); yield 400; yield d.tap(CHEST); yield 700
    yield from d.say('You can make the treasure too. On Items, start from a long sword.')
    yield d.press('Scripts'); yield 500; yield d.press('Items'); yield 400; yield d.press('New'); yield 300; d.skip(1.5)
    yield from d.fillin(field(d, page(d), 'script key'), 'dustfang', 14)
    yield d.press('Find base'); yield 800; yield from d.additem('Long Sword', 'Choose'); yield 400
    yield from d.fillin(field(d, page(d), 'name'), 'Dustfang', 14); d.skip(1)
    yield from d.say('Give it a bonus of 2. Anything left blank stays as it was on the long sword.')
    yield from d.fillin(field(d, page(d), 'bonus'), '2', 10); yield 500; d.shot('sword')
    yield d.press('Keep item'); yield 700
    yield d.press('Placement'); yield 500; d.shot('chest0')
    yield d.press('Choose loot'); yield 600
    yield from d.say('Choose loot fills the chest. Double-click an item, or press Add item.')
    for w, n in (('Dustfang', 0), ('Gem', 1), ('Gem', 4)):
        yield from d.additem(w, n=n); yield 300
        if not n: d.skip(2)
    d.skip(1); yield 900
    d.shot('loot')
    yield from d.say('A chest can also be locked, for a thief or a key, and trapped.')
    c = next(c for c in d.kind(ttk.Combobox) if 'skill open locks' in c['values']); d.reveal(c)
    yield d.over(c) + 1200; yield from d.rest()
    yield from d.cut(); yield d.press('Apply'); yield 300; kept(d, 'treasure')
def trigger(d):
    yield from opened(d, 'treasure', (34, 84)); d.ed.select(None)
    d.film('trigger')
    yield from d.say('A trigger runs when the party walks into a box. Choose Story, New trigger.')
    yield from d.menu('Story', 'New trigger'); yield 400
    yield from d.say('Drag it across the way into the camp.')
    yield from d.drag([(30, 83), (31, 92)]); yield 700; d.shot('trig')
    yield from d.say('It can show a message, start a fight, play a sound or move the party.')
    d.zoom(1.7, d.text()); yield from d.fillin(d.text(), TRIG, 24); yield 500; d.shot('trig2')
    yield from d.say('The flag Camp seen makes this message show only once.')
    yield from d.rest(); d.zoom(); yield 500
    yield d.press('Apply'); yield from yes(d); yield 800
    yield from d.cut(); kept(d, 'trigger')
TRIG = 'unless Camp seen\nset Camp seen\nmessage You smell smoke. Voices come from the torches ahead.'
QUEST = ('The Dry Well', '', "Raiders took the iron chain from a village well. The well's keeper wants it back.",
    'The chain is back and the bucket reaches the water again.', 'Asked', 'Chain back', 'Hadrak dead, Chain back')
def quest(d):
    yield from opened(d, 'trigger', (50, 84)); d.ed.select(None)
    yield d.press('Scripts'); yield 300
    d.film('quest')
    yield from d.say('Quests puts the story in the party\'s Journal.')
    yield d.press('Quests'); yield 400; yield d.press('New'); yield 400
    d.zoom(1.45, d.entries()[2], .2)
    for i, (b, t) in enumerate(zip(d.entries(), QUEST)):
        if i == 4: yield from d.say('It opens when Asked is set, and ends with Chain back. Steps are counted on the way.')
        if t: yield from d.fillin(b, t, 45 if len(t) > 30 else 18)
    yield 700; d.shot('quest'); yield from d.rest(); d.zoom(); yield 400
    yield from d.say('This map sets the sky, the music and more for the whole place.')
    yield d.press('This map'); yield 500; cb = d.kind(ttk.Combobox)[0]; print(cb['values']); yield from d.combo(cb, 'open'); yield 900; d.shot('thismap'); yield from d.rest()
    yield from d.cut(); yield d.press('Apply'); kept(d, 'quest')
def door(d):
    yield from opened(d, 'quest', (88, 82), 'Objects'); d.ed.select(None)
    d.film('door')
    yield from d.say('The party needs a way in. Doorway joins your map to another.')
    yield d.press('Doorway'); yield 500; lb = d.kind(tk.Listbox)[0]
    rows = [lb.get(i) for i in range(lb.size())]; print(d.title(), rows[:5])
    yield d.choose(lb, next(i for i, r in enumerate(rows) if r.split()[0] == '3')); yield 500; yield d.press('Choose'); yield 700
    yield from d.say('Drag the way out on your map, then click where the party arrives.')
    for k, v in (('inside', ((90,79),(90,85))), ('enter', ((86,82),)), ('outside', ((118,78),(118,82))), ('leave', ((114,80),))):
        if k == 'outside': d.see(114, 80); yield 500; yield from d.say('Then do the same on the other map, here Gedron.')
        print('  ', d.ed.prompt.cget('text')); d.shot('door-'+k)
        if len(v) > 1: yield from d.drag(list(v))
        else: yield d.tap(v[0])
        yield 700
    print(d.ed.layout.get('door')); yield 500
    yield from d.cut(); kept(d, 'door')
def check(d):
    yield from opened(d, 'door', (48, 84)); d.ed.select(None)
    d.film('check')
    yield from d.say('Check area reads the whole map and lists anything that would go wrong.')
    yield d.press('Check area'); yield 1600; print(d.title(), [l.get(0,'end') for l in d.kind(tk.Listbox)]); d.shot('check'); yield from d.rest()
    yield from d.say('It found one thing: the party can walk round our trigger.'); lb = d.kind(tk.Listbox)[0]; yield d.over(lb, 200) + 900; yield from d.rest()
    yield d.press('Close'); yield 300
    yield from d.say('So make the trigger longer, and check again.')
    yield from d.menu('Story', 'Triggers'); yield 300; yield d.press('On the map'); yield 900
    yield from d.say('On the map lets you drag the new box in place of typing numbers.')
    yield from on_map(d, (30, 79), (31, 95)); d.shot('onmap'); yield from d.rest(); yield d.press('Done'); yield 700; print(d.entries()[0].get()); yield d.press('Apply'); yield 500
    yield from d.say('Nothing is left to mend.'); yield d.press('Check area'); yield 1400; print([l.get(0,'end') for l in d.kind(tk.Listbox)]); d.shot('check2'); yield from d.rest(); yield d.press('Close'); yield 300
    yield from d.say('Save it. The Loader will build the map into the game from now on.')
    yield d.press('Save'); yield 900; print(d.ed.status.get())
    yield from d.say('To try it at once, press Test from here and click where to start.')
    yield d.press('Test from here'); yield 400; yield d.tap((49, 88)); yield 900; d.shot('test'); yield from d.rest()
    yield d.over(d.button('Start the game')) + 900
    yield from d.cut(); kept(d, 'check')
def more(d):
    yield from opened(d, 'check', (46, 84)); d.ed.select(None)
    d.film('more')
    yield from d.say('There is more to try. Ready-made sets up a whole quest from a few boxes.')
    d.skip(1.6); yield from d.find('Druid'); yield 300; yield d.tap((45, 91)); yield 500; d.skip(1)
    yield d.press('Scripts'); yield 300; yield d.press('Ready-made'); yield 900
    yield d.press('Find', nth=0); yield 800; yield from d.additem('Long Sword', 'Choose'); yield 900
    yield from d.say('Choose what was stolen, and the words are there to change.'); d.shot('ready'); yield 900; yield from d.rest()
    yield d.press('Make it'); yield 900
    yield from d.say('It writes the talk and makes the flags and the Journal entry.'); d.shot('made'); yield from d.rest()
    yield d.press('Apply'); yield 500
    yield from d.say('Merchant gives anyone a shop.')
    d.skip(1.6); yield from d.find('Merchant'); yield 300; yield d.tap((48, 89)); yield 500; d.skip(1)
    yield d.press('Scripts'); yield 300; yield d.press('Merchant'); yield 400
    yield from d.say('Add what they sell, and set a price if you want one.')
    for w in ('Shield', 'Chatkcha'):
        yield from d.additem(w); d.skip(1.8)
    d.skip(1); yield 600
    d.shot('shop'); yield from d.rest()
    yield d.press('Healer'); yield 300
    yield from d.say('Healer writes a healer\'s talk for you, ready to change.')
    yield 900; d.shot('healer'); yield from d.rest()
    yield d.press('Merchant'); yield 200; yield d.press('More'); yield 300; yield d.press('Visits'); yield 300
    yield from d.say('Visits brings people in by chance, or only at night.'); yield 500; d.shot('visits'); yield from d.rest()
    yield d.press('Apply'); yield 400
    yield from d.say('Borrow pictures from Wake of the Ravager, or from the Grey Isles.')
    yield d.press('WotR art', d.root); yield 900; d.shot('wart'); yield from d.rest()
    yield d.press('Isles art', d.root); yield 1100; d.shot('iart'); yield d.press('SL art', d.root)
    yield from d.cut(); print('ok')
def stock(d):
    d.ed.start(areas.Stock('/tmp/film/sl','sl'), dict(game='sl', source=3, area=98, version=1)); yield 900
    import copy; d.ed.saved = copy.deepcopy(d.ed.layout)
    d.film('stock')
    yield from d.say('To learn how the game did it, open one of its maps.')
    yield from d.menu('File', 'Open a game map'); yield 600; print(d.title()); d.shot('opengame')
    lb = d.kind(tk.Listbox)[0]; rows = [lb.get(i) for i in range(lb.size())]; print(rows[:4])
    yield d.choose(lb, next(i for i, r in enumerate(rows) if r.split()[0] == '3')); yield 500
    b = [w['text'] for w in d.every(d.top()) if isinstance(w, tk.Button)]; print(b); yield d.press(b[0]); yield 900
    yield from d.pan(96, 76, 40)
    yield from d.say('With What\'s here on, click anyone to read what they say and do.')
    try: d.button("What's here", d.root); yield d.press("What's here", d.root)
    except LookupError: yield from d.menu('View', "What's here")
    yield 900; d.shot('here0')
    yield d.glide(442, 394, 'sleep', '0.1', 'click', '1') + 1500; d.shot('here'); yield 1500
    yield from d.cut()
def wake(d):
    d.ed.start(areas.Stock('/tmp/film/rav','wotr'), dict(game='wotr', source=int(os.environ.get("SRC","50")), area=91, version=1, name='New map')); yield 1200
    yield d.press('Objects', d.root); yield 300
    d.film('wake')
    yield from d.say('All of it works for Wake of the Ravager too, with that game\'s maps, people and items.')
    yield from d.pan(60, 50, 70); d.shot('wake')
    yield from d.say('Here is a fighter from that game, ready for a talk, a fight or a shop.')
    yield from d.find('Lord Warrior'); yield 300; yield d.glide(1210, 560, 'sleep', '0.1', 'click', '1') + 900; yield d.press('Scripts'); yield 1200; d.shot('wake2'); yield from d.rest()
    yield from d.cut()
if __name__ == '__main__': run(globals()[sys.argv[1]])
