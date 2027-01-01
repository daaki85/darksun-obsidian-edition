# blank.sh x|load|start|walk: the map begun with Start blank (/tmp/film/stage/blank-game.json), walked on Recompiled and filmed
. /tmp/film/game.sh; P="python3 /tmp/film/tools/play.py"
source <(sed -n '/^film()/p;/^stop()/p;/^eye()/p' /tmp/film/tools/scene.sh)
case $1 in
x) pgrep -x Xvfb -a; (setsid nohup Xvfb :55 -screen 0 1960x1200x24 >/dev/null 2>&1 &); sleep 1;;
load) cp /tmp/film/stage/blank-game.json ../obsidian-edition/areas/sl/zz-film-blank.json; loadsl selling-junk-celgor; rm ../obsidian-edition/areas/sl/zz-film-blank.json; python3 healparty.py;;
start) timeout 60 python3 startat.py 0x62 ${2:-35} ${3:-46} | tail -1; timeout 20 python3 gameclock.py 12 | tail -1; xdotool key l; sleep .5; xdotool key h; sleep 1; shot /tmp/film/out/t1.png;;
walk) xdotool key l; sleep .6; $P walk 31 45 | tail -1; sleep 1; film blankwalk; sleep .5; $P walk 41 46; $P walk 53 46; stop 1.2; shot /tmp/film/out/t2.png;;
esac
