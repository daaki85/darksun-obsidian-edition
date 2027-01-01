"""The rangers' species enemies: the kinds, the four bytes that keep the choice, the helpers' +4 and the window."""
import re
import shutil
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from dsloader import game, kits, speciesenemy as s, specieswindow as w
from test_dsclog_drawing import DOS, build

RANGER, PSIONICIST, FIGHTER = 13, 12, 9
# (the helpers' own numbers for the window, as their source has them)
EQUS = dict(re.findall(r"^(ENEMY\w*|LV_ENEMY)\s+equ\s+(\S+)", (Path(DOS) / "shared_routines.inc").read_text(), re.M))
ENEMY_X, ENEMY_Y = (320 - w.WIDTH) // 2, (200 - w.HEIGHT) // 2
XP_MOST = 10_000_000


class Guest:
    """Memory with every member's sheet in it, one after another from SHEETS."""
    SHEETS = 0x20000

    def __init__(self):
        self.bytes = bytearray(0x40000)
        self.wrote = []

    def read(self, at, n):
        return bytes(self.bytes[at:at + n])

    def write(self, at, data):
        self.wrote.append(at)
        self.bytes[at:at + len(data)] = data


class Party:
    """A game of members and foes: each (name, race, classes awake)."""
    ds = 0x1000

    def __init__(self, *people, kit=()):
        self.guest, self.people, self.kits, self.status = Guest(), list(people), list(kit), game.STATUS_OKAY
        self.gone = set()  # (the places with nobody of the party)
        struct.pack_into("<HH", self.guest.bytes, self.ds * 16 + game.SHEETS_PTR, 0, Guest.SHEETS // 16)
        for i, (_, race, _) in enumerate(people):
            self.guest.bytes[Guest.SHEETS + i * game.SHEET_SIZE + game.SHEET_RACE] = race

    def sheet(self, i):
        return self.guest.read(Guest.SHEETS + i * game.SHEET_SIZE, game.SHEET_SIZE) if i < len(self.people) else b""

    def creature(self, i):
        out = bytearray(game.CREATURE_SIZE)
        struct.pack_into("<H", out, game.CREATURE_SHEET_INDEX, i)
        out[game.CREATURE_STATUS] = self.status
        return bytes(out)

    def creature_name(self, i):
        return self.people[i][0]

    def in_party(self, i):
        return i not in self.gone

    def give(self, i, kind):
        """Member I's species enemy, as the helper writes it."""
        self.put(i, s.SHEET_VALUE, struct.pack("<I", s.with_enemy(s.value_of(self, i), kind)))

    def put(self, i, at, data):
        self.guest.write(Guest.SHEETS + i * game.SHEET_SIZE + at, data)

    def class_awake(self, i, classes):
        return i < len(self.people) and bool(set(self.people[i][2]) & set(classes))

    def combatants(self):
        return {i: i for i in range(len(self.people))}

    def kit_ids(self, i):
        return self.kits

    def kit(self, i):
        return "Stalker" if self.kits else None


def fight():
    """Four members (a ranger, a fighter, a psionicist who was a ranger, a ranger), then foes."""
    return Party(("Jenna", 1, [RANGER]), ("Lex", 1, [FIGHTER]), ("Wulf", 1, [PSIONICIST]), ("Templar", 1, [RANGER]),
                 ("Templar", 1, []), ("Zombie", game.UNDEAD, []), ("Guard", game.RACE_HALF_GIANT, []))


class KindTests(unittest.TestCase):
    def test_kinds_by_name_and_by_race(self):
        for name, race, kind in (("Templar", 1, s.TEMPLARS), ("Zombie", 1, s.UNDEAD), ("Guard", 5, s.GIANTS),
                                 ("Meorty", 1, s.UNDEAD), ("Thief", 1, s.SLAVERS), ("Psurlon", 12, s.MINDS),
                                 ("Champion", s.MONSTER, s.LIZARDS), ("Champion", 1, 0), ("Draxan", 1, 0),
                                 ("Arena Guard", 1, 0), ("Tyrian Soldier", 1, 0)):
            self.assertEqual(s.kind_of(name, race), kind, name)

    def test_every_kind_is_whole(self):
        self.assertEqual(set(s.KINDS), set(s.NAMES.values()))
        self.assertLessEqual(len(s.KINDS), w.PLACES)
        self.assertLessEqual(max(s.KINDS), s.ENEMY_MASK)
        self.assertEqual(len(s.NAMES), sum(len(names) for names in s._PEOPLE.values()))  # (nobody of two kinds)

    def test_a_seeker_only_the_evil(self):
        self.assertEqual(s.choices([]), tuple(s.KINDS))
        self.assertEqual(s.choices([kits.SEEKER]), (s.UNDEAD, s.MINDS, s.SLAVERS, s.TEMPLARS))

    def test_a_members_name_is_the_players(self):
        self.assertEqual(s.creature_kind(fight(), 3), 0)  # (one called Templar)
        self.assertEqual(s.creature_kind(fight(), 4), s.TEMPLARS)


class ValueTests(unittest.TestCase):
    def test_no_experience_is_taken_for_a_choice(self):
        for xp in (0, 1, 88_000, XP_MOST):
            self.assertEqual(s.enemy_of(xp), 0)
            for kind in s.KINDS:
                value = s.with_enemy(xp, kind)
                self.assertEqual(s.enemy_of(value), kind)
                self.assertTrue(XP_MOST < value < 1 << 31)  # (an award writes a bigger number only, signed or not)
                self.assertEqual(value & (1 << s.ENEMY_SHIFT) - 1, 0)

    def test_other_bits_stay(self):
        value = s.with_enemy(0, s.GIANTS) | 0x155 | 5 << 27
        self.assertEqual(s.with_enemy(value, s.UNDEAD) & ~(s.ENEMY_MASK << s.ENEMY_SHIFT),
                         value & ~(s.ENEMY_MASK << s.ENEMY_SHIFT))
        self.assertRaises(ValueError, s.with_enemy, 0, 32)

    def test_a_sleeping_ranger_has_none(self):
        gd = fight()
        gd.give(2, s.TEMPLARS)
        self.assertEqual(s.enemy(gd, 2), 0)
        self.assertIsNone(s.to_hit(gd, 2, 4))
        gd.people[2] = ("Wulf", 1, [PSIONICIST, RANGER])
        self.assertEqual(s.to_hit(gd, 2, 4), ("species enemy", 4))

    def test_the_kit_line(self):
        gd = fight()
        self.assertIsNone(s.kit_line(gd, 0))
        gd.give(0, s.GIANTS)
        self.assertEqual(s.kit_line(gd, 0), "Species enemy: Giants")
        gd.kits = [kits.STALKER]
        self.assertEqual(s.kit_line(gd, 0), "Stalker; Species enemy: Giants")

    def test_a_number_of_no_kind(self):
        """A damaged sheet's, or a later version's kind: the kit alone is told, no bonus, and the number is kept."""
        gd = fight()
        gd.kits = [kits.STALKER]
        for kind in range(len(s.KINDS) + 1, s.ENEMY_MASK + 1):
            gd.give(0, kind)
            self.assertEqual((s.enemy(gd, 0), s.kit_line(gd, 0)), (0, "Stalker"))
            self.assertEqual(s.without(gd), [3])


class TableTests(unittest.TestCase):
    def test_a_bit_for_each_who_hates_it(self):
        gd = fight()
        self.assertEqual(s.enemy_table(gd), bytes(s.ENEMY_BYTES))
        gd.give(0, s.TEMPLARS)
        gd.give(3, s.TEMPLARS)
        table = s.enemy_table(gd)
        self.assertEqual([table[c // 2] >> 4 * (c % 2) & 15 for c in range(8)], [0, 0, 0, 0, 0b1001, 0, 0, 0])

    def test_written_when_it_changes(self):
        gd, writer = fight(), s.Enemies()
        gd.give(0, s.UNDEAD)
        gd.guest.wrote.clear()
        with patch.object(s, "place", return_value=0x500):
            writer.update(gd, 0)
            writer.update(gd, 0)
            self.assertEqual(gd.guest.wrote, [0x500])
            self.assertEqual(gd.guest.read(0x502, 1), b"\x10")  # (combatant 5, member 0)
            writer.on = False
            writer.update(gd, 0)
            self.assertEqual(gd.guest.read(0x500, s.ENEMY_BYTES + 1), bytes(s.ENEMY_BYTES) + b"\1")  # (the window off too)
        with patch.object(s, "place", return_value=None):  # (a helper without the table)
            writer.forget()
            writer.on = True
            writer.update(gd, 0)
            self.assertEqual(len(gd.guest.wrote), 2)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(unittest.TestCase):
    """ENEMY_HIT and the table's place, as assembled."""
    TARGET = {"dsclog.asm": 0x494A, "dsclog2.asm": 0x4206}  # (DS: the combatant the attack is at)

    def run_hit(self, asm, attacker, target, marks):
        """What ENEMY_HIT adds for ATTACKER against combatant TARGET, with MARKS in the table."""
        exe, symbols = build(str(Path(DOS) / asm))
        body = bytearray(exe[16 * struct.unpack_from("<H", exe, 8)[0]:])
        image, stack, back = 0x10000, 0x90000, 0xFFF0
        for combatant, mask in marks.items():
            body[symbols["enemy_bits"] + combatant // 2] |= mask << 4 * (combatant % 2)
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(image, bytes(body))
        cpu.mem_write(image + symbols["tail_seg"], struct.pack("<H", image // 16 + symbols["TAIL_PARAS"]))
        ds = 0x4356 if asm == "dsclog.asm" else 0x47E0
        cpu.mem_write(ds * 16 + self.TARGET[asm], struct.pack("<H", target))
        cpu.mem_write(stack + 0x800 + 0x0E, struct.pack("<H", attacker))
        cpu.mem_write(stack + 0x700, struct.pack("<H", back))
        kept = {reg.UC_X86_REG_CX: 0x1234, reg.UC_X86_REG_SI: 0x2345, reg.UC_X86_REG_ES: 0x3456}
        for register, value in ((reg.UC_X86_REG_CS, image // 16), (reg.UC_X86_REG_DS, ds), (reg.UC_X86_REG_SS, stack // 16),
                                (reg.UC_X86_REG_SP, 0x700), (reg.UC_X86_REG_BP, 0x800), (reg.UC_X86_REG_AX, 0xFFFE),
                                *kept.items()):
            cpu.reg_write(register, value)
        cpu.emu_start(image + symbols["enemy_hit"], image + back, count=100)
        self.assertEqual(cpu.reg_read(reg.UC_X86_REG_IP), back)
        for register, value in kept.items():
            self.assertEqual(cpu.reg_read(register), value)
        return (cpu.reg_read(reg.UC_X86_REG_AX) ^ 0x8000) - 0x8000 + 2

    def test_four_for_the_member_who_hates_the_target(self):
        for asm in ("dsclog.asm", "dsclog2.asm"):
            marks = {20: 0b0010, 21: 0b1001, 519: 0b0100}
            for attacker, target, more in ((1, 20, 4), (0, 20, 0), (2, 20, 0), (3, 20, 0), (0, 21, 4), (3, 21, 4), (1, 21, 0),
                                           (2, 519, 4), (3, 519, 0), (1, 22, 0), (4, 20, 0), (17, 21, 0), (0, 520, 0),
                                           (0, 0xFFFF, 0)):
                with self.subTest(asm=asm, attacker=attacker, target=target):
                    self.assertEqual(self.run_hit(asm, attacker, target, marks), more)

    def machine(self, asm):
        """The helper ASM in memory, its tail where it says, and a call of one of its routines with REGISTERS."""
        exe, symbols = build(str(Path(DOS) / asm))
        image, stack, back, ds = 0x10000, 0x90000, 0xFFF0, 0x7000
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(image, exe[16 * struct.unpack_from("<H", exe, 8)[0]:])
        cpu.mem_write(image + symbols["tail_seg"], struct.pack("<H", image // 16 + symbols["TAIL_PARAS"]))

        def call(name, **registers):
            cpu.mem_write(stack + 0x700, struct.pack("<H", back))
            for register, value in {"cs": image // 16, "ds": ds, "ss": stack // 16, "sp": 0x700, "bx": 0x1234, **registers}.items():
                cpu.reg_write(getattr(reg, "UC_X86_REG_" + register.upper()), value)
            cpu.emu_start(image + symbols[name], image + back, count=5000)
            self.assertEqual(cpu.reg_read(reg.UC_X86_REG_IP), back)
            return lambda register: cpu.reg_read(getattr(reg, "UC_X86_REG_" + register.upper()))
        return cpu, symbols, image, ds, call

    def test_the_choice_as_the_loader_reads_it(self):
        for asm, pointer, size in (("dsclog.asm", game.SHEETS_PTR, 0x47), ("dsclog2.asm", 0x19C5, 0x48)):
            cpu, symbols, image, ds, call = self.machine(asm)
            cpu.mem_write(ds * 16 + pointer, struct.pack("<HH", 0x40, 0x8000))
            at = 0x80040 + 2 * size + s.SHEET_VALUE
            cpu.mem_write(image + symbols["lv_member"], struct.pack("<H", 2))
            for before in (0, 88_000, XP_MOST, s.with_enemy(0, s.GIANTS) | 0x155 | 5 << 27):
                for kind in s.KINDS:
                    cpu.mem_write(at - 4, b"\xAA" * 12)
                    cpu.mem_write(at, struct.pack("<I", before))
                    call("enemy_take", ax=kind - 1)
                    self.assertEqual(bytes(cpu.mem_read(at - 4, 12)),
                                     b"\xAA" * 4 + struct.pack("<I", s.with_enemy(before, kind)) + b"\xAA" * 4)

    def test_the_words_under_the_icons(self):
        for asm in ("dsclog.asm", "dsclog2.asm"):
            cpu, symbols, image, ds, call = self.machine(asm)
            for kind, name in s.KINDS.items():
                got = call("enemy_words_of", ax=kind - 1)
                self.assertEqual(got("bx"), 0x1234)  # (the hover's own: it crashed the game)
                words = [bytes(cpu.mem_read(got("ax") * 16 + got(r), 40)).split(b"\0")[0].decode() for r in ("si", "di")]
                self.assertIn(words[0], (name.upper(), name.upper().removeprefix("THE ")))
                self.assertLessEqual(max(map(len, words)), 23)  # (about 125 pixels: no wider than the icons above, 151)

    def test_the_window_as_the_loader_makes_it(self):
        self.assertEqual([int(EQUS[n], 0) for n in ("ENEMY_ID", "ENEMY_FIRST", "ENEMY_KINDS", "ENEMY_WIDTH")],
                         [w.WINDOW, w.FIRST, len(s.KINDS), w.WIDTH])
        self.assertEqual(int(EQUS["ENEMY_EVIL"][:-1], 2), sum(1 << kind - 1 for kind in s.EVIL))
        for asm in ("dsclog.asm", "dsclog2.asm"):
            symbols = build(str(Path(DOS) / asm))[1]
            self.assertEqual([symbols[n] - symbols["enemy_bits"] for n in ("enemy_off", "enemy_req", "enemy_asked")],
                             [s.OFF, s.REQUEST, s.ASKED])

    def test_the_slot_under_the_pointer(self):
        for asm in ("dsclog.asm", "dsclog2.asm"):
            cpu, symbols, image, ds, call = self.machine(asm)
            cpu.mem_write(image + symbols["lv_mode"], bytes([int(EQUS["LV_ENEMY"])]))
            cpu.mem_write(image + symbols["pk_count"], struct.pack("<H", len(s.KINDS)))
            cpu.mem_write(image + symbols["pk_order"], bytes(range(len(s.KINDS))))
            for index in range(w.PLACES):
                x, y = w.place(index)
                for dx, dy, inside in ((1, 1, True), (w.SLOT - 1, w.SLOT - 1, True), (-2, 1, False), (w.SLOT + 1, 1, False)):
                    got = call("pk_slot_at", cx=ENEMY_X + x + dx, dx=ENEMY_Y + y + dy)("ax") & 0xFF
                    self.assertEqual(got, index if inside and index < len(s.KINDS) else 0xFF, (asm, index, dx, dy))

    def test_the_loader_finds_the_table(self):
        for asm in ("dsclog.asm", "dsclog2.asm"):
            exe, symbols = build(str(Path(DOS) / asm))
            at = 16 * struct.unpack_from("<H", exe, 8)[0] + symbols["enemy_bits"]
            self.assertEqual(exe[at - len(s.MARK):at], s.MARK)
            self.assertEqual(symbols["enemy_bits"] - symbols["large_bits"], s.sizes.LARGE_BYTES + len(s.MARK))


class AskingTests(unittest.TestCase):
    AT = 0x500

    def helper(self, gd):
        """What the helper does with a request: that member is asked. Who it was, None with no request."""
        at = self.AT + s.REQUEST
        request, asked = struct.unpack("<BH", gd.guest.read(at, 3))
        if request:
            gd.guest.write(at, struct.pack("<BH", 0, asked | 1 << request - 1))
        return request - 1 if request else None

    def look(self, ask, gd, load, ready, now, at=AT):
        said = ask.look(gd, load, at, ready, now)
        return said, self.helper(gd)

    def test_each_ranger_once_a_load(self):
        gd, ask = fight(), s.Asking()
        self.assertEqual(self.look(ask, gd, 1, True, 10), ([], None))  # (the map has just come up)
        self.assertEqual(self.look(ask, gd, 1, True, 11), ([], 0))
        self.assertEqual(self.look(ask, gd, 1, False, 12), ([], None))  # (her window is up)
        self.assertEqual(self.look(ask, gd, 1, True, 13), ([], None))
        self.assertEqual(self.look(ask, gd, 1, True, 14), ([], 3))
        self.assertEqual(self.look(ask, gd, 1, True, 20), ([], None))
        self.assertEqual(self.look(ask, gd, 1, True, 30), ([], None))
        self.assertEqual(self.look(ask, gd, 2, True, 40), ([], None))
        self.assertEqual(self.look(ask, gd, 2, True, 41), ([], 0))

    def test_only_what_is_chosen_is_told(self):
        gd, ask = fight(), s.Asking()
        gd.give(3, s.GIANTS)
        self.assertEqual(self.look(ask, gd, 1, False, 1)[0], [])  # (had at the load)
        gd.give(0, s.MINDS)
        self.assertEqual(self.look(ask, gd, 1, False, 2)[0], ["Jenna's species enemy: Mind-eaters. +4 to hit them from now on."])
        self.assertEqual(self.look(ask, gd, 1, False, 3)[0], [])
        gd.gone = {2}
        gd.give(2, s.VERMIN)
        self.assertEqual(self.look(ask, gd, 1, False, 3)[0], [])  # (an empty place, its sheet another's)
        gd.people[1] = ("Lex", 1, [RANGER])  # (another in the place of a member: nothing chosen)
        gd.give(1, s.VERMIN)
        self.assertEqual(self.look(ask, gd, 1, False, 4)[0], [])

    def skip(self, gd, member, picks):
        gd.put(member, s.SHEET_VALUE, struct.pack("<I", s.with_enemy(0, 0) | picks << s.LATER_SHIFT))

    def request(self, gd):
        value = gd.guest.read(self.AT + s.REQUEST, 1)[0]
        gd.guest.write(self.AT + s.REQUEST, b"\0")
        return (value & 7, value >> 3) if value else None

    def test_skipped_psionic_picks_once_a_load(self):
        for enemies in (True, False):  # (whatever the species enemies' switch says)
            gd, ask = Party(*[(n, 1, [game.PSIONICIST]) for n in "ABC"], ("D", 1, [game.FIGHTER])), s.Asking()
            look = lambda load, now: (ask.look(gd, load, self.AT, True, now, enemies=enemies), self.request(gd))[1]
            self.skip(gd, 1, 2)
            self.skip(gd, 2, 40)
            self.skip(gd, 3, 3)  # (no psionicist now)
            self.assertEqual([look(1, now) for now in (0, 1, 2, 3, 4, 5)], [None, (2, 2), None, (3, 31), None, None])
            self.skip(gd, 0, 1)  # (skipped since the load)
            self.assertEqual([look(1, now) for now in (6, 7, 8)], [None] * 3)
            self.skip(gd, 1, 0)
            self.assertEqual([look(2, now) for now in (9, 10, 11, 12)], [None, (1, 1), None, (3, 31)])

    def test_a_helper_without_the_table_is_let_be(self):
        gd, ask = fight(), s.Asking()
        gd.guest.wrote.clear()
        for now in range(5):
            self.assertEqual(ask.look(gd, 1, None, True, now), [])
        self.assertEqual(gd.guest.wrote, [])

    def test_who_is_asked(self):
        gd = fight()
        self.assertEqual(s.without(gd), [0, 3])
        gd.gone = {3}  # (dropped, or a place never filled)
        self.assertEqual(s.without(gd), [0])
        gd.gone = set()
        gd.give(0, s.GIANTS)
        self.assertEqual(s.without(gd), [3])
        gd.status = game.OUT_COLD
        self.assertEqual(s.without(gd), [])

    def test_a_human_just_changed_to_ranger_waits_for_the_second_level(self):
        gd = fight()
        for race, classes, level, asked in ((game.HUMAN, (RANGER, FIGHTER), 1, False), (game.HUMAN, (RANGER, FIGHTER), 2, True),
                                            (game.HUMAN, (RANGER, 0), 1, True), (4, (RANGER, FIGHTER), 1, True)):
            gd.put(3, game.SHEET_RACE, bytes([race]))
            gd.put(3, game.SHEET_CLASSES, bytes(classes))
            gd.put(3, game.SHEET_LEVELS, bytes([level]))
            self.assertEqual(3 in s.without(gd), asked, (race, classes, level))


class WindowTests(unittest.TestCase):
    def test_the_places_are_inside_and_apart(self):
        places = [w.place(i) for i in range(w.PLACES)]
        for i, (x, y) in enumerate(places):
            self.assertTrue(0 < x and x + w.SLOT < w.WIDTH and 0 < y and y + w.SLOT < w.HEIGHT)
            for left, top in places[:i]:
                self.assertTrue(abs(x - left) >= w.SLOT or abs(y - top) >= w.SLOT)

    def test_the_art(self):
        """Both games': whole panels, the same but for the places, and each kind's picture clear at its edge."""
        inside = {(x + i, y + j) for x, y in map(w.place, range(w.PLACES)) for i in range(w.SLOT) for j in range(w.SLOT)}
        for game in ("sl", "rav"):
            panel, face, pictures = w.drawn(game)
            self.assertEqual((len(panel), len(panel[0])), (w.HEIGHT, w.WIDTH))
            for y, (row, tiled) in enumerate(zip(panel, face)):
                self.assertNotIn(None, row + tiled)
                self.assertEqual([p for x, p in enumerate(row) if (x, y) not in inside],
                                 [p for x, p in enumerate(tiled) if (x, y) not in inside])
            wiped = {"sl": 0xFE, "rav": 0xFD}[game]  # (what the helper wipes a line of text with: PK_PICK_SECOND)
            stone = [p for row in panel[108:123] for p in row[10:w.WIDTH - 10]]
            self.assertGreater(stone.count(wiped) / len(stone), .9, game)
            for kind in s.KINDS:
                edge = pictures[kind][0] + pictures[kind][-1] + [row[i] for row in pictures[kind] for i in (0, -1)]
                self.assertEqual(set(edge), {None}, (game, kind))

    def test_a_layer_of_another_size(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(w, "ART", Path(folder) / "art.zip"):
            with zipfile.ZipFile(w.ART, "w") as archive:
                for name in ("panel", "face"):
                    archive.writestr(f"sl-{name}", bytes([17]) * (w.WIDTH * w.HEIGHT))
                    archive.writestr(f"rav-{name}", b"short")
                for kind in s.KINDS:
                    archive.writestr(f"sl-{kind}", bytes([kind, w.CLEAR]) * (w.SLOT * w.SLOT // 2))
            panel, face, pictures = w.drawn("sl")
            self.assertEqual((len(panel), len(panel[0]), face), (w.HEIGHT, w.WIDTH, panel))
            self.assertEqual({kind: rows[0][:2] for kind, rows in pictures.items()}, {kind: [kind, None] for kind in s.KINDS})
            self.assertRaises(ValueError, w.drawn, "rav")


class SwitchTests(unittest.TestCase):
    def test_on_unless_turned_off(self):
        self.assertTrue(s.on({}) and s.on({s.SETTING: True}) and s.on({s.SETTING: None}))
        self.assertFalse(s.on({s.SETTING: False}))


if __name__ == "__main__":
    unittest.main()
