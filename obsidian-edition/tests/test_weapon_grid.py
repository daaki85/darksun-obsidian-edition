"""Exercise the live picker map and the draw/click probes in both DOS helpers."""
import os
import shutil
import struct
import unittest

from test_dsclog_drawing import ASM, TSR, SS, Uc, build
from dsloader import specialize, weaponpages as wp


@unittest.skipUnless(Uc and shutil.which("nasm"), "needs nasm and unicorn")
class WeaponGridTests(unittest.TestCase):
    def test_reflow(self):
        from unicorn import UC_ARCH_X86, UC_MODE_16, UC_HOOK_INTR
        from unicorn import x86_const as r
        for rav in (False, True):
            with self.subTest(rav=rav):
                exe, sym = build(os.path.join(os.path.dirname(ASM), "dsclog2.asm") if rav else ASM)
                mu = Uc(UC_ARCH_X86, UC_MODE_16)
                mu.mem_map(0, 0x100000)
                base = TSR * 16
                mu.mem_write(base, exe[struct.unpack_from("<H", exe, 8)[0] * 16:])
                def run(name, stop=0xfff0, eax=0):
                    for reg, val in dict(cs=TSR, ds=SS, es=SS, ss=SS, esp=0x800, ebp=0x900, ebx=0x200, eax=eax).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), val)
                    mu.mem_write(SS * 16 + 0x800, struct.pack("<HHH", stop, TSR, 2))
                    mu.emu_start(base + sym[name], base + stop, count=5000)
                    self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), stop)
                    return mu.reg_read(r.UC_X86_REG_EAX)

                operations = []
                paints = []

                def pointer(cpu, number, _):
                    # Stand in for the two game routines, preserving their far call layout.
                    sp = SS * 16 + cpu.reg_read(r.UC_X86_REG_SP)
                    if number == 0x61:
                        tag, cid = struct.unpack("<4sH", cpu.mem_read(sp + 8, 6))
                        self.assertEqual(tag, b"BUTN")
                        cpu.reg_write(r.UC_X86_REG_DX, SS)
                        cpu.reg_write(r.UC_X86_REG_AX, 0x1000 + (cid - wp.PICK_FIRST) * 128)
                        return
                    if number == 0x62:
                        cid, state = struct.unpack("<IH", cpu.mem_read(sp + 8, 6))
                        operations.append((cid - wp.PICK_FIRST, state))
                        return
                    if number == 0x63:
                        paints.append(struct.unpack("<HHHIH", cpu.mem_read(sp + 4, 12)))
                        return
                    self.assertEqual(number, 0x33)
                    cpu.reg_write(r.UC_X86_REG_CX, 75 + 34)
                    cpu.reg_write(r.UC_X86_REG_DX, 32)
                mu.hook_add(UC_HOOK_INTR, pointer)
                mu.mem_write(base + sym["lv_mode"], b"\1")
                mu.mem_write(base + sym["lv_op_call"], struct.pack("<HH", 0x300, SS))
                mu.mem_write(SS * 16 + 0x300 - 0x142, struct.pack("<HH", 0x500, SS))
                mu.mem_write(SS * 16 + 0x500, bytes([0xcd, 0x63, 0xcb]))
                mu.mem_write(SS * 16 + 0x25c, struct.pack("<HH", 40, 7))
                mu.mem_write(SS * 16 + 0x327, struct.pack("<HH", 0x400, SS))
                mu.mem_write(SS * 16 + 0x400, bytes([0xcd, 0x61, 0xcb]))
                mu.mem_write(SS * 16 + 0x300, bytes([0xcd, 0x62, 0xcb]))
                for n in range(22):
                    mu.mem_write(SS * 16 + 0x1068 + 128 * n, struct.pack("<I", 100 + n))
                mu.mem_write(SS * 16 + 0x264, struct.pack("<II", wp.PICK_FIRST + 1, 101))
                mu.mem_write(SS * 16 + 0x908, struct.pack("<H", wp.PICK_FIRST + 1))
                choices = [2, 11, 12, 13, 14, 15, 20, 21]
                mu.mem_write(base + sym["lv_avail"], struct.pack("<I", sum(1 << k for k in choices)))
                while len(choices) > 1:
                    operations.clear()
                    run("pk_init" if len(choices) == 8 else "pk_ops")
                    self.assertEqual(operations, [(i, int(i >= len(choices))) for i in range(22)])
                    self.assertEqual(run("pk_icon"), 100 + choices[1])
                    self.assertEqual(paints.pop(), (40, 7, 0, 101, 3))
                    run("pk_hover", sym["pk_hover.slot"])
                    self.assertEqual(mu.mem_read(base + sym["lv_hovered"], 1)[0], choices[1])
                    picked = run("pk_click" if rav else "probe_pk_click", sym["wp_take" if rav else "pk_take"])
                    self.assertEqual(picked, choices.pop(1))
                # The name under the slots goes to the game's line routine where it stands: the routine rubs the last
                # name out by drawing it again from its address, so each kind's must keep its own (2026-12-24).
                mu.mem_write(base + sym["tail_seg"], struct.pack("<H", TSR + sym["TAIL_PARAS"]))
                shown = {}
                for kind in (2, 11, 20):
                    run("pk_hover.slot", sym["pk_hover.draw"], kind)
                    sp = SS * 16 + mu.reg_read(r.UC_X86_REG_SP)
                    shown[kind] = struct.unpack("<HH", mu.mem_read(sp + 4, 4))
                self.assertEqual(len(set(shown.values())), 3)
                for kind, (offset, segment) in shown.items():
                    name = bytes(mu.mem_read(segment * 16 + offset, 20)).split(b"\0")[0].decode()
                    self.assertEqual(name.upper(), specialize.KINDS[kind].upper())
                run("pk_pack")
                self.assertEqual(run("pk_icon"), 101)  # disabled frame belongs to the physical position
                self.assertFalse(paints)
