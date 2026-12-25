# castfight.py SECONDS PLAN: a fight with spells. On a caster's turn it casts by the plan file, one spell a turn; the turn's
# rest, and whoever isn't in the plan, goes to the game's Computer Control (which never casts by itself). Ends with the fight.
#   A plan line: MEMBER RULE Spell Name     (3 strongman Hold Person), each used once, in order; # starts a remark.
#   RULE: near, strong (most hit points), strongman (no golem), areaN (the foe with the most others within N units and no
#   one of the party in it), named:Moon,Maxt (the weakest whose name begins so, the party's own not spared), mN (a touch
#   spell on member N, 0-3: Stoneskin), self (one cast by its icon alone).
#   A rule that finds nobody leaves its spell for a later turn. With a wall or a cloud in the way the caster walks up to
#   7 squares to one it sees the foe from.
# castfight.py learn KIND LEVEL...: teaches it the USE screen's pages first (that screen open on KIND, Wizard, Priest or
#   Psionic, at the first LEVEL given; the levels in the LEVEL button's order). Kept in $PLAYTEST_WORK/castpages.txt.
# What it cast is in $PLAYTEST_WORK/castplan.used (delete it for a new fight). PARTY_N=3 for a party of three.
import os, struct, subprocess, sys, time
from collections import deque
ARGS = sys.argv[1:]
sys.argv = ['x']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
from PIL import Image
USED, PAGES, SHOT = (os.path.join(WORK, n) for n in ('castplan.used', 'castpages.txt', 'castfight.png'))
PORTRAITS = (66, 62), (112, 62), (66, 108), (112, 108)
LEVEL_BUTTON, KIND_BUTTON, RETURN_TO_GAME = (196, 171), (150, 171), (266, 171)
MEMBERS = int(os.environ.get('PARTY_N', game.PARTY_SIZE))
FOES = 2  # a creature record's side: 1 the party, 2 its foes, 4 bystanders
NEAR = 260  # map units: about what the view shows from its middle


def saved(path):
    return eval(open(path).read()) if os.path.exists(path) else {}


def tool(*command):
    return subprocess.run(command, capture_output=True, cwd=PT).returncode


def click(x, y, how='left'):
    tool('python3', 'click.py', str(x), str(y), how)


def key(name):
    tool('xdotool', 'key', '--window', WINDOW, name)


def word(image, box):
    """A button's word as light and dark dots, to tell the pages apart."""
    return ''.join('1' if p > 110 else '0' for p in image.crop(box).convert('L').tobytes())


def page():
    """(the level's word, the kind's word) on the USE screen now."""
    click(20, 190, 'none')
    time.sleep(.4)  # (a word under the pointer is lit)
    tool('sh', 'shot.sh', SHOT)
    image = Image.open(SHOT).convert('RGB').resize((320, 200))
    return word(image, (206, 166, 220, 178)), word(image, (134, 166, 172, 178))


def say(text):
    print(time.strftime('%H:%M:%S'), text, flush=True)


def hit_points(creature):
    return struct.unpack_from('<h', gd.creature(creature), 0)[0]


def position(combatant):
    return struct.unpack('<HH', g.read(ds * 16 + game.POSITIONS + combatant * 32, 4))


def apart(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def computer_control(member, on):
    at = game.far_pointer(g, ds, game.CREATURES_PTR) + member * game.CREATURE_SIZE + 0x21
    flags = g.read(at, 1)[0]
    g.write(at, bytes([flags | 0x20 if on else flags & ~0x20]))


def spellbook(member):
    """{spell name: (kind, level, its place on that page)} of the spells known."""
    known = g.read((ds - 0xB56) * 16 + 0x168 + member * 0x8A, 0x8A)
    book, count = {}, {}
    for spell in (n for n in range(0x8A) if known[n] & 0xF):
        level, kinds = g.read((gd.load_seg + game.SPELL_LEVELS_SEG) * 16 + game.SPELL_LEVELS_OFF + spell * 7, 2)
        for kind, bit in game.MAGIC_KINDS:
            if kinds & bit:
                place = count[kind, level] = count.get((kind, level), -1) + 1
                book.setdefault(gd.spell_name(spell), (kind, level, place))
    return book


def slots(member, kind, level):
    return g.read(ds * 16 + game.SLOTS_LEFT[kind] + member * game.SLOTS_STRIDE + level, 1)[0]


def held():
    """The creatures and combatants already paralysed: a second Hold on them is a slot lost."""
    return {effect[0] for effect, change, seconds in gd.effects_left()
            if game.effect_text(effect, change, seconds).startswith(('Paralyzed', 'Held'))}


def foes(member, rule, name):
    """The combatants RULE picks for the spell, best first, at most three; [] for nobody."""
    me, still = position(member), held()
    found = []
    for combatant, creature in gd.combatants().items():
        if creature < game.PARTY_SIZE or hit_points(creature) <= 0 or apart(position(combatant), me) > NEAR \
                or gd.creature(creature)[game.CREATURE_SIDE] != FOES:
            continue
        if name.startswith('Hold') and {combatant, creature} & still:
            continue
        if rule.startswith('named:') and not gd.creature_name(creature).startswith(tuple(rule[6:].split(','))):
            continue
        if rule == 'strongman' and 'Golem' in gd.creature_name(creature):
            continue
        found.append(combatant)
    at = {c: position(c) for c in found}
    if rule.startswith('named:'):
        return sorted(found, key=lambda c: hit_points(gd.combatant_creature(c)))[:3]
    if rule.startswith('area'):
        reach = int(rule[4:])
        friends = [position(m) for m in range(MEMBERS) if hit_points(m) > 0]
        clear = [c for c in found if all(apart(at[c], f) > reach + 20 for f in friends)]
        return sorted(clear, key=lambda c: -sum(apart(at[c], o) <= reach for o in at.values()))[:1]
    if rule.startswith('strong'):
        return sorted(found, key=lambda c: -hit_points(gd.combatant_creature(c)))[:3]
    return sorted(found, key=lambda c: apart(at[c], me))[:3]


def blocked(gm, a, b):
    """Whether a wall or a spell's cloud lies on the line between two squares, their own included."""
    n = max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 4 or 1
    for i in range(1, n):
        v = gm[round(a[1] + (b[1] - a[1]) * i / n) * 128 + round(a[0] + (b[0] - a[0]) * i / n)]
        if v & 0x80 or 96 != v >= 64:
            return True
    return bool(gm[a[1] * 128 + a[0]] & 0x80 or gm[b[1] * 128 + b[0]] & 0x80)


def step_clear(member, targets):
    """Arrow keys to the nearest square the first target is seen from; None when there is none within 7."""
    gm = live_map()
    sq = lambda p: (p[0] // 16, p[1] // 16)
    start = sq(position(member))
    taken = {sq(position(c)) for c in gd.combatants()} - {start}
    for t in targets[:3]:
        goal, prev, q = sq(position(t)), {start: None}, deque([(start, 0)])
        while q:
            c, d = q.popleft()
            if not blocked(gm, c, goal):
                keys = []
                while prev[c]:
                    c, k = prev[c]
                    keys.append(k)
                for k in reversed(keys):
                    key(k)
                    time.sleep(.6)
                if keys:
                    say(f'{gd.creature_name(member)} steps {len(keys)} for a clear line')
                return t
            if d < 7:
                for k, x, y in (('Up', 0, -1), ('Down', 0, 1), ('Left', -1, 0), ('Right', 1, 0)):
                    m = (c[0] + x, c[1] + y)
                    if m not in prev and m not in taken and gm[m[1] * 128 + m[0]] & 0x7F in (0, 96):
                        prev[m] = (c, k)
                        q.append((m, d + 1))
    return None


def open_page(member, kind, level):
    """The USE screen up at the spell's page: False when the turn went or the page never came."""
    for _ in range(3):
        if page()[1] in pages:
            break
        if gd.whose_turn() != member:
            return False
        key('u')
        time.sleep(1.2)
    else:  # (another menu is up: END, with no Move left)
        return False
    for _ in range(8):
        level_word, kind_word = page()
        if pages.get(kind_word) != kind:
            click(*KIND_BUTTON)
        elif pages.get(level_word) != level:
            click(*LEVEL_BUTTON)
        else:
            return True
        time.sleep(.5)
    say(f'no page for {kind} level {level}: teach it with "learn"')
    click(*RETURN_TO_GAME)
    return False


def cast(member):
    """The first spell of the plan there is a slot and a target for."""
    book, who = spellbook(member), gd.creature_name(member)
    for number, (rule, name) in enumerate(plan[member]):
        kind, level, place = book.get(name, (None, 0, 0))
        if number in used.setdefault(member, []) or not kind or not slots(member, kind, level):
            continue
        portrait = rule == 'self' or rule[:1] == 'm'
        targets = [] if portrait else foes(member, rule, name)
        if not targets and not portrait:
            continue
        if not portrait:
            t = step_clear(member, targets)
            if t is None:
                continue
            targets = [t] + [o for o in targets if o != t]
            if gd.whose_turn() != member:
                return
        if not open_page(member, kind, level):
            return
        before = slots(member, kind, level)
        click(176 + 18 * (place % 5), 59 + 20 * (place // 5))
        time.sleep(1)
        if portrait:
            if rule != 'self':
                click(*PORTRAITS[int(rule[1:])])
                time.sleep(1)
        elif page()[1] in pages:  # (the screen stays: a caster hit before the turn has every icon crossed out)
            say(f'{who}, {name}: crossed out')
            click(*RETURN_TO_GAME)
            return
        for target in targets:  # (a spell of several targets asks for the next one)
            if gd.whose_turn() != member:
                break
            tool('python3', 'viewto.py', *map(str, position(target)))
            (x, y), (left, top) = position(target), struct.unpack('<hh', g.read(ds * 16 + CAMERA, 4))
            click(x - left, y - top - 10)
            time.sleep(1.1)
        if slots(member, kind, level) >= before and gd.whose_turn() == member:
            tool('python3', 'click.py', '60', '60', 'right')  # (a refused aim off the pointer, or nothing goes on)
            time.sleep(.8)
        used[member].append(number)
        open(USED, 'w').write(repr(used))
        say(f'{who}, {name}: ' + ('cast' if slots(member, kind, level) < before else 'no slot gone yet, see the dice log'))
        return


pages = saved(PAGES)
WINDOW = subprocess.run(['xdotool', 'search', '--class', 'dosbox'], capture_output=True, text=True).stdout.split()[0]
if ARGS[0] == 'learn':
    for level in map(int, ARGS[2:]):
        level_word, kind_word = page()
        pages[level_word], pages[kind_word] = level, ARGS[1]
        click(*LEVEL_BUTTON)
        time.sleep(.6)
    open(PAGES, 'w').write(repr(pages))
    sys.exit()
used, plan = saved(USED), {}
for line in open(ARGS[1]):
    words = line.split('#')[0].split()
    if words:
        plan.setdefault(int(words[0]), []).append((words[1], ' '.join(words[2:])))
end, off, turn, since, tried = time.time() + float(ARGS[0]), 0, None, time.time(), False
boxes = 0  # message boxes clicked on in this turn
while time.time() < end and off < 4:
    if not gd.fight_on():
        off += 1  # (the flag is down a moment between two waves)
        time.sleep(1)
        continue
    off = 0
    if boxes < 4 and tool('sh', 'msgbox.sh') == 0:  # (one that four clicks leave up is a wall of the box's colour)
        tool('sh', 'boxclick.sh')
        boxes += 1
        continue
    now = gd.whose_turn()
    if now != turn:
        boxes = 0
        turn, since, tried = now, time.time(), False
        for member in range(MEMBERS):
            computer_control(member, member not in plan)
    if now is not None and 0 <= now < MEMBERS:
        if now in plan and not tried:
            tried = True
            cast(now)
            since = time.time()
            if gd.whose_turn() == now:  # (Computer Control does nothing under an aim or a sword left on the pointer)
                tool('python3', 'pointer.py', 'walk', '160', '150')
                computer_control(now, True)
        elif time.time() - since > 25:  # (nothing it can do. With no Move left the END menu is up, where E is END TURN)
            tool('python3', 'pointer.py', 'walk', '160', '150')
            key('e')
            time.sleep(2)
            if gd.whose_turn() == now and gd.fight_on():  # (no menu was: E opened the Effects screen. Q brings the menu)
                click(*RETURN_TO_GAME)
                time.sleep(1)
                key('q')
                time.sleep(1.5)
                key('e')
            since = time.time()
    time.sleep(.35)
print('the fight is still on' if gd.fight_on() else 'over')
