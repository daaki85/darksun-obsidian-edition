# 2026-12-28-dead-in-save.py IN OUT MEMBER...: a copy of a Shattered Lands save with those members dead (no hit points, status 5),
# to try Raise Dead with saving on.
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader import game, gff, icons
data = open(sys.argv[1], 'rb').read()
creatures = bytearray(gff.read_gff(data)[('SAVE', 5)])
for m in map(int, sys.argv[3:]):
    struct.pack_into('<h', creatures, m * game.CREATURE_SIZE, 0)
    creatures[m * game.CREATURE_SIZE + game.CREATURE_STATUS] = 5
open(sys.argv[2], 'wb').write(icons.with_chunks(data, {('SAVE', 5): bytes(creatures)}))
