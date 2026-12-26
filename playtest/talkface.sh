#!/bin/sh
# talkface.sh NAME AREA X Y: someone's talk window as a picture, and what the talk log made of it: the party put two
# squares from the person at map X, Y (the layout's "at"), the look pointer on them, the lips clicked, $WORK/talk-NAME.png,
# and the talk left by its last answer. MISS: nobody there (a person of a group that isn't on the map), or no talk came.
# Give one person a call; startat.py jumps each time, since after teleport.py alone the eye is crossed out on everything.
#   sh loadsave.sh pens-after-arena; python3 gameflags.py 138=1 264=0; sh talkface.sh weaver 46 784 416
. "$(dirname "$0")/env.sh"
cd "$PT" || exit 1
NAME=$1; AREA=$2; X=$3; Y=$4; LOG="$WORK/dice.txt"; PIC="$WORK/talk-$NAME.png"; LOOK="$WORK/talk-$NAME-look.png"
start=$(($(wc -l < "$LOG") + 1))
new() { tail -n +$start "$LOG"; }
talking() { new | grep -q '^\['; }
click() { timeout 8 python3 click.py "$1" "$2" >/dev/null; sleep "${3:-1}"; }
lips() { click $(python3 - "$LOOK" <<'P'
import sys
from PIL import Image
picture = Image.open(sys.argv[1]).convert('RGB').resize((320, 200), 0)
for y in range(5, 150):  # the Look box's health bar: the lips are 56 below its left end
    run = 0
    for x in range(320):
        r, g, b = picture.getpixel((x, y))
        run = run + 1 if r > 190 and g > 90 and b < 110 else 0
        if run == 60:
            sys.exit(print(x - 55, y + 56))
print(133, 83)
P
) 1.5; }
for _ in 1 2 3; do
    timeout 45 python3 startat.py "$AREA" $(((X + 32) / 16)) $(((Y + 32) / 16)) >/dev/null 2>&1; sleep 3
    timeout 9 python3 state.py | grep -q "$(printf 'region 0x%x ' "$AREA")" && break
done
timeout 8 python3 teleport.py $((X + 32)) $((Y + 32)) $((X - 100)) $((Y - 64)) >/dev/null; sleep 1
timeout 8 python3 pointer.py walk 60 150 >/dev/null; timeout 8 python3 pointer.py look 60 150 >/dev/null
# (the camera stops at the map's edge: where it really is says where the person stands on the screen)
set -- $(timeout 9 python3 state.py | sed -n 's/.*camera (\(-*[0-9]*\), \(-*[0-9]*\)).*/\1 \2/p')
click $((X + 8 - $1)) $((Y - 10 - $2)); sh shot.sh "$LOOK" >/dev/null
talking || lips
talking || { click 20 157; lips; }  # (the whole stats line came first: Continue, and the lips again)
sh shot.sh "$PIC" >/dev/null
echo "== $NAME"; new | cut -c1-200
talking || echo MISS
for _ in 1 2 3 4; do
    rows=$(new | tac | awk '/What do you say/{exit} /^ +[0-9]\./{c++; next} {exit} END{print c+0}')
    if [ "$rows" -gt 0 ]; then click 20 $((149 + 8 * rows)); else click 20 157; fi
done
timeout 8 python3 pointer.py walk 60 150 >/dev/null
