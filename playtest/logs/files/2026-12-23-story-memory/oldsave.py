# oldsave.py SAVE [--rav]: the story memory of the running game (flags, words, long numbers) beside that of the save in
# saves/SAVE it was loaded from, read only. Shattered Lands' Loader sets words 138 and 190 to 193 and its own flags
# (752 up) on every load, so those differ.
import os, struct, sys
from types import SimpleNamespace
PT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(PT); sys.path.insert(0, PT)
args = sys.argv[1:]; rav = "--rav" in args; sys.argv = ["live.py"]
if rav:
    from startat import RAV, attach
    g, pid, ds, load = attach(RAV)
    from dsloader import ravlog
    ravlog.apply_layout(); gd = SimpleNamespace(guest=g, ds=ds, load_seg=load)
else:
    __file__ = os.path.join(PT, "live.py"); exec(open(__file__).read())
from dsloader import game, gff
saved = gff.read_gff(open(f"saves/{args[0]}/SAVE01.SAV", "rb").read()); first = 30 if rav else 29
for i, (name, at, size) in enumerate((("flags", game.flags_pointer(gd), 101), ("words", game.numbers_pointer(gd), 400),
                                      ("long numbers", game.longs_pointer(gd), 80))):
    was, now = bytes(saved["SAVE", first + i][:size]), g.read(at, size); step = (1, 2, 4)[i]
    differ = [n for n in range(size // step) if was[n*step:(n+1)*step] != now[n*step:(n+1)*step]]
    print(f"{name}: {sum(map(bool, was))} bytes set in the save; {'bytes' if step == 1 else 'numbers'} that differ now: {differ}")
