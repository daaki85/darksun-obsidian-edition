# profcheck.py LOG...: a dice log of a proficiency fight (proffight.sh, ravproffight.sh) checked against the game: every attack's
# HIT or miss against its needed number, and every hit's worked-out damage against the hit points the game took off (both in the
# order they came, a target at a time; a fight that mends its party between passes skips what the mending hid). Then the lines that name a
# proficiency, one of each kind, with how often it came.
import re, sys
from collections import Counter, defaultdict
NAMES = ('Taunting', 'Armor Skill', 'Arena Acting', 'Identify Weakness', 'Blind-fighting', 'Tactics', 'Exploit Weakness', 'Relentless',
         'Alertness', 'Camouflage', 'Hunting', 'Strong Draw', 'Seasoned Hunter', 'Off-hand Expertise', 'Tend Wounds', 'Tumbling', 'tumbles',
         'enraged', 'Juggling', 'Close-quarter', 'backstab (the dice', 'save against paralysis')
for path in sys.argv[1:]:
    lines = open(path, errors='replace').read().split('\n')
    wrong, hits, attacks, matched = [], defaultdict(list), 0, 0
    kinds, first = Counter(), {}
    for n, line in enumerate(lines, 1):
        m = re.match(r'.* attacks .*: d20 = (\d+).*needs (\d+)\+.*-> (HIT|miss)', line)
        if m:
            attacks += 1
            d, need, out = int(m[1]), int(m[2]), m[3]
            if (d >= need and d != 1 or d == 20) != (out == 'HIT') and '(Paralyzed)' not in line and '(Juggling)' not in line:   # (a held foe is hit by itself)
                wrong.append((n, line))
        if re.match(r'\s+THAC0 \d+ base, ', line):   # (the log's own sum didn't come to the game's THAC0)
            wrong.append((n, line))
        m = re.match(r'  (.+) hits (.+) for (\d+):', line)
        if m:
            hits[m[2]].append((n, int(m[3])))
        m = re.match(r'  (.+) now -?\d+/\d+ HP \(-(\d+)\)', line)
        if m and hits[m[1]]:
            total, took = int(m[2]), []
            while hits[m[1]] and sum(took) < total:
                at, amount = hits[m[1]].pop(0); took.append(amount)
            down = int(re.search(r'now (-?\d+)/', line)[1]) <= 0   # (the last blow takes no more than what is left)
            if sum(took) == total or down and sum(took) >= total: matched += 1
            else: wrong.append((n, f'{line.strip()}: the hits before it say {took}'))
        if any(name in line for name in NAMES) and not line.startswith('Chosen'):
            kind = re.sub(r'\[?-?\d+\]?', '#', line)
            kinds[kind] += 1; first.setdefault(kind, (n, line))
    print(f'== {path}: {attacks} attacks, {matched} hit point changes as worked out, {len(wrong)} not as worked out')
    for n, line in wrong: print(f'  WRONG {n}: {line}')
    for kind, count in kinds.items(): print(f'  {count:3} x line {first[kind][0]}: {first[kind][1].strip()}')
