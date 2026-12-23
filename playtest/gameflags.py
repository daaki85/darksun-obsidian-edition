# gameflags.py [F=0|1 ...] [nN=V ...]: set the game's script flags (F, read with var 141) and global numbers (nN, var 135) in memory, then show the ones named (flag 512 Mirlon's gem given, n137 the pens' door reply, 2026-11-29).
# From n200 up a number is half of a long one, as in a layout: n214 the low 16 bits of long number 7, n215 the high ones.
# Memory only: never save after (PLAYTESTING.md rule 8). Flags have no place in memory at times
# (game.flags_ready): then nothing is set.
import os, sys, struct
args = sys.argv[1:]; sys.argv = sys.argv[:1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
from dsloader import game, quests
numbers = game.numbers_pointer(gd)  # (the live table, there in a new game before its first save: Codex's review of PR 758)
longs = game.longs_pointer(gd)


def place(n):
    return numbers + n * 2 if n < quests.NUMBER_COUNT else longs + (n - quests.NUMBER_COUNT) * 2


def shown(k):
    if not k.startswith('n'):
        return int(gd.flag(int(k)))
    return struct.unpack('<h', g.read(place(int(k[1:])), 2))[0] if numbers else None


for a in args:
    k, _, v = a.partition('=')
    if v and k.startswith('n') and not numbers:
        print(f"{k}: the numbers have no place in memory here, not set")
    elif v and k.startswith('n'):
        g.write(place(int(k[1:])), struct.pack('<H', int(v) & 0xffff))
    elif v:
        gd.set_flag(int(k), v == '1')
print(' '.join(f"{k}={shown(k)}" for k in (a.partition('=')[0] for a in args)), 'leader', gd.party_position())
