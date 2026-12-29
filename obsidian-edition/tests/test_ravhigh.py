"""The mod's 8th- and 9th-level wizard spells in Wake of the Ravager (dsloader.ravhigh): their numbers, records,
descriptions, icons, areas and the program's patches, held against DSCLOG2's tables. With DSUN_WOTR the copy is
made from the player's own files (never in the repository)."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gff, ravager, ravhigh, ravlog, ravspells, sequelicons  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")
DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")


def helper_source() -> str:
    with open(os.path.join(DOS, "dsclog2.asm")) as f:
        return f.read()


def table(src: str, name: str) -> list:
    """The numbers of DSCLOG2's db table NAME (its lines to the next label), NS_IN_LIST and SPEC_MORE's names
    left as text."""
    body = src.split("\n%s " % name, 1)[1].split("\n", 1)[0]
    rows = [body]
    rest = src.split("\n%s " % name, 1)[1].split("\n", 1)[1]
    for line in rest.split("\n"):
        if not line.lstrip().startswith("db "):
            break
        rows.append(line)
    return [v.strip() for row in rows for v in row.split(";")[0].replace("db", "").split(",") if v.strip()]


class TableTests(unittest.TestCase):
    def test_numbers(self):
        """Ten numbers past Whirlwind's and Restore Youth's, the levels the owner's picks have, and the dice log
        reading all of them (SPELLS_END)."""
        self.assertEqual(list(ravhigh.SPELLS), list(range(328, 338)))
        self.assertEqual(ravhigh.FIRST, ravspells.RESTORE_YOUTH + 1)
        self.assertEqual(sorted(ravhigh.LEVELS.values()), [6] + [8] * 6 + [9] * 3)
        self.assertEqual(ravlog.SPELLS_END, ravhigh.SPELLS_END)
        self.assertEqual((ravhigh.PRIESTS, ravhigh.SPELLS_END), (range(338, 342), 342))
        self.assertEqual(set(ravager.RAV_NEW_WIZARD_SPELLS), set(ravspells.SPELLS) | set(ravhigh.SPELLS))

    def test_helper_tables(self):
        """DSCLOG2's NEW SPELLS tables 18 long: the six, Whirlwind's and Restore Youth's places, then the ten,
        each its level and where its known bit is (the sheet's +47h top four, then the known list's 115-119; Mislead
        the sheet's +36h), the levels as they are: a preserver is offered every one."""
        src = helper_source()
        self.assertRegex(src, r"\nNS_COUNT +equ 18\b")
        levels = [int(v) for v in table(src, "ns_levels")]
        self.assertEqual(levels[8:], [ravhigh.LEVELS[s] for s in ravhigh.SPELLS])
        at = table(src, "ns_known_at")[8:]
        bits = [0x80 if v == "NS_MISLEAD_BIT" else int(v, 0) for v in table(src, "ns_known_bit")[8:]]
        for spell, where, bit in zip(ravhigh.SPELLS, at, bits):
            kind, value = ravhigh.KNOWN[spell]
            if kind == "sheet":
                self.assertEqual((where, bit), ("NS_HIGH_AT", value), spell)
            elif kind == "mislead":
                self.assertEqual((where, bit), ("NS_MISLEAD_AT", value), spell)
            else:
                self.assertEqual((where, bit), ("NS_IN_LIST", value), spell)
        self.assertEqual(sorted(v for k, v in ravhigh.KNOWN.values() if k == "list"), list(ravhigh.KNOWN_FREE))

    def test_areas(self):
        """HS_AREAS gives each area spell an area of its own, in a place no record names, keyed to it."""
        src = helper_source()
        rows = re.findall(r"\n        dw (0x[0-9A-F]+) \* 18, (0x[0-9A-F]+) \* 18, NS_FIRST \+ (\d+), (0x[0-9A-F]+|0)", src)
        got = {320 + int(n): (int(a, 16), int(b, 16)) for a, b, n, _ in rows}
        self.assertEqual(got, ravhigh.AREAS)
        self.assertEqual(len(set(place for _, place in ravhigh.AREAS.values())), len(ravhigh.AREAS))

    def test_record_from_templates(self):
        def rec(n):
            return bytes((n + i) & 0xFF for i in range(32)) + b"X".ljust(41, b"\0")
        chunks = {("DATA", n): rec(n) for n in range(320)}
        for spell, template in ravhigh.TEMPLATES.items():
            r = ravhigh.record(chunks, spell)
            self.assertEqual(len(r), ravager.SPELL_SIZE)
            self.assertEqual(r[32:64].split(b"\0")[0], ravhigh.NAMES[spell])
            self.assertEqual(r[64:73].split(b"\0")[0], ravhigh.SHORT_NAMES[spell])
            self.assertEqual(r[0x17], ravhigh.AREAS[spell][1] if spell in ravhigh.AREAS else rec(template)[0x17])
        tempest = ravhigh.record(chunks, ravhigh.TEMPEST)
        self.assertEqual((tempest[0x11:0x13], tempest[0x1C:0x1F]), (b"\0\xc0", bytes((0, 20 << 3 | 1, 10))))
        iron = ravhigh.record(chunks, ravhigh.IRON_BODY)
        self.assertEqual((iron[0x0C], iron[0x19]), (ravhigh.CASTER, ravspells.IRON_EFFECT))
        self.assertEqual(ravhigh.record(chunks, ravhigh.UNDEATH_WARD)[0x19], ravspells.WARD_EFFECT)

    def test_texts(self):
        got = ravhigh.texts()
        self.assertEqual(sorted(n for _, n in got), sorted([s + 1 for s in ravhigh.SPELLS] + [93, 103]))
        for (_, n), text in got.items():
            self.assertTrue(text.endswith(b"\r\n") and len(text) <= 184 + 2, n)  # (the USE box: Iron Body's 184 just fits)
        self.assertNotIn(b"foo.bat", b"".join(got.values()))

    def test_patches(self):
        """The spell limit's three compares (148h, 328: the game's last spell 327) made 342, and Laeral's two
        sites, each the routine DSCLOG2's site table names; the effect records name Iron Body and Immunity to
        Undeath."""
        src = helper_source()
        names = {p.name for p in ravager.PATCHES}
        sites = {ravhigh.HS_SUMMON: "hs_summon", ravhigh.HS_BLADE: "hs_blade", ravhigh.HS_LIMIT: "hs_limit"}
        for number, name in sites.items():
            self.assertRegex(src, r"\n        dw %s +; %d SITE_" % (name + ("" if number == ravhigh.HS_LIMIT else "_s"), number))
        for p in ravhigh.program_patches():
            self.assertIn(p.name, names)
            self.assertEqual(len(p.original), len(p.replacement), p.name)
            if p.name.startswith("high_limit"):
                self.assertEqual(p.original[-2:], b"\x48\x01")
                self.assertEqual(p.replacement[-2:], (342).to_bytes(2, "little"))
            else:
                self.assertEqual(p.replacement[:3], bytes((0xCD, ravager.VEC_SITE, {"hs_summon": 168, "hs_blade": 169, "hs_limit": 175, "hs_mislead": 168, "hs_lure": 168}[p.name])))
        self.assertRegex(src, r"\nhs_blade_name +db \"Laeral's Blade\", 0, 0")  # (16 bytes: a creature's name)
        effects = ravspells.effect_patch().replacement
        self.assertEqual(effects[4 * 31:4 * 31 + 10], b"Iron Body\0")
        self.assertEqual(effects[5 * 31:5 * 31 + 12], b"Undead Ward\0")
        for name, value in (("HS_IRON_EFFECT", 117), ("HS_WARD_EFFECT", 118), ("HS_LAERAL", "NS_FIRST + 12"),
                            ("HS_END", "NP_END"), ("HS_MISLEAD", "NS_FIRST + 17"),
                            ("NS_MISLEAD_AT", "0x36"), ("NS_MISLEAD_BIT", "0x80"), ("MISLEAD_EFFECT", 53)):
            self.assertRegex(src, r"\n%s +equ %s\b" % (name, re.escape(str(value))))


@unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
class GameFileTests(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb") as f:
            self.game = gff.read_gff(f.read())
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            self.exe = f.read()

    def test_free(self):
        """None of the ten is the game's; no record names the five areas the copy takes; the game's records 117
        and 118 of the effects are empty."""
        self.assertFalse(any(("DATA", n) in self.game for n in ravhigh.SPELLS))
        used = {self.game[("DATA", n)][0x17] for n in range(320)}
        self.assertFalse(used & {place for _, place in ravhigh.AREAS.values()})
        at = ravspells.EFFECT_RECORDS_FILE
        for effect in (ravspells.IRON_EFFECT, ravspells.WARD_EFFECT):
            self.assertEqual(self.exe[at + effect * 31:at + effect * 31 + 31], bytes(31))

    def test_program(self):
        for p in ravhigh.program_patches():
            self.assertEqual(self.exe[p.offset:p.offset + len(p.original)], p.original, p.name)

    def test_no_item_has_their_powers(self):
        """No item of the game's has a power of 149h to 152h (one of the ten + 1): with the spell limit
        raised, none would cast one."""
        import struct
        from dsloader import dataitems
        with open(os.path.join(WOTR, "OBJEX.GFF"), "rb") as f:
            objects = gff.read_gff(f.read())
        for (kind, number), chunk in objects.items():
            if kind != "RDFF":
                continue
            try:
                item = dataitems.records(chunk)[0][0].data
            except (IndexError, ValueError, struct.error):
                continue
            if len(item) >= 0x12:
                self.assertFalse(0x148 <= struct.unpack_from("<H", item, 0x10)[0] <= ravhigh.SPELLS_END, number)

    def test_area_spells_reach_an_area(self):
        """Sunburst and Volcanic Circle are aimed at a spot and reach the squares round it, as Fireball: with
        their templates' bytes each struck one creature (played 2026-12-28)."""
        chunks = ravhigh.chunks(self.game, [(1, (0, 0, 0))], [(0, 0, 0)] * 256)
        storm, swarm = chunks[("DATA", ravhigh.TEMPEST)], self.game[("DATA", ravhigh.METEOR_SWARM)]
        self.assertTrue(swarm[ravhigh.USE] & ravhigh.AIMED_AGAIN)  # (four meteors, each aimed; Tempest is one storm)
        self.assertEqual(storm[ravhigh.USE], ravhigh.AIMED_ONCE)
        self.assertEqual(storm[ravhigh.REACH], swarm[ravhigh.REACH])
        for spell in (ravhigh.SUNBURST, ravhigh.VOLCANIC_CIRCLE):
            record = chunks[("DATA", spell)]
            self.assertEqual(record[ravhigh.TARGET], ravhigh.AIMED)
            self.assertEqual(record[ravhigh.REACH:ravhigh.REACH + 1], ravhigh.FIREBALLS)

    def test_copy_has_them(self):
        chunks = ravhigh.chunks(self.game, [(1, (0, 0, 0))], [(0, 0, 0)] * 256)
        for spell in ravhigh.SPELLS:
            self.assertEqual(len(chunks[("DATA", spell)]), ravager.SPELL_SIZE)
            rows = sequelicons.decode(chunks[("ICON", 21000 + spell)])
            self.assertEqual((len(rows), len(rows[0])), (16, 16))

    def test_icons_drawn(self):
        """Each icon its own drawing (ART), in the sequel's icon colours: none the same as another's or as a
        game spell's, and every colour one the sequel's icons use."""
        from dsloader import art, wotrart
        palette = art.palette_colours(self.game[wotrart.PALETTE])
        stable = [(p, palette[p]) for p in ravspells._icon_colours(self.game)]
        drawn = {spell: ravhigh.drawn(spell, stable) for spell in ravhigh.SPELLS}
        self.assertEqual(len({str(rows) for rows in drawn.values()}), len(ravhigh.SPELLS))
        allowed = {p for p, _ in stable}
        game = {str(sequelicons.decode(self.game[("ICON", 21000 + n)])) for n in range(320)
                if ("ICON", 21000 + n) in self.game}
        for spell, rows in drawn.items():
            self.assertEqual((len(rows), {len(r) for r in rows}), (16, {16}))
            self.assertLessEqual({p for r in rows for p in r}, allowed, ravhigh.SPELLS[spell])
            self.assertNotIn(str(rows), game, ravhigh.SPELLS[spell])


if __name__ == "__main__":
    unittest.main()
