"""DSCLOG2's room (dos/dsclog2.asm, THE IMAGE'S PARTS): everything its handlers reach through CS, the
segment (the header and the code that stays, to IMAGE_END), has to fit 64 KB; the tables and buffers
kept outside it are the tail's (a section of its own, TAIL_PARAS paragraphs into the image, reached
through TAIL_FS), and the install is a third part (INSTALL_PARAS on, where the EXE header's CS:IP
starts it), not kept. These tests keep a margin in the segment, so that a port that would fill it fails
here first, with the way out named, rather than as a build that wraps past FFFFh (nasm's "word data
exceeds bounds") and a helper that hooks garbage; and they check that no code reads a part's labels
through the wrong segment."""

import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
ASM = os.path.join(DOS, "dsclog2.asm")
SEGMENT = 0x10000
MARGIN = 2048           # the room the segment must keep free (bytes): more code goes to the tail first
LABEL = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)(?::|\s+(?:db|dw|dd|times|resb)\b)")


def _sections(listing):
    """{section: {label: offset}} from nasm's map (labels with no dot: not the local ones)."""
    out = {}
    for block in listing.split("---- Section ")[1:]:
        name = block.split()[0]
        for line in block.splitlines()[1:]:
            parts = line.split()
            if len(parts) == 3 and all(c in "0123456789ABCDEF" for c in parts[1]) and "." not in parts[2]:
                out.setdefault(name, {})[parts[2]] = int(parts[1], 16)
    return out


@unittest.skipUnless(shutil.which("nasm"), "needs nasm")
class RoomTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            src, out, mp = (os.path.join(tmp, n) for n in ("m.asm", "m.exe", "m.map"))
            with open(ASM) as f:
                cls.source = f.read()
            with open(src, "w") as f:
                f.write(f"[map symbols {mp}]\n" + cls.source)
            run = subprocess.run(["nasm", "-f", "bin", "-I", DOS + "/", "-o", out, src],
                                 capture_output=True, text=True)
            cls.errors = run.stderr
            if run.returncode:
                raise AssertionError(run.stderr)
            with open(out, "rb") as f:
                cls.exe = f.read()
            with open(mp) as f:
                listing = f.read()
        cls.sections = _sections(listing)
        cls.equs = {}
        for line in listing.split("No Section")[1].split("---- Section")[0].splitlines():
            parts = line.split()
            if len(parts) == 2 and all(c in "0123456789ABCDEF" for c in parts[0]):
                cls.equs[parts[1]] = int(parts[0], 16)

    def test_summon_figure(self):
        """Only the Fist skips the switch. All three reach the Sword level check with DI = 88."""
        from test_far_init import ASMS, Machine, STACK_SEG, TSR, Uc
        if Uc is None:
            self.skipTest("needs unicorn")
        from dsloader import ravager
        m = Machine(ASMS["DSCLOG2"])
        base = TSR * 16
        m.mu.mem_write(base + self.sections["image"]["rules"], bytes([self.equs["RULE_NEW_SPELLS"]]))
        for spell, obj, resume, mode in ((92, ravager.FIST_OBJECT, 0x86887 - 0x86720, 2),
                                         (88, 0, 0, 0), (self.equs["HS_LAERAL"], 0, 0, 1)):
            with self.subTest(spell=spell):
                m.set(CS=TSR, SS=STACK_SEG, SP=0x100, BP=0x200, SI=0, DI=0, DS=0x8000)
                m.mu.mem_write(STACK_SEG * 16 + 0x206, struct.pack("<H", spell))
                m.mu.mem_write(STACK_SEG * 16 + 0x100, struct.pack("<HHH", 0x100, STACK_SEG, 2))
                target = STACK_SEG * 16 + 0x100 + resume
                m.mu.emu_start(base + self.sections["image"]["hs_summon_s"], target, count=80)
                self.assertEqual((m.reg("DI"), m.reg("SI"), m.reg("CS"), m.reg("IP")),
                                 (88, obj, STACK_SEG, 0x100 + resume))
                tail = base + self.equs["TAIL_PARAS"] * 16
                self.assertEqual(m.mu.mem_read(tail + self.sections["tail"]["hs_blade_now"], 1)[0], mode)

    def test_no_warnings(self):
        """nasm says nothing: a word past FFFFh ("word data exceeds bounds") is the segment overflowing,
        a label's offset wrapped, the helper broken in the game."""
        self.assertEqual(self.errors.strip(), "", "nasm's warnings (the segment full? THE IMAGE'S PARTS)")

    def test_the_segment_keeps_its_margin(self):
        """The segment (the header to IMAGE_END, all reached through CS) leaves MARGIN of its 64 KB free;
        when a port takes it, move its tables and buffers to the tail (section tail; read through
        TAIL_FS), as the AD&D tables, the item names and the labels' slots are."""
        used = self.sections["image"]["image_end"]
        self.assertLessEqual(used, SEGMENT - MARGIN,
                             f"DSCLOG2's segment is {used} bytes, {SEGMENT - used} free: under {MARGIN}. "
                             "Move tables or buffers to its tail (THE IMAGE'S PARTS in dsclog2.asm)")

    def test_upper_memory_keeps_its_margin(self):
        """What stays in upper memory leaves DSCLOG's margin of the room the Loader gives."""
        from test_dsclog_room import UMB_MARGIN
        self.assertLessEqual(self.equs["UMB_KEPT"], self.equs["UMB_ROOM"] - UMB_MARGIN)

    def test_the_page_gives_this_builds_room(self):
        """DEVELOPMENT-INTERNALS.md's "Now" (DSCLOG2's segment, tail and install) is this build's, as
        test_dsclog_room keeps DSCLOG's limits there: the page is where a port reads its room, and a helper
        changed in one pull request while another rewrote the page left it with the build before's."""
        from test_dsclog_room import page_text
        end = self.sections["image"]["image_end"]
        need, kept, plain, room = (self.equs[name] for name in ("UMB_NEED", "UMB_KEPT", "UMB_PLAIN", "UMB_ROOM"))
        now = (f"`IMAGE_END` {end:,}, so {SEGMENT - end:,} bytes of the segment free, {SEGMENT - MARGIN - end:,} past "
               f"`MARGIN`; `UMB_NEED` {need:,} paragraphs of the {plain:,} (`UMB_PLAIN`) and `UMB_KEPT` {kept:,} of the {room:,}")
        used = self.sections["tailz"]["tail_end"]
        tail = f"the tail {used:,} bytes of its own {SEGMENT:,}, so {SEGMENT - used:,} free"
        left = f"`UMB_NEED`: {plain - need:,} paragraphs, {(plain - need) * 16:,} bytes, for both together"
        for figures in (now, tail, left):
            if figures not in page_text():
                self.fail(f"DEVELOPMENT-INTERNALS.md gives another build's figures. Its \"Now\" should say: {figures}")

    def test_the_tail_and_the_install_fit_their_segments(self):
        for part, end in (("tailz", "tail_end"), ("install", "install_end")):
            self.assertLessEqual(self.sections[part][end], SEGMENT, part)

    def test_the_tests_return_spot_misses_the_tail_tables(self):
        """The emulator tests return to a HLT they put at the helper's CS:FFF0 (to FFFFh), which the
        image doesn't reach while the segment and the tail together are shorter. Past that it lands in
        the tail: in its buffers (section tailz, zeros the Loader fills) it does no harm, in its tables
        (section tail: the sites', the AD&D slots and XP, from TAIL_TABLES on: ITEM_NAMES, a buffer, comes first
        in the tail for this) it would change what the tests read. When this fails, the segment is smaller than
        ITEM_NAMES leaves room for, or near full: move code out, or the tests' spot elsewhere."""
        tail = self.equs["TAIL_PARAS"] * 16
        tables = (tail + self.sections["tail"]["tail_tables"], tail + self.sections["tail"]["tail_mid"])
        self.assertFalse(tables[0] < 0x10000 and tables[1] > 0xFFF0, [hex(a) for a in tables])

    def test_the_parts_are_where_the_paragraphs_say(self):
        """The tail at TAIL_PARAS x 16 in the image (its signature first; the header's +1836 the same),
        the install at INSTALL_PARAS x 16, where the EXE header starts it (CS:IP), the stack past it."""
        exe, equs = self.exe, self.equs
        image = exe[32:]
        tail, install = equs["TAIL_PARAS"] * 16, equs["INSTALL_PARAS"] * 16
        self.assertEqual(tail, self.sections["image"]["image_end"])
        self.assertEqual(image[tail:tail + 12], b"DSCLOG2 TAIL")
        hdr = image.find(b"DSCLOGR1")
        self.assertEqual(hdr, 0)
        self.assertEqual(struct.unpack_from("<H", image, hdr + 1836)[0], equs["TAIL_PARAS"])
        self.assertEqual(install, tail + self.sections["tailz"]["tail_end"])
        ip, cs = struct.unpack_from("<HH", exe, 0x14)
        self.assertEqual((cs, ip), (equs["INSTALL_PARAS"], self.sections["install"]["install"]))
        self.assertEqual(len(image), install + self.sections["install"]["install_end"])
        self.assertEqual(struct.unpack_from("<H", exe, 0x0E)[0] * 16, len(image))  # (SS: just past it)

    def test_no_retf_leaves_interrupts_off(self):
        """INT turns interrupts off and RETF 2 (a handler keeping its own flags for the game's jump) doesn't
        turn them on again: with them off the game hears no key, click or tick until something else does. A
        handler that ends so has STI, or IF_FRAME (DSCLOG2's KP_IF_FRAME), or hands the work to the tail (TAIL_GO), whose
        routine does (AMMO_OKAY had none: a shot at a shopkeeper in Tyr stopped the game, 2026-12-21)."""
        for name in ("dsclog.asm", "dsclog2.asm"):
            with open(os.path.join(DOS, name), encoding="utf-8") as f:
                lines = [line.split(";")[0] for line in f]
            handler, ends, found = 0, 0, []
            for i, line in enumerate(lines):
                if re.match(r"[A-Za-z_]\w*:", line):
                    handler = i
                if re.search(r"\bretf 2\b", line):
                    ends += 1
                    if not re.search(r"(\bsti|if_frame|\btail_go)\b", "\n".join(lines[handler:i])):
                        found.append(f"{name} line {i + 1}: {lines[handler].strip()}")
            self.assertGreater(ends, 10)
            self.assertEqual(found, [])

    def test_no_label_read_through_the_wrong_segment(self):
        """The segment's code never names a tail or install label after "cs:" (the tail's are read
        through TAIL_FS, the install's are gone once it stays), and the install's code never names one
        of the segment's after "cs:" (its CS is its own: DS is the segment there). A port written
        before a table moved fails here, not in the game. The tail's code never names one of the segment's
        after "cs:" either, nor uses TH_FAR (its "cs:th_call"): there CS is the tail's, and the word goes into
        the tail's own code (2026-12-07: RP_KNOWS_T, at a rest, wrote over KIT_OPEN_AT_T's call; TH_FAR_GS)."""
        image, install = set(self.sections["image"]), set(self.sections["install"])
        tail = set(self.sections["tail"]) | set(self.sections["tailz"])
        wrong = {"image": tail | install, "tail": image, "tailz": image, "install": image | tail}
        section, found = "image", []
        for number, line in enumerate(self.source.splitlines(), 1):
            code = line.split(";")[0]
            m = re.match(r"\s*section\s+(\w+)", code)
            if m:
                section = m.group(1)
                continue
            if section in ("tail", "tailz") and re.match(r"\s*th_far\s", code):
                found.append(f"line {number} ({section}): {line.strip()}")
            for operand in re.findall(r"\[\s*cs\s*:([^\]]*)\]", code):
                names = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", operand)) & wrong.get(section, set())
                if names:
                    found.append(f"line {number} ({section}): {line.strip()}")
        self.assertEqual(found, [])

    def test_no_jump_or_call_into_another_part(self):
        """A near jump or call names a label of its own part: one of the segment's code to a tail label
        assembles the tail's offset into the segment, and the game runs whatever is there (2026-11-29: the
        Wanderer's WANDER_DMG, in the segment, ended "jmp ms_flags", the tail's, and DOSBox died at Wake of
        the Ravager's first talk). The way across is TAIL_SITE, TAIL_CALL or SEG_CALL (TAIL CODE)."""
        parts = {}
        for name, labels in self.sections.items():
            for label in labels:
                parts.setdefault(label, "tail" if name in ("tail", "tailz") else name)
        section, found = "image", []
        for number, line in enumerate(self.source.splitlines(), 1):
            code = line.split(";")[0]
            m = re.match(r"\s*section\s+(\w+)", code)
            if m:
                section = "tail" if m.group(1) in ("tail", "tailz") else m.group(1)
                continue
            m = re.match(r"(?:[A-Za-z_.][A-Za-z0-9_]*:)?\s*(?:jmp|call|j[a-z]{1,4}|loop[a-z]*)\s+"
                         r"(?:near\s+|short\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*$", code)
            if m and parts.get(m.group(1), section) != section:
                found.append(f"line {number} ({section}): {line.strip()}")
        self.assertEqual(found, [])


@unittest.skipUnless(shutil.which("nasm"), "needs nasm")
class InstallTests(unittest.TestCase):
    """The install, run as DOS starts the EXE, keeps the PSP, the segment and the tail (31h's DX), and
    sets the header's +1834 to the tail's segment for the Loader."""

    def test_tail_segment_and_what_stays(self):
        try:
            from test_far_init import ASMS, Machine, TSR, Uc
        except ImportError:
            self.skipTest("needs unicorn")
        if Uc is None:
            self.skipTest("needs unicorn")
        m = Machine(ASMS["DSCLOG2"], hma="given")
        self.assertEqual(m.install(), (0x31, 0))
        self.assertEqual(m.reg("DX"), 0x10 + m.sym["INSTALL_PARAS"])  # (the install's paragraph: all before it)
        tail_seg = struct.unpack("<H", m.mu.mem_read(TSR * 16 + 1834, 2))[0]
        self.assertEqual(tail_seg, TSR + m.sym["TAIL_PARAS"])
        self.assertEqual(bytes(m.mu.mem_read(tail_seg * 16, 12)), b"DSCLOG2 TAIL")


if __name__ == "__main__":
    unittest.main()
