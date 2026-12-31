#!/bin/sh
# proffight.sh NAME ROUNDS "MEMBER profset-words" ...: a fight for what the classes learn by level (dsloader/proficiencies.py): the
# save fountain-user loaded, its members remade (profset.py), the ambush begun, every foe at 400 hit points and the party healed,
# fought until round ROUNDS begins; the dice log is left in $WORK/prof/NAME.txt. HOUR=N sets the clock first, PROF_BEFORE a
# command run before the fight (a weapon spec: specset.py). Memory edits: never save after.
cd "$(dirname "$0")"; . ./env.sh
name=$1; rounds=$2; shift 2
mkdir -p "$WORK/prof"
timeout 110 sh loadsave.sh fountain-user >/dev/null 2>&1
timeout 9 python3 click.py 137 48 >/dev/null; sleep 1.5   # (the species enemy window, up for a ranger with none)
for m in "$@"; do timeout 10 python3 profset.py $m >"$WORK/prof/$name.set"; done
[ -n "$HOUR" ] && timeout 20 python3 gameclock.py "$HOUR"
[ -n "$PROF_BEFORE" ] && sh -c "$PROF_BEFORE"
sleep 1
for i in 1 2 3 4 5 6 7 8; do
  timeout 9 python3 state.py | grep -q "^fight_on 1" && break
  timeout 9 python3 click.py 160 30 >/dev/null; sleep 1
done
timeout 20 python3 hp.py 400 >/dev/null
for i in $(seq 1 40); do
  grep -q "^Round $rounds:" "$WORK/dice.txt" && break
  KEEP_HP=1 HEAL=1 timeout 60 sh fightout.sh 3 >/dev/null 2>&1
done
cp "$WORK/dice.txt" "$WORK/prof/$name.txt"; echo "$name: $(grep -c ' attacks ' "$WORK/prof/$name.txt") attacks, $(grep -c '^Round' "$WORK/prof/$name.txt") rounds"
