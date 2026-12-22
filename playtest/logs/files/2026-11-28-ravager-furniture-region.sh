# 2026-11-28-ravager-furniture-region.sh TAG REGION COL ROW "x,y ..." (from anywhere): reload the Roost, jump, look on Reyhan, then for each spot write the camera and grab /tmp/playtest/furn/TAG-N.png; RAV_SKIP=figures for the stock control
# region.sh TAG REGION COL ROW "x,y x,y ..."  (RAV_SKIP passes through)
cd /home/claude/darksun-obsidian-edition/playtest
export PLAYTEST_WORK=/tmp/playtest DISPLAY=:55
[ -f /tmp/playtest/rav.pid ] && kill $(cat /tmp/playtest/rav.pid) 2>/dev/null; sleep 2
timeout 200 sh ravload.sh ravager-roost | tail -1
python3 ravjump.py $2 $3 $4
python3 ravclick.py 150 128 right; sleep .5; python3 ravclick.py 150 128 right; sleep .5; python3 ravclick.py 150 128 left; sleep 6
W=$(xdotool search --pid $(cat /tmp/playtest/rav.pid) | tail -1); xdotool key --window $W space; sleep 6
import -window $W /tmp/playtest/furn/$1-arrive.png
i=0; for s in $5; do i=$((i+1)); x=${s%,*}; y=${s#*,}
  python3 logs/files/2026-11-28-ravager-furniture-cam.py $x $y; python3 ravclick.py 24 20 left; sleep 2; xdotool key --window $W Escape; sleep 2
  python3 logs/files/2026-11-28-ravager-furniture-cam.py
  import -window $W /tmp/playtest/furn/$1-$i.png; done
echo done $1
