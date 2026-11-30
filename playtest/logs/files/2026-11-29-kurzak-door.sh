# walk into the pens, set flag 512 (and FLAGS, e.g. FLAGS=498=1 for Mirlon along), optional number 137 ($2), use the main door, pick reply $1
export PLAYTEST_WORK=/tmp/playtest DISPLAY=:55
cd "$(dirname "$0")/../.." && cd playtest
timeout 400 sh loadsave.sh pens-kurzak-door | tail -1
timeout 200 python3 route.py 1592 600 | tail -1
timeout 200 python3 route.py 1816 720 | tail -1
sleep 8
timeout 200 python3 route.py 1592 584 | tail -1
timeout 30 python3 gameflags.py 512=1 $FLAGS
[ -n "$2" ] && timeout 30 python3 gameflags.py n137=$2
timeout 30 python3 gameflags.py 512 498 n91 n13 n137
W=$(xdotool search --class dosbox | head -1)
timeout 30 python3 pointer.py look | tail -1
timeout 30 python3 click.py 95 42 >/dev/null; sleep 2
timeout 30 python3 click.py 163 80 >/dev/null; sleep 2
sleep 1; timeout 30 sh shot.sh /tmp/playtest/menu.png >/dev/null; xdotool key --window $W $1; sleep 3
timeout 30 python3 gameflags.py 512 498 n91 n13 n137
timeout 30 sh boxclick.sh >/dev/null 2>&1
timeout 30 python3 pointer.py walk | tail -1
for i in 1 2 3 4 5 6; do sleep 10; done
tail -4 /tmp/playtest/dice.txt | cut -c1-160
timeout 30 python3 gameflags.py 512 498 n91 n13 n137
