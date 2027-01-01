# npcnow.py [--stock]: memory only, never save after. The people now on Shattered Lands' map get the sheets, scores and
# hit points that npckits.py gives their objects, or with --stock the ones they had before it: a save made in a region
# keeps its people as they were, so an old save shows the new ones only this way (2026-12-31). Lists what it wrote.
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'live.py')).read())
from dsloader import dataitems, gff, npckits, worldgear
stock = gff.read_gff(open(os.path.join(GAME, 'SEGOBJEX.GFF'), 'rb').read())
before = {**stock, **worldgear.data_chunks(stock, {})}
made = npckits.object_chunks(before)
source = before if '--stock' in sys.argv else {**before, **made}
sheets, creatures = game.far_pointer(g, ds, game.SHEETS_PTR), game.far_pointer(g, ds, game.CREATURES_PTR)
SCORES = slice(game.CREATURE_ABILITIES, game.CREATURE_ABILITIES + 6)
for c, creature in sorted(gd.combatants().items()):
    rec = gd.creature(creature)
    obj = -struct.unpack_from('<h', rec, game.CREATURE_OBJECT)[0]
    if ('RDFF', obj) not in made:
        continue
    new = dataitems.records(source['RDFF', obj])[0]
    at, index = creatures + creature * game.CREATURE_SIZE, struct.unpack_from('<H', rec, game.CREATURE_SHEET_INDEX)[0]
    g.write(sheets + index * game.SHEET_SIZE, new[1].data[:game.SHEET_SIZE])
    g.write(at, new[0].data[:2])
    for a, b in ((SCORES.start, SCORES.stop), (game.CREATURE_THAC0, game.CREATURE_THAC0 + 1)):
        g.write(at + a, new[0].data[a:b])
    print(c, gd.creature_name(creature), 'object', obj, 'sheet', index, 'HP', struct.unpack_from('<h', new[0].data)[0],
          'scores', list(new[0].data[SCORES]))
