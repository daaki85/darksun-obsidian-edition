#!/bin/sh
# 2026-12-17-ravager-thief-rest.sh (from playtest/): thieves' illusion slots past 20th refilled by a rest: Ar'anda made a 25th-level Shinobi, Thy'rokh a 28th-level thief of no kit, slots zeroed; otherwise as 2026-12-17-ravager-dk-slots-rest.sh.
# It stops the DOSBox in $WORK/rav.pid (this run's own), loads ravager-roost, makes the two, zeroes some slots,
# rents a night from Reyhan (1 3 4), walks to the ring, and only then starts the dice log (attached before the walk,
# the talk click missed and the route stuck); a look at the ring rests the party. Without the dice log the rules
# are off (rules 0) and the slots are the game's own. Test edits only, never saved.
export PLAYTEST_WORK=/tmp/playtest DISPLAY=:55
cd "$(dirname "$0")/../.."
kill $(cat /tmp/playtest/rav.pid) 2>/dev/null; sleep 2
timeout 200 sh ravload.sh ravager-roost /tmp/playtest/ravSL | tail -1
python3 ravlevel.py set 0 5625000 3 17,0,0 25,0,0 | tail -1; python3 ravkits.py set 0 3 | tail -1
python3 ravlevel.py set 2 5625000 8 17,0,0 28,0,0 | tail -1; python3 ravkits.py set 2 0 | tail -1
python3 ravmem.py wslots=0:1:0 wslots=0:4:0 wslots=0:7:0 wslots=2:1:0 wslots=2:5:0 wslots=2:6:0 | tail -2
python3 ravlevel.py show 2>/dev/null | sed -n "1p;3p;5p"
W=$(xdotool search --pid $(cat /tmp/playtest/rav.pid) | tail -1)
python3 ravclick.py 160 100 right >/dev/null; sleep 1; python3 ravclick.py 160 100 right >/dev/null; sleep 1
python3 ravclick.py 150 128 >/dev/null; sleep 3
xdotool key --window $W 1; sleep 2; xdotool key --window $W 3; sleep 2; xdotool key --window $W 4; sleep 2; xdotool key --window $W space; sleep 2
python3 ravclick.py 160 100 right >/dev/null; sleep 1
xdotool key --window $W 6; sleep 1; timeout 200 python3 ravroute.py 1976 1420 | tail -1; xdotool key --window $W Up Up Up Up; sleep 3
RAV=/tmp/playtest/ravSL RAV_NO_SAVES=1 setsid nohup timeout 3000 python3 ravdice.py 2900 /tmp/playtest/sl-dice.txt > /tmp/playtest/sl-dice.out 2>&1 &
echo $! > /tmp/playtest/sl-dice.pid; sleep 10
python3 ravlevel.py show 2>/dev/null | sed -n '5p'
import -window $W /tmp/playtest/s7a.png
python3 ravclick.py 160 100 right >/dev/null; sleep 1; python3 ravclick.py 160 100 right >/dev/null; sleep 1
python3 ravclick.py 276 112 >/dev/null; sleep 15; import -window $W /tmp/playtest/s7.png
python3 ravlevel.py show 2>/dev/null | sed -n "1p;3p;5p"
