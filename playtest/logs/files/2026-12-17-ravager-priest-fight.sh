#!/bin/sh
# pr-run.sh TAG: street fight in the both-branches worktree; Thy'rokh (member 2) a 30th-level air cleric, 3 casts at
# priest 8-10, HP 250 all, Draxans 400 HP, run to Thy'rokh's turn. Test edits only, never saved.
PT=/tmp/wt-both/playtest; cd $PT; export DISPLAY=:55 PLAYTEST_WORK=/tmp/playtest RAV_LOADER=1
W0=/tmp/playtest; TAG=$1; F=$W0/ravPR
rm -rf $F; cp -a $W0/rav $F
RAV_STDOUT=1 timeout 300 sh ravstart.sh $F > $W0/pr-$TAG.start 2>&1 || { cat $W0/pr-$TAG.start; exit 1; }
P=$(cat $W0/rav.pid); W=$(xdotool search --pid "$P" | tail -1); echo $W > $W0/stw
: > $W0/pr-$TAG.txt
setsid nohup env RAV_NO_SAVES=1 RAV_RULES_OFF=${RAV_RULES_OFF-0x2000} timeout 3000 python3 ravdice.py --numbers 3000 $W0/pr-$TAG.txt > $W0/pr-$TAG.out 2>&1 &
echo $! > $W0/pr-$TAG.dpid
sleep 8
timeout 30 python3 ravlevel.py set 2 5438400 8 ${CLS-1},0,0 30,0,0 >> $W0/pr-$TAG.kits 2>&1
for m in 0 1 2 3; do timeout 30 python3 ravkits.py hp $m 250 >> $W0/pr-$TAG.kits 2>&1; done
for i in 1 2 3 4; do xdotool key --window "$W" 3; sleep 2; xdotool key --window "$W" Return; sleep 2; done
xdotool mousemove --window "$W" 400 200; sleep 0.3; xdotool click --window "$W" 1; sleep 2
python3 ravclick.py 160 45 >/dev/null; sleep 8
timeout 200 python3 ravfight.py until 2
timeout 30 python3 ravlevel.py foes 400 >> $W0/pr-$TAG.kits 2>&1
timeout 30 python3 ravmem.py slots=2:8:3 slots=2:9:3 slots=2:10:3 >> $W0/pr-$TAG.kits 2>&1
import -window "$W" $W0/pr-$TAG-turn.png
echo "$TAG ready"
