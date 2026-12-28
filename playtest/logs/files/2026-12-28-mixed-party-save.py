# 2026-12-28-mixed-party-save.py FOLDER [HOUR [HP]]: a copy of fountain-user in FOLDER with a party for 3.0.2's rules, so autosave and
# quick saves can stay on (nothing is edited in memory). HOUR: the clock (1, the night, unless given). HP: everyone's
# hit points now, for falls that bleed. BASE=NAME: made from another save (rest-no-call-user: by a fire ring).
#   0 Lex     human thief 8, no kit, WIS 14, short of 9 (Night Vision's roll)
#   1 Jenna   human ranger 8, no kit, WIS 13, short of 9 (the same)
#   2 Ester   elf fighter 8 / fire cleric 9 (Raise Dead; an elf can't be raised)
#   3 Seneca  human fire cleric 9 who was a preserver 8, in leather (priest spells in armour)
# PARTY=mages: a human preserver 7 short of 8, a human gladiator 8 short of 9, the same elf, and an elf fighter 6 / preserver 6
# short of preserver 7: two CHOOSE A SPELL pages after one fight.
import os, struct, sys
PT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader import game, gff, icons
CREATURES, SHEETS, KNOWN, SLOTS, CLOCK = (('SAVE', n) for n in (5, 6, 19, 22, 39))
FIRE = {*range(69, 75), *range(76, 83), 84, 85, 86, 87, 88, 89, 91, *range(94, 106), 107, 109, 110, 112, 113, 116, 117,
        118, 119, 120, 121, 124, 127, 128, 130, 131, 135, 136, 137}
MAGE = {8, 9, 12, 19, 24, 27, 29, 32, 41, 46}
#        race WIS classes      levels    XP      HP
PARTY = ((1, 14, (17, 0, 0), (8, 0, 0), 109500, 34, 13, set()),
         (1, 13, (16, 0, 0), (8, 0, 0), 149500, 44, 11, set()),
         (3, 19, (9, 3, 0), (8, 9, 0), 230000, 40, 11, FIRE),
         (1, 18, (3, 11, 0), (9, 8, 0), 230000, 36, 14, FIRE | MAGE))
if os.environ.get('PARTY') == 'mages':
    PARTY = ((1, 14, (11, 0, 0), (7, 0, 0), 89500, 28, 18, MAGE), (1, 13, (10, 0, 0), (8, 0, 0), 249500, 80, 13, set()),
             PARTY[2], (3, 12, (9, 11, 0), (6, 6, 0), 119000, 40, 15, MAGE))
folder, hour = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1
hurt = int(sys.argv[3]) if len(sys.argv) > 3 else 999
os.makedirs(folder, exist_ok=True)
save = {n: open(os.path.join(PT, 'saves', os.environ.get('BASE', 'fountain-user'), n), 'rb').read()
        for n in ('SAVE01.SAV', 'CHARSAVE.GFF', 'DARKSAVE.GFF')}
chunks = gff.read_gff(save['SAVE01.SAV'])
creatures, sheets, known, slots = (bytearray(chunks[k]) for k in (CREATURES, SHEETS, KNOWN, SLOTS))
for m, (race, wis, classes, levels, xp, hp, thac0, spells) in enumerate(PARTY):
    s, c = m * game.SHEET_SIZE, m * game.CREATURE_SIZE
    struct.pack_into('<I', sheets, s, xp)
    struct.pack_into('<HH', sheets, s + 8, hp, max(hp - 2 * levels[0], 1))  # (the most, and the dice alone: a level's most is made from them)
    struct.pack_into('<h', creatures, c, min(hp, hurt))
    sheets[s + 0x18], sheets[s + 0x1F], creatures[c + 0x26], creatures[c + 0x1F] = race, wis, wis, thac0
    sheets[s + 0x21:s + 0x27] = bytes(classes + levels)
    sheets[s + 0x3F:s + 0x42] = bytes(levels)
    sheets[s + 0x2A] = 3 if m in (1, 2) else 2
    known[m * 138:m * 138 + 138] = bytes(int(k in spells) for k in range(138))
    slots[m * 30:m * 30 + 30] = bytes(30)
    if spells & FIRE:
        slots[m * 30 + 21:m * 30 + 26] = bytes((6, 6, 4, 3, 2))
    if spells & MAGE:
        slots[m * 30 + 12:m * 30 + 16] = bytes((4, 3, 3, 2))
save['SAVE01.SAV'] = icons.with_chunks(save['SAVE01.SAV'], {
    CREATURES: bytes(creatures), SHEETS: bytes(sheets), KNOWN: bytes(known), SLOTS: bytes(slots),
    CLOCK: struct.pack('<i', 86400 + hour * 3600 - game.CLOCK_START)})
for name, content in save.items():
    with open(os.path.join(folder, name), 'wb') as f:
        f.write(content)
