# trial_layout.py REPOSITORY: writes areas/sl/trial.json (area 17) and areas/wotr/trial.json (area 64) for a test; take them out after
import json,sys
R=sys.argv[1]
for g,src,area,(x,y),foes,word in (('sl',2,17,(36,66),(151,152),168),('wotr',50,64,(23,44),(124,125),151)):
    d={"version":1,"game":g,"source":src,"area":area,"name":"Trial","objects":[],"arrivals":[[x,y]],
     "flags":{n:{"number":word,"bit":i} for i,n in enumerate(("Begun","Passed","Lit","More came"))},
     "actors":[{"at":[(x+9)*16+8,(y+1)*16+8,foes[0]],"mood":"peaceful","group":"Raiders"},
               {"at":[(x+9)*16+8,(y-2)*16+8,foes[1]],"mood":"peaceful","group":"More"}],
     "triggers":[
      {"rect":[x-3,y-2,7,1],"unless":"Begun","actions":[{"set":"Begun"},{"fight":"Raiders"}]},
      {"rect":[x+2,y-1,1,4],"unless":"Lit","actions":[{"set":"Passed"},{"when":{"ask":"An old lamp stands here. Do you light it?","actions":[{"set":"Lit"},{"message":"The lamp burns."}],"else":[{"message":"You leave the lamp dark."}]}}]},
      {"rect":[x-3,y-1,1,4],"if":"Begun","unless":"More came","actions":[{"set":"More came"},{"message":"A second raider shouts."},{"fight":"More"}]}]}
    p=f"{R}/obsidian-edition/areas/{g}"
    import os; os.makedirs(p,exist_ok=True); json.dump(d,open(p+"/trial.json","w"))
    d["objects"]=[[None,[a["at"][0],a["at"][1],0,13 if g=="sl" else 6,(-1 if g=="sl" else 1)*a["at"][2]]] for a in d["actors"]]
    json.dump(d,open(p+"/trial.json","w"))
