# profset.py MEMBER [race=N] [cls=A,B,C] [lv=A,B,C] [kit=N] [halves=N] [hp=N] [psp=MOST[,NOW]] [spec=KIND,...] [enemy=K] [scores=STR,DEX,CON,INT,WIS,CHA] ...: a party member remade in
# memory for a test of what its class learns by level (dsloader/proficiencies.py): its classes, levels, kit byte (+43h, kitset.py's),
# the game's attacks a round in halves (+2Ah), hit points (most and now), the weapon specs
# (specialize.KINDS' names, _ for a space, the chosen one first), a ranger's species enemy (speciesenemy.KINDS) and the six scores, in the sheet and in the creature
# record. With `rav`, the running sequel ($WORK/rav.pid). With no more words, it only lists; with `rows`, it shows what the helper holds for the fight: its number and round, the foe each has taunted, and each member's row. A score of 25 makes a check at 19 or less, one of 3
# hardly ever: a way to see each outcome. Memory only: never save after.
import os, struct, sys  # noqa: E401
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]; sys.argv = sys.argv[:1]
if 'rav' in args:
    args.remove('rav')
    import argparse
    from paths import REPO, WORK
    sys.path.insert(0, os.path.join(REPO, 'obsidian-edition'))
    from dsloader import game, ravlog
    from dsloader.__main__ import connect
    g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
    ds = game.find_data_segment(g)
    ravlog.apply_layout()  # (game's numbers are the sequel's from here on)
    gd = game.GameData(g, ds, game.rules_from_settings({}))
else:
    exec(open(os.path.join(HERE, 'live.py')).read())
if 'rows' in args:  # (what the helper holds of this fight's proficiencies)
    from dsloader import proficiencies as P
    magic = next(m for m in (b'DSCLOGvf', b'DSCLOGR1') if any(g.read(i, 8) == m for i in range(0xA0000, 0x100000, 16)))
    at = P.place(g, next(i for i in range(0xA0000, 0x100000, 16) if g.read(i, 8) == magic))
    print('fight', g.read(at + P.FIGHTS, 1)[0], 'round', g.read(at + P.ROUND, 1)[0], 'taunts', struct.unpack('<4H', g.read(at + P.TAUNT, 8)))
    for m in range(4): print(m, *g.read(at + P.NOW + m * P.ROW, P.ROW))
    sys.exit()
from dsloader import game, kitpages, proficiencies as P, speciesenemy, specialize, vulture
sheets, creatures = game.table_pointer(g, ds, game.SHEETS_PTR), game.table_pointer(g, ds, game.CREATURES_PTR)
if args:
    m = int(args[0])
    rec = creatures + m * game.CREATURE_SIZE
    s = sheets + struct.unpack('<H', g.read(rec + game.CREATURE_SHEET_INDEX, 2))[0] * game.SHEET_SIZE
    for a in args[1:]:
        k, v = a.split('=')
        n = [specialize.KINDS.index(x.replace('_', ' ')) + 1 if k == 'spec' else int(x) for x in v.split(',')]
        if k == 'cls': g.write(s + game.SHEET_CLASSES, bytes((n + [0, 0])[:3]))
        elif k == 'lv': g.write(s + game.SHEET_LEVELS, bytes((n + [0, 0])[:3])); g.write(s + game.SHEET_LEVELS_BEFORE, bytes((n + [0, 0])[:3]))
        elif k == 'race': g.write(s + game.SHEET_RACE, bytes(n))
        elif k == 'kit': g.write(s + kitpages.KIT_BYTE, bytes(n))
        elif k == 'halves': g.write(s + game.SHEET_ATTACKS, bytes(n))
        elif k == 'hp': g.write(s + game.SHEET_MAX_HP, struct.pack('<H', n[0])); g.write(rec, struct.pack('<h', n[0]))
        elif k == 'psp': g.write(s + vulture.SHEET_MAX_PSP, struct.pack('<H', n[0])); g.write(rec + game.CREATURE_PSP, struct.pack('<h', n[-1]))
        elif k == 'spec':
            old = g.read(s, game.SHEET_SIZE)
            g.write(s + game.SPEC_SLOTS, game.packed_specs(n, game.sheet_age(old), game.sheet_roll(old)))
        elif k == 'enemy':
            old, = struct.unpack('<I', g.read(s + 4, 4)); g.write(s + 4, struct.pack('<I', speciesenemy.with_enemy(old, n[0])))
        elif k == 'scores': g.write(s + game.SHEET_ABILITIES, bytes(n)); g.write(rec + game.CREATURE_ABILITIES, bytes(n))
for m in range(4):
    r, sh = gd.creature(m), gd.sheet(m)
    print(m, gd.creature_name(m), 'race', sh[game.SHEET_RACE], 'cls', list(sh[game.SHEET_CLASSES:][:3]), 'lv', list(sh[game.SHEET_LEVELS:][:3]), 'halves', sh[game.SHEET_ATTACKS], 'specs', [specialize.KINDS[k - 1] for k in game.spec_kinds(sh) if k], 'kits', gd.kit_names(m) if hasattr(gd, 'kit_names') else gd.kit_ids(m),
          'HP', struct.unpack_from('<h', r)[0], 'PSP', struct.unpack_from('<h', r, game.CREATURE_PSP)[0], 'of', struct.unpack_from('<h', sh, vulture.SHEET_MAX_PSP)[0], 'scores', list(r[game.CREATURE_ABILITIES:game.CREATURE_ABILITIES + 6]), 'knows', ', '.join(P.learned(P.classes_of(gd, m), gd.kit_ids(m))))
