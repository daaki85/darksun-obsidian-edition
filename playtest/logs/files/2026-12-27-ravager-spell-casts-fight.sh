# 2026-12-27-ravager-spell-casts-fight.sh TAG: after the start script: Ar'anda an 18th-level preserver knowing LIST, member 1 a 20th-level priest (P1 its class: 5 air, 6 earth, 7 fire, 8 water), 9 casts a level, 250 HP each, to the Draxans' fight (400 HP each). Test edits, never saved
cd "$(dirname "$0")/../.."; export DISPLAY=:55 PLAYTEST_WORK=/tmp/playtest RAV_LOADER=1
W0=/tmp/playtest; TAG=$1; F=$W0/ravST
P=$(cat $W0/rav.pid); W=$(xdotool search --pid "$P" | tail -1)
: > /tmp/playtest/sp-$TAG.txt; : > /tmp/playtest/sp-$TAG.kits
setsid nohup env RAV_NO_SAVES=1 RAV_RULES_OFF=0x2000 timeout 3000 python3 ravdice.py --numbers 3000 /tmp/playtest/sp-$TAG.txt > /tmp/playtest/sp-$TAG.out 2>&1 &
sleep 7
python3 logs/files/2026-12-17-ravager-know.py 0 clear ${LIST:-6 31 65 70 82 83}
timeout 30 python3 ravlevel.py set 0 40000 3 11,12,17 18,6,7 >> /tmp/playtest/sp-$TAG.kits 2>&1
timeout 30 python3 ravlevel.py set 1 5500000 1 ${P1:-7},0,0 20,0,0 >> /tmp/playtest/sp-$TAG.kits 2>&1
for m in 0 1 2 3; do timeout 30 python3 ravkits.py hp $m 250 >> /tmp/playtest/sp-$TAG.kits 2>&1; done
timeout 30 python3 ravmem.py $(for l in 1 2 3 4 5 6 7; do echo slots=1:$l:9 wslots=0:$l:9; done) >> /tmp/playtest/sp-$TAG.kits 2>&1
for i in 1 2 3 4; do xdotool key --window "$W" 3; sleep 1.5; xdotool key --window "$W" Return; sleep 1.5; done
xdotool mousemove --window "$W" 400 200; sleep 0.3; xdotool click --window "$W" 1; sleep 1.5
python3 ravclick.py 160 45 >/dev/null; sleep 7
timeout 100 python3 ravfight.py until ${WHO:-0}; timeout 30 python3 ravlevel.py foes 400 >> /tmp/playtest/sp-$TAG.kits 2>&1
import -window "$W" /tmp/playtest/sp-$TAG.png; tail -4 /tmp/playtest/sp-$TAG.kits | cut -c1-200; echo ready
