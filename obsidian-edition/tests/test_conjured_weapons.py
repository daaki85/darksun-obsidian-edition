"""Shillelagh, Flame Blade and their like with a weapon in hand, in both games: refused before the slot is spent
(the helpers' CONJURE_GATE, at the start of the game's casting routine). The helper runs on an emulated processor."""
import struct
import unittest

try:
    from unicorn import UC_HOOK_CODE
    from test_far_init import ASMS, Machine, STACK_SEG, TSR, Uc
except ImportError:
    Uc = None

DS = 0x5000
CREATURES, ITEMS, OVERLAY = 0x7000, 0x7800, 0x8000  # (past the helper and the stack)
BP, LIST, FIRST_ITEM = 0x200, 0x201, 7
RIGHT, LEFT, ARMS = 3, 10, 5


class Game:
    def __init__(self, helper, site, spells, message, box, things_gap, things, creatures_ptr, creature_size, flags,
                 items_ptr, item_size, slot, pick):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})


WAKE = Game("DSCLOG2", "probe_cast", (126, 134, 144, 177), 0x98D, 0x466A - 0x47E0, 0x3F49 - 0x47E0, 0xC33, 0x19C9, 0x31, 0x18,
            0x19C1, 0x17, 0x13, 0x6273)
SL = Game("DSCLOG", "cast_site", (79, 85, 89), 0x1E89, 0x41B4 - 0x4356, 0x3972 - 0x4356, 0xC36, 0x1665, 0x3A, 0x21,
          0x165D, 0x15, 0x11, 0x54F9)


@unittest.skipIf(Uc is None, "needs unicorn and nasm")
class ConjuredWeaponTests(unittest.TestCase):
    def cast(self, g, spell, slots, caster=1, target=1, computer=False, moved=False):
        """(whether the routine goes on to cast SPELL, the messages shown) with items in SLOTS on the target's creature."""
        m = Machine(ASMS[g.helper])
        cpu, stack = m.mu, STACK_SEG * 16
        if g is SL:                             # (the tail's segment, which DSCLOG's install works out)
            cpu.mem_write(TSR * 16 + m.sym["tail_seg"], struct.pack("<H", TSR + m.sym["tail_start"] // 16))
        cpu.mem_write(DS * 16 + g.creatures_ptr, struct.pack("<HH", 0, CREATURES))
        cpu.mem_write(DS * 16 + g.items_ptr, struct.pack("<HH", 0, ITEMS))
        for n in range(4):
            lists = [9999] * 3
            if n == target and slots:
                lists[1] = LIST
            cpu.mem_write(CREATURES * 16 + n * g.creature_size + 8, struct.pack("<HHH", *lists))
            cpu.mem_write(CREATURES * 16 + n * g.creature_size + g.flags, bytes([0x20 if computer and n == caster else 0]))
        things = (DS + g.things_gap) * 16 + g.things
        cpu.mem_write(things + 3 * LIST, struct.pack("<BH", 1, FIRST_ITEM))
        for n, slot in enumerate(slots):
            at = ITEMS * 16 + (FIRST_ITEM + n) * g.item_size
            cpu.mem_write(at + 4, struct.pack("<H", FIRST_ITEM + n + 1 if n + 1 < len(slots) else 9999))
            cpu.mem_write(at + g.slot, bytes([slot]))
        box = (DS + g.box) * 16 + 0x2A
        cpu.mem_write(box, b"\xCB")
        # the casting routine's frame: its arguments, then the two registers it pushed, then the INT's
        cpu.mem_write(stack + BP + 6, struct.pack("<HHH", caster, target, spell))
        cpu.mem_write(stack + BP - 10, struct.pack("<HHHHH", 0x588, OVERLAY, 0x202, 0x1111, 0x2222))
        regs = dict(CS=TSR, DS=DS, ES=0x1234, SS=STACK_SEG, SP=BP - 10, BP=BP, SI=0x77, DI=0x88, AX=0x99, BX=0xAA, DX=0xBB, FS=0, GS=0x5)
        m.set(**regs)
        said, ends, left = [], [], {}

        def look(mu, address, size, _):
            if address == box:
                sp, bp = stack + m.reg("SP"), stack + m.reg("BP")
                said.append(struct.unpack("<HH", mu.mem_read(sp + 4, 4)))
                self.assertEqual(struct.unpack("<HHH", mu.mem_read(bp, 6)), (BP, 0x588, OVERLAY))  # (a frame to fix up)
                self.assertTrue(m.reg("EFLAGS") & 0x200)
                if moved:                       # (as the overlay manager does)
                    mu.mem_write(bp + 2, struct.pack("<HH", 0x599, OVERLAY + 9))
            elif address in (OVERLAY * 16 + 0x588, (OVERLAY + 9) * 16 + 0x599):
                ends.append(address)
                left.update((name, m.reg(name)) for name in list(regs) + ["CX"])
                mu.emu_stop()
        cpu.hook_add(UC_HOOK_CODE, look)
        cpu.emu_start(TSR * 16 + m.sym[g.site], 0, count=200000)
        self.assertEqual(len(ends), 1)
        self.assertEqual(ends[0] == OVERLAY * 16 + 0x588, not (moved and said))
        for name in ("DS", "ES", "SS", "BP", "SI", "DI", "AX", "BX", "DX", "GS"):
            self.assertEqual(left[name], regs[name], name)
        self.assertEqual((left["CX"], left["SP"]), (caster, BP - 4))
        self.assertTrue(all(x == (g.message, DS) for x in said))
        self.assertEqual(cpu.mem_read(DS * 16 + g.pick + 3, 1)[0], 0x40 if said else 0)  # (marked for the spender)
        now = struct.unpack("<H", cpu.mem_read(stack + BP + 0xA, 2))[0]
        self.assertIn(now, (spell, 0x7F00 | spell))
        return now == spell, len(said)

    def test_refused_with_no_hand_free(self):
        for g, full in ((WAKE, (RIGHT, LEFT)), (SL, (RIGHT,))):
            for spell in g.spells:
                for moved in (False, True):
                    self.assertEqual(self.cast(g, spell, (ARMS,) + full, moved=moved), (False, 1), (g.helper, spell))
            self.assertEqual(self.cast(g, g.spells[0], full, caster=0, target=3), (False, 1))

    def test_cast_with_the_hand_free(self):
        for g, held in ((WAKE, (RIGHT,)), (WAKE, (LEFT,)), (WAKE, ()), (SL, (LEFT,)), (SL, ())):
            self.assertEqual(self.cast(g, g.spells[0], (ARMS,) + held), (True, 0), (g.helper, held))

    def test_the_rest_as_the_game(self):
        for g in (WAKE, SL):
            full = (RIGHT, LEFT)
            self.assertEqual(self.cast(g, 1, full), (True, 0))
            self.assertEqual(self.cast(g, g.spells[0], full, computer=True), (True, 0))
            self.assertEqual(self.cast(g, g.spells[0], full, caster=5, target=1), (True, 0))

    def spend(self, g, member, given=1, kind=1):
        """What the spender is given, the pick's kind and member after it, and whether it sees no pick (kind FFh)."""
        m = Machine(ASMS[g.helper])
        cpu, stack, ends = m.mu, STACK_SEG * 16, []
        cpu.mem_write(DS * 16 + g.pick, struct.pack("<HBB", g.spells[0], kind, member))
        cpu.mem_write(stack + BP + 6, struct.pack("<H", given))
        cpu.mem_write(stack + BP - 6, struct.pack("<HHH", 0x588, OVERLAY, 0x202))
        m.set(CS=TSR, DS=DS, ES=0x1234, SS=STACK_SEG, SP=BP - 6, BP=BP, AX=0x99, EFLAGS=2)

        def look(mu, address, size, _):
            if address == OVERLAY * 16 + 0x588:
                ends.append((m.reg("SP"), m.reg("BP"), m.reg("AX"), bool(m.reg("EFLAGS") & 0x40)))
                mu.emu_stop()
        cpu.hook_add(UC_HOOK_CODE, look)
        cpu.emu_start(TSR * 16 + m.sym["ms_spend" if g is SL else "ms_spend_s"], 0, count=10000)
        self.assertEqual(ends[0][:3], (BP, BP, 0x99))
        return (struct.unpack("<H", cpu.mem_read(stack + BP + 6, 2))[0],
                tuple(cpu.mem_read(DS * 16 + g.pick + 2, 2)), ends[0][3])

    def test_nothing_spent(self):
        for g in (WAKE, SL):
            for given in (0, 1):
                self.assertEqual(self.spend(g, 0x42, given), (0, (1, 2), False))       # (refused: a cancel)
                self.assertEqual(self.spend(g, 0x02, given), (given, (1, 2), False))   # (cast, or cancelled)
            self.assertEqual(self.spend(g, 0x0F, 1, 0xFF), (1, (0xFF, 0x0F), True))    # (nothing picked)


if __name__ == "__main__":
    unittest.main()
