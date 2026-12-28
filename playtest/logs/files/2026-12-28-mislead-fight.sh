# 2026-12-28-mislead-fight.sh TAG: after 2026-12-27-ravager-spell-casts-start.sh: Gerakis (member 3) a 28th-level Shinobi knowing Mislead and
# Improved Haste, everyone 250 HP, to his turn in the Draxans' fight (400 HP each). Test edits, never saved
cd "$(dirname "$0")/../.."; export DISPLAY=${DISPLAY:-:55} PLAYTEST_WORK=/tmp/playtest RAV_LOADER=1
W0=/tmp/playtest; TAG=$1
P=$(cat $W0/rav.pid); W=$(xdotool search --pid "$P" | tail -1)
: > $W0/sp-$TAG.txt
setsid nohup env RAV_NO_SAVES=1 timeout 3000 python3 ravdice.py --numbers 3000 $W0/sp-$TAG.txt > $W0/sp-$TAG.out 2>&1 &
sleep 7
python3 ravlevel.py set 3 5625000 5 17,0,0 28,0,0; python3 ravkits.py set 3 3
python3 logs/files/2026-12-17-ravager-know.py 3 clear 29 74 86; python3 logs/files/2026-12-28-mislead-teach.py 3
for m in 0 1 2 3; do python3 ravkits.py hp $m 250 >/dev/null 2>&1; done
python3 ravmem.py wslots=3:3:7 wslots=3:6:5 wslots=3:7:3 | tail -1
for i in 1 2 3 4; do xdotool key --window "$W" 3; sleep 1.5; xdotool key --window "$W" Return; sleep 1.5; done
xdotool mousemove --window "$W" 400 200; sleep 0.3; xdotool click --window "$W" 1; sleep 1.5
python3 ravclick.py 160 45 >/dev/null; sleep 7
timeout 100 python3 ravfight.py until 3; timeout 30 python3 ravlevel.py foes 400 | tail -1
import -window "$W" -resize 640x $W0/sp-$TAG.png; tail -4 $W0/sp-$TAG.txt
