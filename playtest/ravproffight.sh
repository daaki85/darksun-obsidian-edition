#!/bin/sh
# ravproffight.sh NAME ROUNDS "MEMBER profset-words" ...: proffight.sh's twin in Wake of the Ravager: the save ravager-after-ambush
# loaded, its members remade, the party put among the Draxans of the soldiers' house (startat.py --rav 0x32 94 8), every foe at 400 hit points,
# fought with Tab and Return until round ROUNDS begins; the dice log in $WORK/prof/NAME.txt. HOUR and PROF_BEFORE as there.
# Give it a work folder and a display of its own beside another game (PLAYTEST_WORK, PT_DISPLAY). Memory edits: never save after.
cd "$(dirname "$0")"; . ./env.sh
name=$1; rounds=$2; shift 2
mkdir -p "$WORK/prof"
start_display
python3 session.py stop "$WORK/ravdice.pid"
old=$(cat "$WORK/rav.pid" 2>/dev/null)   # (the last run's game, this work folder's: nothing else writes that file)
[ -n "$old" ] && [ "$(cat /proc/$old/comm 2>/dev/null)" = dosbox ] && kill "$old" && sleep 2
timeout 200 sh ravload.sh ravager-after-ambush 2>&1 | tail -1
rm -f "$WORK/ravdice.txt"
RAV_NO_SAVES=1 python3 session.py start "$WORK/ravdice.pid" python3 -u ravdice.py 900 "$WORK/ravdice.txt" >"$WORK/ravdice.out" 2>&1
sleep 4
for m in "$@"; do timeout 10 python3 profset.py rav $m >"$WORK/prof/$name.set"; done
[ -n "$HOUR" ] && timeout 20 python3 ravclock.py "$HOUR"
[ -n "$PROF_BEFORE" ] && sh -c "$PROF_BEFORE"
timeout 60 python3 startat.py --rav 0x32 94 8 | tail -1
sleep 3
timeout 60 python3 ravfight.py begin
timeout 20 python3 ravlevel.py foes 400 >/dev/null
for i in $(seq 1 40); do
  grep -q "^Round $rounds:" "$WORK/ravdice.txt" && break
  timeout 40 python3 ravfight.py tabfight 15 >/dev/null 2>&1
  for m in 0 1 2 3; do timeout 9 python3 ravmem.py hp=$m:150 >/dev/null; done
done
cp "$WORK/ravdice.txt" "$WORK/prof/$name.txt"; echo "$name: $(grep -c ' attacks ' "$WORK/prof/$name.txt") attacks, $(grep -c '^Round' "$WORK/prof/$name.txt") rounds"
