"""The cahulaks' rule (game.RULE_CAHULAKS; DSCLOG's CAHULAKS): its three sites run in Unicorn at the
game's bytes (CAH_TWO, CAH_SWING, CAH_HIT), the off head's attack (CAH_MORE in OFF_HAND_HALVES), and
the Loader's list of the creatures too big to tangle (cahulaks.py)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import cahulaks, game, gamepatch, specialize  # noqa: E402

import test_dsclog as td  # noqa: E402
import test_group4 as tg  # noqa: E402
import test_dsclog_drawing as tdd  # noqa: E402

try:
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    r = None

GAME_DS, SS, CALLER, TSR, BP, IF = td.GAME_DS, td.SS, td.CALLER, td.TSR, td.BP, td.IF
CREATURES, SHEETS = tg.CREATURES, tg.SHEETS
CAH = 21                    # the cahulaks' item type
ITEMS = 0xC000              # (the items here: group 4's sheets are where RingTests' items are)
RULE = 8192                 # RULES_HI's RULE_HI_CAHULAKS


def load_tests(loader, tests, pattern):  # (only this file's: not group 4's, inherited, again)
    suite = loader.loadTestsFromTestCase(LoaderTests)
    suite.addTests(CahulaksTests(name) for name in sorted(vars(CahulaksTests)) if name.startswith("test_"))
    return suite


class LoaderTests(unittest.TestCase):
    def test_rule(self):
        self.assertEqual(game.RULE_CAHULAKS >> 16, RULE)
        self.assertIn(("cahulaks", game.RULE_CAHULAKS), game.RULE_SETTINGS_GONE)  # (always on: game.RULES_ALWAYS)

    def test_big_table(self):
        """A bit for each combatant that can't be tangled: too big by sizes.py (by race and name: the
        monster Guard, not a human one), shapeless, or kept from it; a half-giant too."""
        names = ["Cermak", "Bulette", "Babau", "Tyrian Slime", "Wyvern", "Djinn", "Guard", "Guard", "Gerakis", "Xorn"]
        races = [1, 12, 14, 12, 13, 14, 12, 1, 5, 12]
        p = game.PARTY_SIZE  # (all past the party: a party member's name is never a monster's, #1141)

        class Gd:
            def combatants(self):
                return {c: n + p for c, n in {0: 0, 5: 1, 9: 2, 300: 3, 519: 4, 520: 5, 30: 6, 31: 7, 1: 8, 40: 9}.items()}
            def creature_name(self, creature):
                return names[creature - p]
            def sheet(self, creature):
                return bytes(0x18) + bytes([races[creature - p]]) + bytes(0x2E)
        table = cahulaks.big_table(Gd())
        self.assertEqual(len(table), cahulaks.BIG_BYTES)
        bits = {n for n in range(cahulaks.MAP_COUNT) if table[n // 8] >> (n % 8) & 1}
        self.assertEqual(bits, {5, 300, 519, 30, 1, 40})  # (520: past the map things)
        self.assertTrue(cahulaks.UNTANGLED.isdisjoint(cahulaks.SHAPELESS))

    def test_a_party_member_named_as_a_monster(self):
        """#1141: a human party member named Shadow (creature 0) gets no bit; the monster Shadow does."""
        class Gd:
            def combatants(self):
                return {20: 0, 21: game.PARTY_SIZE}
            def creature_name(self, creature):
                return "Shadow"
            def sheet(self, creature):
                return bytes(0x18) + bytes([1 if creature == 0 else 9]) + bytes(0x2E)
        for table in (cahulaks.big_table(Gd()), cahulaks.untangled_table(Gd())):
            bits = {n for n in range(cahulaks.MAP_COUNT) if table[n // 8] >> (n % 8) & 1}
            self.assertEqual(bits, {21})

    def test_shadows_shapeless(self):
        """The Shadow and the greater shadows, the same kind of being, have nothing to tangle."""
        for name in ("Shadow", "Shadow Guard", "Shadow King", "Shadow Prince", "Shadow Worker", "Cragg",
                     "Tanelyv", "Tristram", "Tynan"):
            self.assertEqual(cahulaks.why_not(name, 9), "nothing to tangle", name)

    @unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "DSUN_OBJECTS (the game's SEGOBJEX.GFF) not given")
    def test_shadow_kinds_in_data(self):
        """Every creature of the shadows' kinds (monsters.SHADOW_KIND, GREATER_SHADOW_KIND) with a figure
        in the creatures' table is shapeless."""
        from dsloader import doccreatures, gff, monsters
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        shown = {c.obj for c in doccreatures.creatures(chunks)}
        found = set()
        for (kind, obj), data in chunks.items():
            if kind != "RDFF" or obj not in shown:
                continue
            if struct.unpack_from("<H", data, monsters.RDFF_CREATURE + monsters.CREATURE_KIND)[0] in (
                    monsters.SHADOW_KIND, monsters.GREATER_SHADOW_KIND):
                at = monsters.RDFF_CREATURE + game.CREATURE_NAME
                found.add(data[at:at + 16].split(b"\0", 1)[0].decode("cp437").strip())
        self.assertGreater(len(found), 5)
        self.assertEqual(found - cahulaks.SHAPELESS, set())


@unittest.skipIf(td.Uc is None, "unicorn not installed")
class CahulaksTests(tg.SiteTests):
    def setUp(self):
        super().setUp()
        _, self.sym = tdd.build()
        self.mu.mem_write(GAME_DS * 16 + 0x165D, struct.pack("<HH", 0, ITEMS))

    def item(self, number, kind):
        self.mu.mem_write(ITEMS * 16 + number * 0x15 + 0x0A, struct.pack("<H", kind))

    def word(self, name, value=None):
        at = TSR * 16 + self.sym[name]
        if value is not None:
            self.mu.mem_write(at, struct.pack("<h", value))
        return struct.unpack("<h", self.mu.mem_read(at, 2))[0]

    def frame(self, **words):
        """[BP+X] words (x as a key: 'p6', 'm8' for +6, -8...)."""
        for key, value in words.items():
            off = int(key[1:], 16) * (1 if key[0] == "p" else -1)
            self.mu.mem_write(SS * 16 + BP + off, struct.pack("<h", value))

    def where(self, name, stops, **regs):
        """PATCH NAME's bytes at a place of their own, HLTs after them and at each of STOPS (offsets on
        from after the site's number): which it stopped at."""
        p = tg.patch(name)
        mu = self.mu
        self.at += 0x100
        start = CALLER * 16 + self.at
        mu.mem_write(start, p.replacement + b"\xf4")
        for stop in stops:
            mu.mem_write(start + 3 + stop, b"\xf4")
        for reg, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2, **regs).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(start, 0, count=200000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BP)), (0x800, BP))
        at = mu.reg_read(r.UC_X86_REG_IP) - self.at - 1
        return "end" if at == len(p.replacement) else at - 3

    def test_patches(self):
        for name, offset, original, site in (
                ("cahulaks_two", 0x59627, "837e06017e11", gamepatch.CAH_TWO_SITE),
                ("cahulaks_swing", 0x589B6, "c746fc0000", gamepatch.CAH_SWING_SITE),
                ("cahulaks_hit", 0x58B54, "c646eb00", gamepatch.CAH_HIT_SITE)):
            p = tg.patch(name)
            self.assertEqual((p.offset, p.original.hex()), (offset, original))
            self.assertEqual(p.replacement[:3], bytes((0xCD, 0x98, site)))
            self.assertEqual(len(p.replacement), len(p.original))
        self.assertEqual(gamepatch.CAH_HIT_SITE, gamepatch.NS_IMAGE + 105)

    def test_two_weapons_ready(self):
        """CAH_TWO: on (the game's "two weapons ready") with two, else its "none" way (595ECh's
        jle, 5963Eh); one weapon, the cahulaks, on too (the rule always on: its bit clear the same)."""
        skip = 0x5963E - 0x5962A
        self.item(4, CAH)
        self.item(7, 81)
        for rules, ready, item, want in ((0, 2, 7, "end"), (0, 1, 7, skip), (0, 1, 4, "end"),
                                        (RULE, 1, 4, "end"), (RULE, 1, 7, skip), (RULE, 2, 7, "end"),
                                        (RULE, 1, 0x270F, skip)):
            self.rules_hi(rules)
            self.frame(p6=ready, pA=item)
            self.assertEqual(self.where("cahulaks_two", (skip,)), want, (rules, ready, item))

    def test_off_head_swing(self):
        """CAH_SWING: [BP-4] zeroed as the game's; the round's last swing ([BP-14h] = [BP-8] - 1, of 2
        or more) with the cahulaks in melee, by the attacker PROBE_TWO worked out (CAH_WHO), pays
        CAH_EXTRA more in [BP+0Ah], once (the rule's bit clear the same); any other swing, weapon or
        attacker as it was."""
        def swing(rules=RULE, index=1, swings=2, kind=CAH, reach=1, attacker=6, who=6, extra=2):
            self.rules_hi(rules)
            self.word("cah_who", who)
            self.word("cah_extra", extra)
            self.frame(m4=99, m14=index, m8=swings, p14=kind, p16=reach, p18=attacker, pA=12)
            self.assertEqual(self.where("cahulaks_swing", ()), "end")
            self.assertEqual(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP - 4, 2))[0], 0)
            return struct.unpack("<h", self.mu.mem_read(SS * 16 + BP + 0x0A, 2))[0]
        self.assertEqual(swing(), 14)
        self.assertEqual(self.word("cah_who"), -1)  # (once)
        self.assertEqual(swing(rules=0), 14)
        self.assertEqual(swing(extra=1, index=2, swings=3), 13)
        for change in (dict(index=0), dict(swings=1, index=0), dict(kind=81), dict(reach=2),
                       dict(attacker=7), dict(extra=0)):
            self.assertEqual(swing(**change), 12, change)

    def test_night_natural(self):
        """CAH_SWING's NIGHT_NATURAL: an attack with no weapon (the item [BP+12h] below 0: a thri-kreen's claws, a
        monster's own attacks, fists) has the night's to hit (daynight.night_to_hit) and magical darkness's
        (dark_to_hit) in [BP+0Ah], once a call: at its first swing ([BP-14h] = [BP-0Ah]). A weapon's has none here
        (PROBE_ATTACKS gives it)."""
        from dsloader import daynight, worldlights
        from test_nighttint import tail_labels
        tail, = struct.unpack("<H", self.mu.mem_read(self.hdr + 1834, 2))
        profile = lambda thing, value: self.mu.mem_write(
            tail * 16 + tail_labels(None)["world_profiles"] + 2 * thing, bytes((value,)))
        dark = daynight.DN_NIGHT | daynight.DN_DARK

        def swing(race, bits, item=-1, index=0, lit=0, mine=0):
            self.target(thing=21, creature=5, race=race)  # (the attacker's sheet, 5)
            self.target()  # (thing 20)
            self.mu.mem_write(self.hdr + 350, bytes((bits,)))
            profile(20, lit)
            profile(21, mine)
            self.frame(mA=0, m14=index, m8=4, p10=5, p12=item, p14=81, p16=1, p18=21, pA=15)
            self.assertEqual(self.where("cahulaks_swing", ()), "end")
            return struct.unpack("<h", self.mu.mem_read(SS * 16 + BP + 0x0A, 2))[0]
        try:
            for bits in (0, daynight.DN_NIGHT, dark, dark | daynight.DN_STARLIGHT):
                for race in range(1, 10):
                    with self.subTest(bits=bits, race=race):
                        night = daynight.night_to_hit(bytes(game.SHEET_RACE) + bytes((race,)), bits)
                        self.assertEqual(swing(race, bits), 15 - (night[1] if night else 0))
            star = dark | daynight.DN_STARLIGHT
            self.assertEqual(swing(8, star), 18)
            self.assertEqual(swing(8, star, index=1), 15)  # (a later swing: the first's is still in)
            self.assertEqual(swing(8, star, item=3), 15)
            self.assertEqual(swing(8, star, lit=worldlights.LIT), 15)
            self.assertEqual(swing(8, star, mine=worldlights.IN_DARK), 15 + daynight.DARK_BLIND)
            self.assertEqual(swing(8, 0, lit=worldlights.IN_DARK), 15 - daynight.DARK_BLIND)
        finally:
            self.mu.mem_write(self.hdr + 350, bytes(1))
            profile(20, 0)
            profile(21, 0)

    def target(self, thing=20, creature=9, hp=10, race=1, pp=12):
        self.combatant(thing, creature)
        self.mu.mem_write(GAME_DS * 16 + 0x494A, struct.pack("<H", thing))
        rec = CREATURES * 16 + creature * 0x3A
        self.mu.mem_write(rec, struct.pack("<h", hp))
        self.mu.mem_write(rec + 4, struct.pack("<H", creature))
        sheet = tg.SHEETS * 16 + creature * 0x47
        self.mu.mem_write(sheet + 0x18, bytes([race]))
        self.mu.mem_write(sheet + 0x39, bytes([pp]))

    def swept(self, thing):
        far, = struct.unpack("<H", self.mu.mem_read(self.hdr + 142, 2))
        byte = self.mu.mem_read(far * 16 + self.sym["FAR_SWEPT"] + thing // 8, 1)[0]
        return bool(byte >> (thing % 8) & 1)

    def big(self, thing, on=True):
        far, = struct.unpack("<H", self.mu.mem_read(self.hdr + 142, 2))
        at = far * 16 + self.sym["FAR_BIG"] + thing // 8
        byte = self.mu.mem_read(at, 1)[0]
        byte = byte | 1 << (thing % 8) if on else byte & ~(1 << (thing % 8))
        self.mu.mem_write(at, bytes([byte]))

    def hit(self, d20, rules=RULE, kind=CAH, reach=1, attacker=6):
        self.rules_hi(rules)
        self.mu.mem_write(GAME_DS * 16 + self.SEED, struct.pack("<I", self.seed_for((d20, 20))))
        self.frame(p14=kind, p16=reach, p18=attacker)
        self.mu.mem_write(SS * 16 + BP - 0x15, b"\x63")
        before = self.seq()
        self.assertEqual(self.where("cahulaks_hit", ()), "end")
        self.assertEqual(self.mu.mem_read(SS * 16 + BP - 0x15, 1)[0], 0)
        return self.seq() != before

    def test_tangle(self):
        """CAH_HIT: a hit with the cahulaks that did damage: the target saves against petrification (its
        sheet's +39h, a d20; a 20 saves), recorded (kind 14, 10: target, attacker, d20, needed), and a
        failure marks it SWEPT (its next turn lost); not a half-giant, one the Loader marks BIG, one the
        blow felled, nor an Enlarged one (large, as the size rule has it), nor another weapon or a
        missile; the rule's bit clear the same."""
        self.manual(False)
        self.target(pp=12)
        self.assertTrue(self.hit(11))
        self.assertEqual(self.entry(), (14, 10, 20, 6, 11, 12))
        self.assertTrue(self.swept(20))
        self.target(thing=21, pp=12)
        self.assertTrue(self.hit(12))
        self.assertFalse(self.swept(21))  # (12: saved)
        self.target(thing=22, pp=21)
        self.assertTrue(self.hit(20))
        self.assertFalse(self.swept(22))  # (a 20 saves, whatever is needed)
        self.target(thing=23, pp=12)
        self.assertTrue(self.hit(2, rules=0))
        self.assertTrue(self.swept(23))
        for thing, change, setup in ((24, dict(kind=81), {}), (25, dict(reach=2), {}),
                                     (26, {}, dict(race=game.RACE_HALF_GIANT)), (27, {}, dict(hp=0))):
            self.target(thing=thing, pp=12, **setup)
            self.assertFalse(self.hit(2, **change), (change, setup))
            self.assertFalse(self.swept(thing))
        self.target(thing=29, pp=12, creature=10)
        self.effects((29, 16))  # (Enlarged: large, as the size rule has it)
        self.assertFalse(self.hit(2))
        self.assertFalse(self.swept(29))
        self.effects()
        self.target(thing=28, pp=12)
        self.big(28)
        self.assertFalse(self.hit(2))
        self.assertFalse(self.swept(28))
        self.big(28, False)
        self.assertTrue(self.hit(2))
        self.assertTrue(self.swept(28))

    # ---- the gythka's piercing attack (DSCLOG's THE GYTHKA'S PIERCING ATTACK) ----

    def pierce(self, index=0, first=0, kind=game.GYTHKA_TYPE, reach=1, ac=5, need=12, item=0):
        self.frame(m4=99, m14=index, mA=first, m8=2, p14=kind, p16=reach, p12=item, p18=6, pC=ac, pA=need)
        self.assertEqual(self.where("cahulaks_swing", ()), "end")
        return tuple(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP + at, 2))[0] for at in (0x0A, 0x0C))

    def test_piercing_attack(self):
        """CAH_SWING's PIERCE_SWING: the round's first gythka swing in melee 4 worse to hit; CAH_HIT's PIERCE_HIT
        wounds the target it hits (recorded kind 14, 18: target, attacker, its wounds, its AC now); the call's
        next swing plain and at AC 1 worse, any attacker's after it too, never past AC 10; none for a later
        swing, another weapon, a missile or no item; cleared at a fight's first round."""
        self.manual(False)
        self.word("pc_used", 0)
        self.assertEqual(self.pierce(), (16, 5))
        self.target(thing=20, pp=3)
        self.assertTrue(self.hit(2, kind=game.GYTHKA_TYPE))
        self.assertEqual(self.entry(), (14, 18, 20, 6, 1, 6))
        self.assertEqual(self.pierce(index=1, need=16), (12, 6))       # (the -4 off, the wound on)
        self.assertEqual(self.pierce(index=0, first=0, kind=81), (12, 6))  # (another weapon: no -4, the wound)
        self.assertEqual(self.pierce(index=0, first=0, ac=9, kind=81), (12, 10))
        self.assertEqual(self.pierce(index=0, first=0, ac=10, kind=81), (12, 10))  # (no worse than 10)
        self.assertEqual(self.pierce(index=0), (16, 6))
        self.assertTrue(self.hit(2, kind=game.GYTHKA_TYPE))
        self.assertEqual(self.entry(), (14, 18, 20, 6, 2, 7))
        self.assertEqual(self.pierce(index=1, need=16, ac=6), (12, 7))  # (the call's AC: its 1 already in)
        before = self.seq()
        self.assertFalse(self.hit(2, kind=game.GYTHKA_TYPE))       # (no piercing swing before it: no wound)
        self.assertEqual(self.seq(), before)
        for change in (dict(index=1, first=1), dict(kind=81), dict(reach=2), dict(item=-1)):
            self.assertEqual(self.pierce(**change)[0], 12, change)
        self.word("pc_used", 0)                                     # (as a fight's first round leaves it)
        self.assertEqual(self.pierce(index=1, first=1, kind=81), (12, 5))

    # ---- the Wake of the Ravager weapons' traits (DSCLOG's TRIKAL AND THE TWO-HEADED WEAPONS) ----

    TRIKAL, LOTULIS, DOUBLE_SPEAR = game.TRIKAL_TYPE, game.LOTULIS_TYPE, game.DOUBLE_SPEAR_TYPE
    SHEET = 3  # (the attacker's sheet: [BP+10h])

    def specialist(self, *kinds):
        """The attacker's sheet: a 3rd-level gladiator specialized in KINDS (kind + 1 each)."""
        sheet = SHEETS * 16 + self.SHEET * 0x47
        self.mu.mem_write(sheet, bytes(0x47))
        self.mu.mem_write(sheet + 0x12, struct.pack("<H", 0x40))
        self.mu.mem_write(sheet + 0x14, game.packed_specs(kinds, 9, 3))
        self.mu.mem_write(sheet + 0x18, bytes((1,)))
        self.mu.mem_write(sheet + 0x21, bytes((game.GLADIATOR_CLASS, 0, 0, 3, 0, 0)))

    def test_trip(self):
        """CAH_HIT: a trikal specialist's hit that did damage trips the target as the cahulaks tangle
        it, but its save is against paralysis (the sheet's +37h): recorded (kind 14, 13: target,
        attacker, d20, needed), a failure SWEPT; not without the trikal spec, nor with another weapon."""
        self.manual(False)
        trikal = 1 + specialize.KINDS.index("trikal")
        self.specialist(trikal)
        self.frame(p10=self.SHEET, p12=0)
        for thing, pp, d20, tripped in ((20, 12, 11, True), (21, 12, 12, False), (22, 21, 20, False)):
            self.target(thing=thing, pp=3)
            self.mu.mem_write(tg.SHEETS * 16 + 9 * 0x47 + 0x37, bytes((pp,)))
            self.assertTrue(self.hit(d20, kind=self.TRIKAL))
            self.assertEqual(self.entry(), (14, 13, thing, 6, d20, pp))
            self.assertEqual(self.swept(thing), tripped, thing)
        self.specialist(1 + specialize.KINDS.index("lotulis"))  # (not the trikal's specialist)
        self.target(thing=23, pp=3)
        self.mu.mem_write(tg.SHEETS * 16 + 9 * 0x47 + 0x37, bytes((12,)))
        self.assertFalse(self.hit(2, kind=self.TRIKAL))
        self.assertFalse(self.swept(23))
        self.specialist(trikal)
        self.target(thing=24, pp=3)
        self.assertFalse(self.hit(2, kind=self.TRIKAL, reach=2))  # (a missile: none)
        self.assertFalse(self.swept(24))

    def foe(self, thing, creature, side, hp=8, status=1):
        self.combatant(thing, creature)
        rec = CREATURES * 16 + creature * 0x3A
        self.mu.mem_write(rec, struct.pack("<h", hp))
        self.mu.mem_write(rec + 0x1C, bytes((status, side)))

    def distance_stub(self, *near):
        """The game's distance routine (1A0A:2BA5h): 1 from the attacker to each of NEAR, else 4 (a
        table the stub reads: its code written once, as Unicorn keeps code it has run)."""
        seg = (GAME_DS - (0x4356 - 0x1A0A)) & 0xFFFF
        at = seg * 16 + 0x2BA5
        # push bp / mov bp,sp / push bx / mov bx,[bp+8] / movzx ax,byte [cs:bx+2BC5h] / pop bx / pop bp / retf
        self.mu.mem_write(at, bytes.fromhex("5589e5538b5e08") + bytes.fromhex("2e0fb687") + struct.pack("<H", 0x2BA5 + 0x20)
                          + bytes.fromhex("5b5dcb"))
        self.mu.mem_write(at + 0x20, bytes(1 if thing in near else 4 for thing in range(64)))

    def last_arrow(self, member, attacks, arrows, computer, made=0):
        """A shot of ATTACKS a round by MEMBER, MADE of them made, cut to ARROWS more (AMMO_CAP), and shot: whether the
        round goes on (AMMO_TURN, its jl), and whether the target, Okay, answers so (AMMO_OKAY, its jbe)."""
        self.mu.mem_write(CREATURES * 16 + member * 0x3A + 0x21, bytes((0x20 if computer else 0xDF,)))
        self.mu.mem_write(CREATURES * 16 + 30 * 0x3A + 0x1C, bytes((1,)))
        self.frame(pE=member, m8=attacks, mA=made)
        self.where("ammo_cap", (), edx=arrows)
        self.assertEqual(self.mu.reg_read(r.UC_X86_REG_DX), arrows)
        last = min(attacks, made + arrows)
        self.assertEqual(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP - 8, 2))[0], last)
        self.where("ammo_turn", (), eax=last)
        flags = self.mu.reg_read(r.UC_X86_REG_EFLAGS)
        self.frame(mE=member)
        self.where("ammo_okay_1", (2,), es=CREATURES, ebx=30 * 0x3A)  # (stopped at its jump)
        return bool(flags & 0x80) != bool(flags & 0x800), bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x41)

    def test_a_computers_empty_bow_ends_its_turn(self):
        """AMMO_TURN: the computer shot an empty bow for ever, its turn kept (Draj's balance plays, 2026-12-22)."""
        self.word("sf_target", -1)
        for member in (0, 3):
            self.assertEqual(self.last_arrow(member, 2, 0, True), (False, True))
            self.assertEqual(self.last_arrow(member, 2, 1, True), (False, True))
            # two of three shot, an arrow left: the game's cut was the arrows left, so the third was never made
            # (the judge's fight stood still, 2026-12-26; #1686)
            for attacks, arrows, made in ((3, 1, 2), (2, 1, 1), (4, 2, 2), (4, 1, 2), (2, 0, 1)):
                self.assertEqual(self.last_arrow(member, attacks, arrows, True, made), (False, True))
                short = made + arrows < attacks  # (a person's turn stays with shots due and no arrow)
                self.assertEqual(self.last_arrow(member, attacks, arrows, False, made), (short, not short))
            self.assertEqual(self.last_arrow(member, 2, 0, False), (True, False))  # (a person's turn stays)
        self.assertEqual(self.last_arrow(5, 2, 0, False), (False, True))  # (a monster: the game's way)

    skill = specialize.SPECIAL

    def tail(self, name, data=None, size=1, at=0):
        """The tail's variable NAME + AT: written with DATA, else SIZE bytes read."""
        from test_nighttint import tail_labels
        seg, = struct.unpack("<H", self.mu.mem_read(self.hdr + 1834, 2))
        place = seg * 16 + tail_labels(None)[name] + at
        if data is None:
            return bytes(self.mu.mem_read(place, size))
        self.mu.mem_write(place, data)
        return data

    def stack(self, at, value=None):
        if value is None:
            return struct.unpack("<h", self.mu.mem_read(SS * 16 + BP + at, 2))[0]
        self.mu.mem_write(SS * 16 + BP + at, struct.pack("<h", value))
        return value

    def a_round(self, kind, attacks, hits=(), ac=5, item=0, next_target=None):
        """A round of ATTACKS with KIND as the game's attack routine makes it (58B54h on): a call ends on a hit, and the
        game calls again while swings are left, its numbers fresh. HITS the swings that hit; NEXT_TARGET the foe chosen
        after a hit. Each swing's (target, AC, damage of 5 left)."""
        out, made = [], 0
        while made < 20:
            first = made
            self.tail("prof_skill", bytes((self.skill,)))
            self.frame(m14=made, mA=first, m8=attacks, p14=kind, p16=1, p12=item, pE=6, p10=self.SHEET, pC=ac, pA=12, p18=6)
            self.stack(-0x12, 0)
            more = lambda: (self.where("aoo_swing", (), eax=made), self.mu.reg_read(r.UC_X86_REG_EFLAGS))[1] & 0x40 == 0
            hit = False
            while more() and not hit:
                self.assertEqual(self.where("cahulaks_swing", ()), "end")
                target, = struct.unpack("<H", self.mu.mem_read(GAME_DS * 16 + 0x494A, 2))
                self.stack(-4, 5)
                self.where("stab_roll", ())
                out.append((target, self.stack(0x0C), self.stack(-4)))
                hit = made in hits
                made += 1
                self.stack(-0x14, made)
            if made >= self.stack(-8):
                self.where("ammo_turn", (), eax=made)
                break
            if next_target is not None:
                self.mu.mem_write(GAME_DS * 16 + 0x494A, struct.pack("<H", next_target))
        return out

    def two_foes(self):
        """Combatant 20 the target and 2 a second foe beside, of AC 3; 30 a foe farther off, 1 a friend beside."""
        self.rules_hi(RULE)
        self.manual(False)
        self.word("aoo_one", 0)
        self.mu.mem_write(TSR * 16 + self.sym["ac_seen"] + 2, bytes((3,)))
        self.target(thing=20, creature=9)
        self.mu.mem_write(CREATURES * 16 + 9 * 0x3A + 0x1C, bytes((1, 1)))
        for thing, creature, side in ((1, 10, 0), (2, 11, 1), (30, 12, 1)):
            self.foe(thing, creature, side=side)
        self.distance_stub(1, 2, 20)
        self.specialist(1 + specialize.KINDS.index("lotulis"), 1 + specialize.KINDS.index("double spear"))
        self.tail("hd_dull", b"\xff" * 6)
        self.tail("hd_parry", bytes(6))
        self.tail("hd_seen", bytes(48))

    def test_extra_attack(self):
        """A double spear specialist: every ordinary attack at the first foe, then one more at the second, for 1 less,
        whichever swings hit; none against a lone foe, without the spec or as an attack of opportunity. The lotulis only
        turns its last one."""
        self.two_foes()
        for attacks in (1, 2, 3):
            for hits in ((), (attacks - 1,), (0,), range(5)):
                with self.subTest(attacks=attacks, hits=hits):
                    self.assertEqual(self.a_round(self.DOUBLE_SPEAR, attacks, hits), [(20, 5, 5)] * attacks + [(2, 3, 4)])
                    self.assertEqual(self.entry(), (14, 14, 2, 6, 20, 1))
                    self.assertEqual(self.word("sf_target"), -1)
        self.assertEqual(self.a_round(self.LOTULIS, 2), [(20, 5, 5), (2, 3, 5)])
        self.assertEqual(self.a_round(self.LOTULIS, 1), [(20, 5, 5)])
        self.assertEqual(self.a_round(self.TRIKAL, 2), [(20, 5, 5)] * 2)
        self.assertEqual(self.a_round(self.DOUBLE_SPEAR, 2, item=-1), [(20, 5, 5)] * 2)  # (fists: the type left over)
        self.skill = specialize.PLAIN
        self.assertEqual(self.a_round(self.DOUBLE_SPEAR, 2), [(20, 5, 5)] * 2)
        self.skill = specialize.SPECIAL
        self.distance_stub(1, 20)
        self.assertEqual(self.a_round(self.DOUBLE_SPEAR, 2, range(5)), [(20, 5, 5)] * 2)  # (alone)

    def test_extra_attack_after_a_kill(self):
        """The first foe falls to the last ordinary attack: the one more stays, at the foe chosen next, whose AC is the
        game's; with nobody left beside, none."""
        self.two_foes()
        fell = CREATURES * 16 + 9 * 0x3A
        real = self.where

        def where(name, *args, **regs):  # (the blow lands as its damage is rolled)
            got = real(name, *args, **regs)
            if name == "stab_roll" and self.stack(-0x14) == 1:
                self.mu.mem_write(fell, struct.pack("<h", 0))
            return got
        self.where = where
        self.assertEqual(self.a_round(self.DOUBLE_SPEAR, 2, (1,), next_target=2), [(20, 5, 5)] * 2 + [(2, 5, 4)])
        self.target(thing=20, creature=9)
        self.mu.mem_write(CREATURES * 16 + 9 * 0x3A + 0x1C, bytes((1, 1)))
        self.distance_stub(1, 20)
        self.assertEqual(self.a_round(self.DOUBLE_SPEAR, 2, (1,)), [(20, 5, 5)] * 2)

    def test_parry(self):
        """HD_PARRY: AC 1 better against each melee attack, once, a second foe's too; none against a missile."""
        self.two_foes()
        self.tail("hd_parry", struct.pack("<Q", 1 << 9 | 1 << 11)[:6])
        self.assertEqual(self.a_round(81, 3), [(20, 4, 5)] * 3)
        self.assertEqual(self.a_round(self.DOUBLE_SPEAR, 2), [(20, 4, 5)] * 2 + [(2, 2, 4)])
        self.frame(m14=0, mA=0, m8=1, p14=0, p16=5, p12=0, pE=6, p10=self.SHEET, pC=5, pA=12, p18=6)
        self.where("cahulaks_swing", ())
        self.assertEqual(self.stack(0x0C), 5)

    def test_twirl(self):
        """A double spear's first melee swing at a foe confuses it, once: recorded (14, 20: the foe, the wielder, the foe's
        creature, the round); not a dull one, nor with another weapon."""
        self.two_foes()
        self.tail("hd_dull", struct.pack("<Q", 1 << 11)[:6])
        self.tail("prof_round", bytes((3,)))
        self.a_round(81, 2)
        self.assertEqual(self.tail("hd_seen", size=48), bytes(48))
        seq = self.seq()
        self.a_round(self.DOUBLE_SPEAR, 1)
        self.assertEqual(self.seq(), seq + 2)  # (the twirl, the second foe)
        self.assertEqual(self.tail("hd_seen", size=48), bytes(9) + bytes((3,)) + bytes(38))
        self.a_round(self.DOUBLE_SPEAR, 1)
        self.assertEqual(self.seq(), seq + 3)
        self.tail("hd_seen", bytes(48))
        self.frame(m14=0, mA=0, m8=1, p14=self.DOUBLE_SPEAR, p16=1, p12=0, pE=6, p10=self.SHEET, pC=5, pA=12, p18=6)
        self.where("cahulaks_swing", ())
        self.assertEqual(self.entry(), (14, 20, 20, 6, 9, 3))

    def swing_at(self, kind, index=1, swings=2, ac=5):
        self.tail("prof_skill", bytes((self.skill,)))  # (PROF_ATTACKS_T's, as the attack is set up)
        self.frame(m4=99, m14=index, m8=swings, p14=kind, p16=1, p12=0, pE=6, p10=self.SHEET, pC=ac, pA=12, p18=6)
        self.assertEqual(self.where("cahulaks_swing", ()), "end")
        target, = struct.unpack("<H", self.mu.mem_read(GAME_DS * 16 + 0x494A, 2))
        ac, = struct.unpack("<h", self.mu.mem_read(SS * 16 + BP + 0x0C, 2))
        return target, ac

    def test_second_foe(self):
        """CAH_SWING: a lotulis or double spear specialist's last swing of two or more turns on a second
        foe: the first combatant, other than the target, on the target's side, standing and Okay, the
        game's distance 1 from the attacker; TARGET that foe and [BP+0Ch] its AC (THORNS_AC's: a party
        member's as last seen), recorded (kind 14, 14: foe, attacker, first target, 1 the double spear);
        AMMO_TURN's site puts both back. The double spear's swing at it does 1 less (STAB_ROLL: [BP-4],
        at least 1). Any other swing, weapon, spec or no foe beside: as it was."""
        self.rules_hi(RULE)
        self.manual(False)
        self.tail("prof_round", bytes(1))
        self.mu.mem_write(TSR * 16 + self.sym["ac_seen"] + 2, bytes((3,)))
        self.target(thing=20, creature=9)
        self.mu.mem_write(CREATURES * 16 + 9 * 0x3A + 0x1C, bytes((1, 1)))
        self.tail("prof_round", bytes(1))   # (no twirl: test_twirl's)
        self.foe(1, 10, side=0)              # (beside, but the attacker's own side)
        self.foe(2, 11, side=1)              # (beside, on the target's: the second foe)
        self.foe(30, 12, side=1)             # (on its side, not beside)
        self.distance_stub(1, 2, 20)
        lotulis, spear = 1 + specialize.KINDS.index("lotulis"), 1 + specialize.KINDS.index("double spear")
        self.specialist(lotulis, spear)
        self.assertEqual(self.swing_at(self.LOTULIS), (2, 3))
        self.assertEqual(self.entry(), (14, 14, 2, 6, 20, 0))
        self.assertEqual(self.word("sf_target"), 20)
        self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<h", 5))
        self.assertEqual(self.where("stab_roll", ()), "end")
        self.assertEqual(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP - 4, 2))[0], 5)  # (the lotulis: all of it)
        self.where("ammo_turn", (), eax=2)
        self.assertEqual(struct.unpack("<H", self.mu.mem_read(GAME_DS * 16 + 0x494A, 2))[0], 20)
        self.assertEqual(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP + 0x0C, 2))[0], 5)
        self.assertEqual(self.word("sf_target"), -1)
        # the double spear's one more: the same foe, and 1 less (at least 1)
        self.word("aoo_one", 0)
        self.tail("hd_base", struct.pack("<H", 2))
        self.assertEqual(self.swing_at(self.DOUBLE_SPEAR, index=1, swings=3), (20, 5))
        self.assertEqual(self.swing_at(self.DOUBLE_SPEAR, index=2, swings=3), (2, 3))
        self.assertEqual(self.entry(), (14, 14, 2, 6, 20, 1))
        for rolled, want in ((5, 4), (1, 1)):
            self.mu.mem_write(SS * 16 + BP - 4, struct.pack("<h", rolled))
            self.assertEqual(self.where("stab_roll", ()), "end")
            self.assertEqual(struct.unpack("<h", self.mu.mem_read(SS * 16 + BP - 4, 2))[0], want)
        self.where("ammo_turn", (), eax=3)
        self.assertEqual(struct.unpack("<H", self.mu.mem_read(GAME_DS * 16 + 0x494A, 2))[0], 20)
        # the metal lotulis (by its kind): as the lotulis
        self.assertEqual(self.swing_at(game.METAL_LOTULIS_TYPE), (2, 3))
        self.assertEqual(self.entry(), (14, 14, 2, 6, 20, 0))
        self.where("ammo_turn", (), eax=2)
        # none of these: the first target kept (a type past the kinds' table too)
        for change in (dict(index=0), dict(swings=1, index=0), dict(kind=81), dict(kind=self.TRIKAL),
                       dict(kind=game.METAL_TWOHAND_SWORD_TYPE), dict(kind=200)):
            self.assertEqual(self.swing_at(**dict(dict(kind=self.LOTULIS), **change)), (20, 5), change)
        self.skill = specialize.PLAIN
        self.assertEqual(self.swing_at(self.LOTULIS), (20, 5))  # (not its specialist)
        self.skill = specialize.SPECIAL
        self.distance_stub(1, 20)
        self.assertEqual(self.swing_at(self.LOTULIS), (20, 5))  # (no foe beside)
        self.foe(2, 11, side=1, status=2)
        self.distance_stub(1, 2, 20)
        self.assertEqual(self.swing_at(self.LOTULIS), (20, 5))  # (the one beside not Okay)

    def test_off_head_attacks(self):
        """CAH_MORE (OFF_HAND_HALVES's first): 2 more halves (one attack a round) for the cahulaks (the
        rule always on, its bit clear too); other weapons as they were (the two-weapon rule's bit clear)."""
        hdr = self.hdr
        self.mu.mem_write(hdr + 170, struct.pack("<H", 0))  # (RULES: two weapons off)
        self.item(4, CAH)
        self.item(7, 81)
        at = self.sym["off_hand_halves"]
        stub = TSR * 16 + 0xFFF0  # (a far stub in DSCLOG's segment: a near call to it, RETF)
        self.mu.mem_write(stub, bytes((0xE8,)) + struct.pack("<H", (at - (0xFFF0 + 3)) & 0xFFFF) + b"\xcb")
        for rules, item, halves, want in ((RULE, 4, 2, 4), (RULE, 4, 3, 5), (RULE, 7, 2, 2), (0, 4, 2, 4)):
            self.rules_hi(rules)
            self.at += 0x40
            start = CALLER * 16 + self.at
            self.mu.mem_write(start, bytes((0x9A,)) + struct.pack("<HH", 0xFFF0, TSR) + b"\xf4")
            for reg, value in dict(cs=CALLER, ds=GAME_DS, ss=SS, esp=0x800, ebp=BP, eflags=IF | 2,
                                   eax=halves, ebx=item).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
            self.mu.emu_start(start, 0, count=2000)
            self.assertEqual((self.reg("ax"), self.reg("bx")), (want, item), (rules, item, halves))


if __name__ == "__main__":
    unittest.main()
