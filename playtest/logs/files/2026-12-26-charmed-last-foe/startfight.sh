# startfight.sh NAME POWER [loadslot]: load SAVQ0n, wake the judge, force his power, start the fight, party raised to 400 HP
cd "$(dirname "$0")"   # (from playtest/, these scripts copied there)
timeout 100 sh loadquick.sh ${3:-1} | tail -1
timeout 100 python3 judge.py "The staff is ours now!" | tail -2
sleep 1; python3 click.py 160 30 >/dev/null; sleep 1.5
timeout 30 python3 forcedom.py $2
python3 - <<'P'
import sys,os,struct
exec(open('live.py').read())
cr=game.far_pointer(g,ds,game.CREATURES_PTR)
for c in range(4): g.write(cr+c*58,struct.pack('<h',400))
for c in range(4,40):
    if gd.creature_name(c)=='Meorty':
        g.write(cr+c*58,struct.pack('<h',900)); print('PSP',struct.unpack('<h',g.read(cr+c*58+2,2)),c)
P
python3 click.py 160 30 >/dev/null
