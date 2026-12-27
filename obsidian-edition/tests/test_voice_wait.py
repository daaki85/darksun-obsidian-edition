"""Wake of the Ravager's waits for speech ("speech_wait", "voice_wait"): DSCLOG2's SPEECH_WAIT, run here without the game's
files. A click ends both. In a map scene's wait (VOICE_IP) the game's own arrow is on the screen, so the helper draws none."""
import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import ravager  # noqa: E402
from test_dsclog_room import DOS, build_map  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_INTR, UC_HOOK_MEM_WRITE, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

HELPER, GAME, STACK, DATA, BACK = 0x1000, 0x3000, 0x4000, 0x9000, 0x7000
CODE = 0x217F0  # (the file's place of the segment that both offsets below count from)


@unittest.skipUnless(Uc and shutil.which("nasm"), "needs unicorn and nasm")
class VoiceWaitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sections, cls.equs = build_map("dsclog2.asm")
        cls.at = sections["image"]
        with open(os.path.join(DOS, "DSCLOG2.EXE"), "rb") as f:
            data = f.read()
        cls.image = data[struct.unpack_from("<H", data, 8)[0] * 16:][:0x10000]

    def setUp(self):
        self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.mu.mem_map(0, 0x110000)
        self.mu.mem_write(HELPER * 16, self.image)
        self.stop = (DATA - self.equs["DGROUP"] + self.equs["SPEECH_SEG"]) * 16 + self.equs["SPEECH_STOP"]
        self.mu.mem_write(self.stop, b"\xcb")
        self.presses, self.drawn, self.asked = 0, [], []
        self.mu.hook_add(UC_HOOK_INTR, self.interrupt)
        self.mu.hook_add(UC_HOOK_MEM_WRITE, lambda _u, _k, at, *_: self.drawn.append(at), None, 0xA0000, 0xAFFFF)

    def interrupt(self, mu, number, _data):
        self.assertEqual(number, 0x33)
        ask = mu.reg_read(r.UC_X86_REG_AX) & 0xFFFF
        self.asked.append(ask)
        if ask == 5:   # (the presses since asked last)
            mu.reg_write(r.UC_X86_REG_BX, self.presses)
            self.presses = 0

    def step(self, back, playing=1):
        """One pass of a wait whose way back is BACK: (where it goes on, less BACK; the speech stopped)."""
        mu, stopped = self.mu, []
        hook = mu.hook_add(4, lambda *_: stopped.append(1), None, self.stop, self.stop)   # (4: UC_HOOK_CODE)
        mu.mem_write(STACK * 16 + 0x800, struct.pack("<HHH", back, GAME, 0x202))
        for reg, value in ((r.UC_X86_REG_SS, STACK), (r.UC_X86_REG_SP, 0x800), (r.UC_X86_REG_DS, DATA),
                           (r.UC_X86_REG_AX, playing), (r.UC_X86_REG_BP, 0x1234), (r.UC_X86_REG_CS, HELPER)):
            mu.reg_write(reg, value)
        ends = {GAME * 16 + back, GAME * 16 + back - self.equs["SW_BACK"]}
        done = mu.hook_add(4, lambda u, at, *_: u.emu_stop() if at in ends else None, None, GAME * 16, GAME * 16 + 0xFFFF)
        mu.emu_start(HELPER * 16 + self.at["speech_wait"], 0, count=200000)
        mu.hook_del(hook)
        mu.hook_del(done)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x806)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_BP), 0x1234)
        return mu.reg_read(r.UC_X86_REG_IP) - back, bool(stopped)

    def way_back(self, name):
        """Where the site of the patch NAME comes back to: past the INT and its number."""
        return next(p.offset for p in ravager.PATCHES if p.name == name) + 3

    def test_the_helper_knows_the_voices_wait(self):
        self.assertEqual(self.equs["VOICE_IP"], self.way_back("voice_wait") - CODE)

    def test_a_click_ends_a_voice_and_no_arrow_is_drawn(self):
        back, again = self.equs["VOICE_IP"], -self.equs["SW_BACK"]
        self.presses = 1   # (made before the voice: let go)
        self.assertEqual(self.step(back), (again, False))
        for _ in range(3):
            self.assertEqual(self.step(back), (again, False))
        self.presses = 1
        self.assertEqual(self.step(back), (0, True))
        self.assertEqual(self.drawn, [])
        self.assertEqual(set(self.asked), {5})   # (the driver's ranges and place left alone)

    def test_a_voice_that_ends_by_itself(self):
        back = self.equs["VOICE_IP"]
        self.step(back)
        self.assertEqual(self.step(back, playing=0), (0, False))
        self.presses = 1   # (a click on the text box after it isn't the next voice's)
        self.assertEqual(self.step(back), (-self.equs["SW_BACK"], False))

    def test_the_opening_keeps_its_arrow(self):
        back = 0x1000
        self.step(back)
        self.assertTrue(self.drawn)
        self.presses = 1
        self.assertEqual(self.step(back), (0, True))


if __name__ == "__main__":
    unittest.main()
