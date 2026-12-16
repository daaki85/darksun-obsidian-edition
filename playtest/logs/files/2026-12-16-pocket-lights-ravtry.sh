# /tmp/ravtry.sh TAG X Y: U, Ar'Anda, the purse, a click on game X,Y, a grab, the dice log's new lines, Continue
cd /home/user/darksun-obsidian-edition/playtest; export PLAYTEST_WORK=/tmp/playtest DISPLAY=:55
c(){ timeout 30 python3 ravclick.py "$@" >/dev/null; }
W=$(xdotool search --pid $(cat /tmp/playtest/rav.pid) | tail -1)
before=$(wc -l < /tmp/playtest/pp-dice.out)
xdotool key --window $W u; sleep 2; c 67 56; sleep 1.5; c 156 145; sleep 2; c $2 $3; sleep 3
import -window $W /tmp/rav-$1.png
tail -n +$((before + 1)) /tmp/playtest/pp-dice.out
c 22 157; sleep 2
