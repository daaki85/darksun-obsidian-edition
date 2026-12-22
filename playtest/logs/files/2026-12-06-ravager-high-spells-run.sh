#!/bin/sh
# 2026-12-06-ravager-high-spells-run.sh TAG (from playtest/): the 11-26 new spells' run for the 8th- and 9th-level ones:
# ravHS (a fresh copy of rav) through the Loader's start, the dice log (ravdice.py --numbers, RAV_NO_SAVES=1), Ar'anda
# (member 0) taught all nine (sheet +47h |= F0h: Lightning Storm, Sunstrike, Tempest, Volcanic Circle; the known list's
# bits 115-119: Laeral's, Mystic Shield, Sunburst, Iron Body, Immunity to Undeath), 3 wizard casts at every level
# (ravknow.py), her preserver level 18 (ravlevel.py set: the best level too, which the USE screen's LEVEL reads), HP 250 for all four (test edits, never saved), the talk, the party up the
# street to the Draxans' fight (class restrictions off), the others' turns ended until hers, her USE screen up.
PT=$(cd "$(dirname "$0")/../.." && pwd); cd $PT; export DISPLAY=:55 PLAYTEST_WORK=/tmp/playtest RAV_LOADER=1
W0=/tmp/playtest; TAG=$1; F=$W0/ravHS
rm -rf $F; cp -a $W0/rav $F
RAV_STDOUT=1 timeout 300 sh ravstart.sh $F > $W0/hs-$TAG.start 2>&1 || { cat $W0/hs-$TAG.start; exit 1; }
P=$(cat $W0/rav.pid); W=$(xdotool search --pid "$P" | tail -1); echo $W > $W0/hsw
: > $W0/hs-$TAG.txt
setsid nohup env RAV_NO_SAVES=1 RAV_RULES_OFF=${RAV_RULES_OFF-0x2000} timeout 3000 python3 ravdice.py --numbers 3000 $W0/hs-$TAG.txt > $W0/hs-$TAG.out 2>&1 &
echo $! > $W0/hs-$TAG.dpid
sleep 8
python3 - "$P" <<'PY' || exit 1
import sys, os, argparse, struct
sys.path.insert(0, os.path.join(os.getcwd(), '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(sys.argv[1]), host_base=None))
ds = game.find_data_segment(g); off, seg = struct.unpack('<HH', g.read(ds*16 + 0x19C5, 4))
s = seg*16 + off
b = bytearray(g.read(s, 0x48)); b[0x47] |= 0xF0; b[0x21] = 0xF6; g.write(s, bytes(b))   # (and base AC -10: a caster hit before her turn can't cast)
print('Ar\'anda +47h %02X' % g.read(s + 0x47, 1)[0])
PY
for sp in 115 116 117 118; do timeout 30 python3 ravknow.py $sp >> $W0/hs-$TAG.kits 2>&1; done
timeout 30 python3 ravknow.py 119 >> $W0/hs-$TAG.kits 2>&1
timeout 30 python3 ravlevel.py set 0 40000 3 11,12,17 18,6,7 >> $W0/hs-$TAG.kits 2>&1   # (her preserver level 18, its best level too: the USE screen's levels)
for m in 0 1 2 3; do timeout 30 python3 ravkits.py hp $m 250 >> $W0/hs-$TAG.kits 2>&1; done
for i in 1 2 3 4; do xdotool key --window "$W" 3; sleep 2; xdotool key --window "$W" Return; sleep 2; done
xdotool mousemove --window "$W" 400 200; sleep 0.3; xdotool click --window "$W" 1; sleep 2
python3 ravclick.py 160 45 >/dev/null; sleep 8
timeout 200 python3 ravfight.py until 0
timeout 30 python3 ravlevel.py foes 400 >> $W0/hs-$TAG.kits 2>&1   # (the Draxans 400 HP: a fight that lasts for every spell)
xdotool key --window "$W" Escape; sleep 1.5
for t in 1 2 3; do
  xdotool key --window "$W" c; sleep 2.5
  R=$(import -window "$W" -crop 1x1+314+48 -depth 8 txt:- 2>/dev/null | tail -1 | grep -o '([0-9]*' | head -1 | tr -d '(')
  [ "${R:-0}" -gt 200 ] && break
done
import -window "$W" $W0/hs-$TAG-use.png
echo "$TAG ready"
