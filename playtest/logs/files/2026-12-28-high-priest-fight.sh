# 2026-12-28-high-priest-fight.sh TAG CLASS: after 2026-12-27-ravager-spell-casts-start.sh: Thy'rokh (member 2) a 30th-level cleric of CLASS (1 air,
# 2 earth, 3 fire, 4 water), 3 casts at levels 9 and 10, everyone 250 HP, to the first turn in the Draxans' fight (400 HP each). Test edits, never saved
cd "$(dirname "$0")/../.."; export DISPLAY=${DISPLAY:-:55} PLAYTEST_WORK=${PLAYTEST_WORK:-/tmp/playtest} RAV_LOADER=1
W0=$PLAYTEST_WORK; TAG=$1
P=$(cat $W0/rav.pid); W=$(xdotool search --pid "$P" | tail -1)
: > $W0/sp-$TAG.txt
setsid nohup env RAV_NO_SAVES=1 timeout 3000 python3 ravdice.py --numbers 3000 $W0/sp-$TAG.txt > $W0/sp-$TAG.out 2>&1 &
echo $! > $W0/sp.dpid; sleep 7
python3 ravlevel.py set 2 5438400 8 $2,0,0 30,0,0
for m in 0 1 2 3; do python3 ravkits.py hp $m 250 >/dev/null 2>&1; python3 ravkits.py ac $m -10 >/dev/null; done
for i in 1 2 3 4; do xdotool key --window "$W" 3; sleep 1.5; xdotool key --window "$W" Return; sleep 1.5; done
xdotool mousemove --window "$W" 400 200; sleep 0.3; xdotool click --window "$W" 1; sleep 1.5
python3 ravclick.py 160 45 >/dev/null; sleep 7
timeout 100 python3 ravfight.py until 2; timeout 30 python3 ravlevel.py foes 400 | tail -1
python3 ravmem.py slots=2:9:3 slots=2:10:3 | tail -1
import -window "$W" -resize 640x $W0/sp-$TAG.png; tail -4 $W0/sp-$TAG.txt
