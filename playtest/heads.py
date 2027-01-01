# heads.py: the double spear's and the lotulis' tables in the running game's helper (twoheads.py): who is too dull for the twirl,
# who parries, the round each creature saw the twirl in. Read only. In the sequel run it after `cp $WORK/rav.pid $WORK/dsun.pid`.
import os, re, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
from dsloader import dicelog, ravlog, twoheads
low = g.read(0, 0x110000)
sig = ravlog.HDR_SIG if ravlog.HDR_SIG in low else dicelog.HDR_SIG
at = next(a for m in re.finditer(re.escape(sig), low) if (a := twoheads.place(g, m.start())))
data = g.read(at, twoheads.MOST // 4 + twoheads.MOST)
for what, off in (('too dull', twoheads.DULL), ('parries', twoheads.PARRY)):
    print(what, 'creatures', [c for c in range(twoheads.MOST) if data[off + c // 8] >> c % 8 & 1])
print('twirled at (creature, round)', [(c, r) for c, r in enumerate(data[twoheads.SEEN:]) if r])
