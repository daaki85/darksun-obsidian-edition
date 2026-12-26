# talkpick.py WHAT...: works an open talk of Shattered Lands by its words. Each WHAT is one of
#   "The reply's words"  picks that reply, on whatever page of the list it stands
#   c                    clicks on a line that has no replies
#   @NAME                takes a picture, $WORK/talk-NAME.png, with the pointer off the words
# and prints what the talk log then says. MORE goes to the last five, not a row on, so the page is read from the
# game (the first row shown, DS:1F0Bh). NOT OFFERED: no such reply; the ones there are listed, and nothing is clicked.
#   python3 talkpick.py "Tell us about the isles." @isles "Goodbye."
import sys, re, subprocess, time
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
FIRST_ROW = 0x1F0B; SHOWN = 5
LOG = os.path.join(WORK, 'dice.txt')

def lines():
    return open(LOG, errors='replace').read().split('\n')

def replies():
    """The open talk's replies, from the end of the talk log."""
    rows = []
    for line in reversed(lines()):
        row = re.match(r'^ +\d+\. ?(.*)$', line)
        if row:
            rows.insert(0, row.group(1).strip())
        elif rows or 'What do you say' in line:
            break
    return rows

def click(x, y, *how):
    subprocess.run([sys.executable, 'click.py', str(x), str(y), *how], cwd=PT, stdout=subprocess.DEVNULL, timeout=8)

def first_row():
    return struct.unpack('<H', g.read(ds * 16 + FIRST_ROW, 2))[0]

def pick(words):
    rows = replies()
    if words not in rows:
        sys.exit(f'NOT OFFERED: {words} {rows}')
    row = rows.index(words)
    for _ in range(4):
        first = first_row()
        if first <= row < first + SHOWN:
            break
        click(312, 188 if row > first else 152); time.sleep(.4)
    click(30, 157 + 8 * (row - first_row()))

for what in sys.argv[1:]:
    if what.startswith('@'):
        click(10, 104, 'none'); time.sleep(.3)
        subprocess.run(['sh', 'shot.sh', os.path.join(WORK, f'talk-{what[1:]}.png')], cwd=PT, stdout=subprocess.DEVNULL)
        continue
    before = len(lines())
    click(152, 98) if what == 'c' else pick(what)
    for _ in range(12):
        time.sleep(.4)
        if len(lines()) > before + 1:
            break
    time.sleep(.6)
    print('\n'.join(line for line in lines()[before - 1:] if line.strip()))
