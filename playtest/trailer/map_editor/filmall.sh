#!/bin/bash
# filmall.sh CLIP...: each clip for the film, one after the other
for c in "$@"; do echo "start $c $(date +%T)"; FILM=1 T=420 sh /tmp/film/go.sh $c > /tmp/film/flog-$c.txt 2>&1; grep -q ^DONE /tmp/film/flog-$c.txt || { echo FAIL $c; tail -4 /tmp/film/flog-$c.txt | cut -c1-300; exit 1; }; grep "BOX\|COVERED\|CALLBACK\|MENU\|COMBO" /tmp/film/flog-$c.txt; echo "ok $c $(date +%T)"; done; echo ALL
