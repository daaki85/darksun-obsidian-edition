. /tmp/film/game.sh; P="python3 /tmp/film/tools/play.py"
source <(sed -n '/^film()/p;/^stop()/p;/^eye()/p' /tmp/film/tools/scene.sh)
case $1 in
go) $P walk 23 91; xdotool key h; sleep 1.5; eye 27 93; shot /tmp/film/out/t1.png;;
chest) film chest; sleep .6; $P click 20 90; sleep 1.5; T=1; shot /tmp/film/out/t1.png; stop 0;;
esac
if [ $1 = open ]; then film chest2; sleep 1; $P pick 988 582; sleep 3; shot /tmp/film/out/t1.png; stop 0; fi
if [ $1 = sword ]; then film sword; sleep .6; $P pick 390 385 3; sleep 3; shot /tmp/film/out/t1.png; stop 0; fi
if [ $1 = bodies ]; then xdotool key Escape; sleep 1;  shot /tmp/film/out/t1.png; xdotool key t; sleep 1.5; shot /tmp/film/out/t2.png; fi
if [ $1 = body ]; then film body; sleep .6; $P pick 850 572; sleep 1.6; shot /tmp/film/out/t1.png; set -- $(python3 /tmp/film/tools/lips.py); stop 0; fi
if [ $1 = loot1 ]; then film body; sleep .8; $P pick 855 528; sleep 3.5; shot /tmp/film/out/t1.png; $P pick 610 385 3; sleep 3.5; shot /tmp/film/out/t2.png; stop 0; xdotool key Escape; sleep .8; xdotool key t; sleep 1; shot /tmp/film/out/t3.png; fi
if [ $1 = loot2 ]; then $P pick 817 760; sleep 1.5; shot /tmp/film/out/t1.png; fi
if [ $1 = loot3 ]; then film chest; sleep .6; $P pick 823 698; sleep 1.5; shot /tmp/film/out/t1.png; X=$(python3 - <<'P'
from PIL import Image; import numpy as np
m=np.asarray(Image.open('/tmp/film/out/t1.png').convert('RGB')).astype(int); g=(m[...,1]>110)&(m[...,0]<60)&(m[...,2]<80)
ys,xs=np.nonzero(g[:,:]); k=(ys>500)&(ys<650)&(xs>600)&(xs<1400); xs=xs[k]; ys=ys[k]; print(int(xs.max()-35), int(np.median(ys)))
P
); echo $X; $P pick $X; sleep 2.5; $P pick 390 385 3; sleep 3.5; shot /tmp/film/out/t2.png; stop 0; xdotool key Escape; sleep .8; xdotool key t; sleep 1; shot /tmp/film/out/t3.png; fi
if [ $1 = back ]; then python3 pointer.py walk 60 150 | tail -1; for c in "35 88" "46 88" "54 88"; do $P walk $c; xdotool key h; sleep 1.2; done; eye 54 91; mv 960 800; film reward; sleep .6; $P click 51 85.2; sleep 1.8; set -- $(python3 /tmp/film/tools/lips.py); $P pick $1 $2; sleep 4; shot /tmp/film/out/t1.png; $P pick 300 848; sleep 4.5; shot /tmp/film/out/t2.png; $P pick 900 560; sleep 3; shot /tmp/film/out/t3.png; stop 0;  fi
if [ $1 = take ]; then $P pick 300 886; sleep 1.5; python3 pointer.py walk 60 150 | tail -1; for c in "44 88" "34 88" "23 91"; do $P walk $c; xdotool key h; sleep 1.2; done; eye 27 93; $P pick 855 528; sleep 1.5; xdotool key t; sleep 1; shot /tmp/film/out/t1.png;  fi
