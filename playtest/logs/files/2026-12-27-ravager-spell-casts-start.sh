# 2026-12-27-ravager-spell-casts-start.sh TAG: Wake through the Loader, from a fresh copy (ravST) of the test game, to Tyr's first scene; the fight script next
cd "$(dirname "$0")/../.."; export DISPLAY=:55 PLAYTEST_WORK=/tmp/playtest RAV_LOADER=1
W0=/tmp/playtest; TAG=$1; F=$W0/ravST
kill $(cat $W0/rav.pid) 2>/dev/null; rm -rf $F; cp -a $W0/rav $F; rm -f $F/SAV* $F/DARKRUN.GFF
RAV_STDOUT=1 timeout 150 sh ravstart.sh $F > /tmp/playtest/sp-$TAG.start 2>&1 || { tail -5 /tmp/playtest/sp-$TAG.start; exit 1; }
