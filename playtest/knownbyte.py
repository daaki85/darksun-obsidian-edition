# knownbyte.py MEMBER SPELL [VALUE]: the raw known byte of a Shattered Lands party member's spell (the game's known
# table, 138 bytes a member; known.py lists the names), read, or with VALUE written: a test edit, never saved. A
# priest's and a ranger's byte for a spell of its sphere is 01h (the creation screen marks them), so a member made a
# ranger with kitset.py needs `knownbyte.py M 71 1` before a rest can have it cast Cure Light Wounds. Run from playtest/.
import os, sys
PT = os.path.dirname(os.path.abspath(__file__))
__file__ = os.path.join(PT, 'live.py'); exec(open(__file__).read())
from dsloader import game, kits
m, s = int(sys.argv[1]), int(sys.argv[2])
at = game.far_pointer(gd.guest, gd.ds, kits.KNOWN_SPELLS_PTR) + m * (game.SPELL_COUNT + 1)
if len(sys.argv) > 3:
    gd.guest.write(at + s, bytes((int(sys.argv[3], 0),)))
print('member', m, 'spell', s, gd.spell_name(s), 'known byte %02Xh' % gd.guest.read(at + s, 1)[0], 'row at %05Xh, %d bytes a member' % (at, game.SPELL_COUNT + 1))
