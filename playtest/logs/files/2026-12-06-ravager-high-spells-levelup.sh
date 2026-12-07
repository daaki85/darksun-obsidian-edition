#!/bin/sh
# 2026-12-06-ravager-high-spells-levelup.sh TAG (from playtest/): does a level up offer the nine at CHOOSE A SPELL?
# As -run.sh (fresh copy, the Loader's start, the dice log), but nothing taught: Ar'anda (member 0) a single-class
# preserver of 15th level with XP 2,249,000 (16th at 2,250,000, the mod's table), HP 250 for all, the street fight,
# the Draxans at 1 HP, Computer Control for all four, the fight's boxes clicked until CHOOSE A SPELL is up
# ($WORK/hs-TAG-pick.png). HS_XP=2999000 HS_LEVEL=17: the level up to 18th (9th-level spells). Test edits only, never saved.
PT=$(cd "$(dirname "$0")/../.." && pwd); cd $PT; export DISPLAY=:55 PLAYTEST_WORK=/tmp/playtest RAV_LOADER=1
W0=/tmp/playtest; TAG=$1; F=$W0/ravHS
rm -rf $F; cp -a $W0/rav $F
RAV_STDOUT=1 timeout 300 sh ravstart.sh $F > $W0/hs-$TAG.start 2>&1 || { cat $W0/hs-$TAG.start; exit 1; }
P=$(cat $W0/rav.pid); W=$(xdotool search --pid "$P" | tail -1); echo $W > $W0/hsw
: > $W0/hs-$TAG.txt
setsid nohup env RAV_NO_SAVES=1 RAV_RULES_OFF=${RAV_RULES_OFF-0x2000} timeout 3000 python3 ravdice.py --numbers 3000 $W0/hs-$TAG.txt > $W0/hs-$TAG.out 2>&1 &
echo $! > $W0/hs-$TAG.dpid
sleep 8
timeout 30 python3 ravlevel.py set 0 ${HS_XP-2249000} 3 11 ${HS_LEVEL-15} >> $W0/hs-$TAG.kits 2>&1
for m in 0 1 2 3; do timeout 30 python3 ravkits.py hp $m 250 >> $W0/hs-$TAG.kits 2>&1; done
for i in 1 2 3 4; do xdotool key --window "$W" 3; sleep 2; xdotool key --window "$W" Return; sleep 2; done
xdotool mousemove --window "$W" 400 200; sleep 0.3; xdotool click --window "$W" 1; sleep 2
python3 ravclick.py 160 45 >/dev/null; sleep 8
timeout 200 python3 ravfight.py until 0
timeout 30 python3 ravlevel.py foes 1 >> $W0/hs-$TAG.kits 2>&1   # (one blow kills: the XP that makes her 16th)
xdotool key --window "$W" c; sleep 2   # (no Escape first: with no screen up it brings EXIT GAME)
for xy in "47 53" "98 53" "47 112" "98 112"; do xdotool windowfocus "$W"; timeout 20 python3 ravclick.py $xy >/dev/null; sleep 1; done; xdotool key --window "$W" Escape
for i in $(seq 1 30); do sleep 8; grep -q "receives" $W0/hs-$TAG.txt 2>/dev/null && break; done; sleep 3
for i in 1 2 3 4 5 6 7 8; do
  import -window "$W" $W0/hs-$TAG-pk.png; cp $W0/hs-$TAG-pk.png $W0/hs-$TAG-pk$i.png
  case "$(convert $W0/hs-$TAG-pk.png -format '%[pixel:p{220,200}]' info:)" in srgb\(25[0-5],2[01][0-9],1[0-9][0-9]\)) echo "pick up"; break;; esac
  xdotool windowfocus "$W"; timeout 20 python3 ravclick.py 300 185 >/dev/null; sleep 3
done
cp $W0/hs-$TAG-pk.png $W0/hs-$TAG-pick.png
echo "$TAG done"
