# foehp.py HP: every foe's hit points made HP, in memory
import os,sys,struct
hp=int(sys.argv[1]); sys.argv=['x']
exec(open(os.path.join(os.getcwd(),'live.py')).read())
C=game.far_pointer(g,ds,game.CREATURES_PTR); n=0
for c,i in gd.combatants().items():
    if c>=5 and i>=5 and gd.creature_name(i) and struct.unpack_from('<h',gd.creature(i),0)[0]>0: g.write(C+i*game.CREATURE_SIZE,struct.pack('<h',hp)); n+=1
print(n,'foes at',hp)
