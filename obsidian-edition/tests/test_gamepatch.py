import os
import re
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, gamepatch, ravager

SL_EXE = os.environ.get("DSUN_EXE") or "/tmp/playtest/inst/DSUN.EXE"  # (the game's, from setup_game.sh)


def fake_dsun() -> bytearray:
    data = bytearray(gamepatch.GOG_SIZE)
    for p in gamepatch.PATCHES:
        data[p.offset:p.offset + len(p.original)] = p.original
    return data


class GamePatchTests(unittest.TestCase):
    def test_patches_replace_known_bytes_only(self):
        original = fake_dsun()
        patched = gamepatch.patched(bytes(original))
        self.assertEqual(len(patched), len(original))
        changed = [i for i in range(len(original)) if original[i] != patched[i]]
        self.assertTrue(all(any(p.offset <= i < p.offset + len(p.original) for p in gamepatch.PATCHES)
                            for i in changed))
        rand = gamepatch.PATCHES[0]
        self.assertEqual(patched[rand.offset:rand.offset + 2], bytes((0xCD, gamepatch.VEC_RAND)))
        for p in gamepatch.PATCHES:
            self.assertEqual(len(p.replacement), len(p.original))

    def test_vectors_distinct(self):
        """Each of DSCLOG's interrupt vectors used by one probe only (VEC_GHOST once took VEC_AC's
        62h, so every attack's AC went to the see-through figures' probe), none among 66h-77h (the
        game's drivers, the IRQs), and gamepatch's VEC_ names the same numbers as dsclog.asm's."""
        import re
        asm = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog.asm")
        with open(asm, encoding="utf-8") as f:
            found = re.findall(r"^(VEC_\w+)\s+equ\s+(0x[0-9A-Fa-f]+|\d+)", f.read(), re.M)
        vectors = {name: int(value, 0) for name, value in found}
        self.assertEqual(len(vectors), len(found))
        by_number = {}
        for name, number in vectors.items():
            by_number.setdefault(number, []).append(name)
        self.assertEqual({n: v for n, v in by_number.items() if len(v) > 1}, {})
        self.assertFalse([n for n, v in vectors.items() if 0x66 <= v <= 0x77])
        for name, number in vectors.items():
            if hasattr(gamepatch, name):
                self.assertEqual(getattr(gamepatch, name), number, name)

    def test_skipped_patches_keep_the_games_bytes(self):
        """A patch switched off (the Effects screen's click) is checked but left as the game's."""
        original = fake_dsun()
        patched = gamepatch.patched(bytes(original), frozenset(gamepatch.EFFECTS_KEPT))
        names = {p.name for p in gamepatch.PATCHES}
        self.assertTrue(set(gamepatch.EFFECTS_KEPT) <= names)
        for p in gamepatch.PATCHES:
            got = patched[p.offset:p.offset + len(p.original)]
            self.assertEqual(got, p.original if p.name in gamepatch.EFFECTS_KEPT else p.replacement, p.name)
        self.assertTrue(set(gamepatch.ROLL_STORE) <= names)  # (STORE and RECALL, switched the same way)

    def test_spell_slips_mended(self):
        """Absorb Disease's two ways on (the diseased and not) both reach the end of Strength's
        handler (794ACh) past its effect; Bless's filter pushes the y; the fire elementals' classes
        15 and 14; the fear spells' records flagged for Cloak of Bravery (100h of +11h)."""
        by = {p.name: p for p in gamepatch.PATCHES}
        self.assertEqual(0x79446 + 2 + by["absorb_no_strength"].replacement[1], 0x794AC)
        self.assertEqual(0x7946D + 2 + by["absorb_end"].replacement[1], 0x794AC)
        self.assertEqual(by["bless_from_cell"].replacement, bytes((0x9F,)))
        # A pile's two counts: the item, the field, then the number as a long (pushed last first)
        self.assertEqual(by["pile_laid"].replacement, bytes.fromhex("66ff760c6a5256"))
        self.assertEqual(by["pile_left"].replacement, bytes.fromhex("8b460e2b460c66506a52ff367853"))
        self.assertEqual(by["fire_elemental"].replacement, bytes((15, 14)))
        self.assertEqual(sorted(p.offset for p in gamepatch.PATCHES if p.name.startswith("brave_fear")),
                         [0x5400 + 0x3CB4 * 16 + 0x30 + n * 0x20 + 0x12 for n in (21, 43, 78, 132)])

    def test_party_and_monster_slips_mended(self):
        """The party's thief skill pick keeps the highest chance (a signed "jge" past it when the
        best so far is as high), and the random monster's count divides by the slot found's
        strength (+0 from SI, one past it, not +4: the next slot's, 0 after a ninth)."""
        by = {p.name: p for p in gamepatch.PATCHES}
        self.assertEqual(by["party_best"].replacement[0], 0x7D)
        self.assertEqual(by["shots_left"].replacement[-3:], bytes.fromhex("637d05"))  # can't only once all are made
        self.assertEqual(by["monster_count"].replacement[-1], 0)

    def test_rest_cures_first(self):
        """The rest's pass 2 (8066Dh) casts the free cures before it reads the effects' bitset: the loop's
        jump (80984h) goes to the casts (80768h), the casts end with a jump to the read (80758h), the read
        goes on past them (80765h: to 807EDh); the same 7 near calls of 809A2h (Cure Disease, Remove
        Curse, Remove Paralysis by the best cleric, then the druid, then the druid's Neutralize Poison),
        each "jl" to the next group's compare; always on (no switch has it)."""
        by = {p.name: p for p in gamepatch.PATCHES}
        loop, first = by["rest_cures_loop"], by["rest_cures_first"]
        self.assertEqual((loop.offset, first.offset), (0x80984, 0x80765))
        self.assertEqual(0x80984 + 3 + int.from_bytes(loop.replacement[1:3], "little", signed=True), 0x80768)
        r = first.replacement
        self.assertEqual(r[0], 0xE9)
        self.assertEqual(0x80765 + 3 + int.from_bytes(r[1:3], "little", signed=True), 0x807ED)
        self.assertEqual(r[-4], 0xE9)
        self.assertEqual(0x80765 + len(r) - 1 + int.from_bytes(r[-3:-1], "little", signed=True), 0x80758)
        calls, spells = [], []
        for at in range(len(r) - 3):
            if r[at:at + 2] == bytes.fromhex("0ee8"):
                calls.append(0x80765 + at + 4 + int.from_bytes(r[at + 2:at + 4], "little", signed=True))
                self.assertEqual(r[at - 2], 0x6A)
                spells.append(r[at - 1])
        self.assertEqual(calls, [0x809A2] * 7)
        self.assertEqual(spells, [0x60, 0x67, 0x69, 0x60, 0x67, 0x69, 0x76])
        jls = [0x80765 + at + 2 + r[at + 1] for at in range(len(r) - 1) if r[at] == 0x7C and r[at - 1] in (5, 7)]
        self.assertEqual([r[j - 0x80765:j - 0x80765 + 3].hex() for j in jls], ["837eee", "837eee", "e96cff"])
        for names in (gamepatch.SPELLS_MANUAL, gamepatch.SPELL_TO_HIT, gamepatch.EFFECTS_KEPT):
            self.assertNotIn("rest_cures_first", names)

    def test_shop_shine_sites(self):
        """A shop turns the colour cycles: the event wait's test (4 bytes) and the shop's loop's
        (5), each DSCLOG's numbered site, its own number."""
        by = {p.name: p for p in gamepatch.PATCHES}
        self.assertEqual(by["shop_shine"].replacement, bytes((0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.SHOP_SHINE, 0x90)))
        self.assertEqual(by["shop_loop"].replacement[2], gamepatch.SHOP_LOOP)
        self.assertEqual(len(by["shop_loop"].replacement), len(by["shop_loop"].original))

    def test_relocated_words_kept(self):
        """A word DOS relocates (from the EXE's relocation table) must be left as it was: the
        camera patch keeps its "mov ax,377Eh" at 1CA15h; a patch changing such a word is refused."""
        import struct
        data = fake_dsun()
        struct.pack_into("<HHH", data, 6, 1, 0, 0)  # (one entry, the image at offset 0)
        struct.pack_into("<H", data, 0x18, 0x40)
        struct.pack_into("<HH", data, 0x40, 0x26, 0x1C9F)  # (1C9F:0026 = 1CA16h)
        gamepatch.patched(bytes(data))
        struct.pack_into("<HH", data, 0x40, 0x20, 0x1C9F)  # (1CA10h: changed by the patch)
        with self.assertRaises(gamepatch.PatchError):
            gamepatch.patched(bytes(data))

    def test_overlay_fixups_kept(self):
        """A word the overlay manager fixes up as it loads an overlay (its fixups after the overlay's code)
        must be left as it was: a changing class's two far calls (86DE7h, 86DF2h) are jumped past, their
        segments' words kept (NOPs there became a word of the game's data, run as code); a patch changing
        such a word is refused."""
        data = fake_dsun()
        head, table, stub, code = 0x50000, 0x50100, 0x50200, 0x86DE4
        data[head:head + 4] = b"FBOV"
        struct.pack_into("<HH", data, 6, 0, 0)  # (no DOS relocations, the image at offset 0)
        struct.pack_into("<II", data, head + 8, table, 1)
        struct.pack_into("<HHH", data, table, stub >> 4, 0, 3)
        data[stub:stub + 2] = b"\xcd\x3f"
        # (its code's 22 bytes, then two fixups, in the bytes after them that no patch has)
        size = 0x86E20 - code
        struct.pack_into("<IHH", data, stub + 4, code - head - 16, size, 4)
        struct.pack_into("<HH", data, code + size, 6, 17)
        self.assertEqual(gamepatch.overlay_fixed(bytes(data)), {0x86DEA, 0x86DF5})
        by = {p.name: p for p in gamepatch.PATCHES}
        p = by["dual_spells"]
        self.assertEqual(p.replacement[:4], bytes((0xCD, gamepatch.VEC_DUAL_SPELLS, 0xEB, len(p.original) - 4)))
        patched = gamepatch.patched(bytes(data))
        for at in (0x86DEA, 0x86DF5):
            self.assertEqual(patched[at:at + 2], b"\x00\x05")
        nops = [q._replace(replacement=q.replacement[:2] + b"\x90" * 20) if q is p else q for q in gamepatch.PATCHES]
        with self.assertRaisesRegex(gamepatch.PatchError, "dual_spells.*overlay manager"):
            gamepatch.patched(bytes(data), patches=nops)

    def test_overlay_fixups_in_the_games(self):
        """Both games' own files: no patch of either table changes a word the overlay manager fixes up."""
        for exe, patches, size in ((SL_EXE, None, gamepatch.GOG_SIZE),
                                   (os.path.join(os.environ.get("DSUN_WOTR", ""), "DSUN.EXE"), ravager.PATCHES,
                                    ravager.WOTR_SIZE)):
            if not os.path.exists(exe):
                continue
            with self.subTest(exe=exe), open(exe, "rb") as f:
                data = f.read()
                self.assertGreater(len(gamepatch.overlay_fixed(data)), 8000)
                gamepatch.patched(data, patches=patches, size=size)

    def test_camera_still(self):
        """The fight's step tests whether its figure is on the screen (the game's own routine,
        0AC0:AC7Ah, from 0AC0:C9F2h: a near call) before the view is moved, and pushes the same
        spot it did; a switch (CAMERA)."""
        p = next(p for p in gamepatch.PATCHES if p.name == "camera_still")
        self.assertEqual(gamepatch.CAMERA, ("camera_still",))
        self.assertEqual(p.offset, 0x1C9F2)
        r = p.replacement
        call = r.index(bytes.fromhex("0ee8")) + 1
        rel = int.from_bytes(r[call + 1:call + 3], "little", signed=True)
        self.assertEqual(0xC9F2 + call + 3 + rel, 0xAC7A)
        self.assertIn(bytes.fromhex("66ffb79d66"), r)  # (y, then x, as the game's: one push dword)
        self.assertEqual(r[0x23:0x26], bytes.fromhex("b87e37"))  # (mov ax,377Eh where the game has it)
        self.assertIn(bytes.fromhex("833e681100"), r)  # (in a fight only: IN_COMBAT, DS:1168h)

    def test_steady_pace(self):
        """The map's frame's two far calls, everything a step (1DF3:26DCh, from 1E901h) and what moved
        drawn with the flip (1DF3:15EAh, from 1E946h): their first 3 bytes an INT to DSCLOG's STEADY
        PACE and A9h ("test ax,<segment>": the segments after them, relocated, left as they are); a
        switch (STEADY_PACE), off leaving the calls the game's."""
        by = {p.name: p for p in gamepatch.PATCHES}
        for name, offset, call, vector in (("pace_pass", 0x1E901, "9adc26", gamepatch.VEC_PACE_PASS),
                                           ("pace_draw", 0x1E946, "9aea15", gamepatch.VEC_PACE_DRAW)):
            p = by[name]
            self.assertEqual((p.offset, p.original), (offset, bytes.fromhex(call)))
            self.assertEqual(p.replacement, bytes((0xCD, vector, 0xA9)))
        self.assertEqual(gamepatch.STEADY_PACE, ("pace_pass", "pace_draw"))
        original = fake_dsun()
        off = gamepatch.patched(bytes(original), frozenset(gamepatch.STEADY_PACE))
        self.assertEqual(off[0x1E901:0x1E904], original[0x1E901:0x1E904])
        self.assertEqual(off[0x1E946:0x1E949], original[0x1E946:0x1E949])

    def test_mouse_sites(self):
        """The scenes' pointer (SCENE_POINTER: the step's "or dx,dx / jz", the scenes' routine's
        "or si,si / jz" at its end, the wait's "or bx,bx / ja" each tick) and the pointer's start (MOUSE_START: the ranges' "mov word
        [0A12Dh],0", the reset's "or ax,ax / jnz"), each DSCLOG's numbered site over the bytes it
        replaces; two switches."""
        by = {p.name: p for p in gamepatch.PATCHES}
        for name, offset, number in (("cine_step", 0x92A28, gamepatch.CINE_STEP),
                                     ("cine_end", 0x56BBE, gamepatch.CINE_END),
                                     ("cine_wait", 0x927DF, gamepatch.CINE_WAIT),
                                     ("mouse_set", 0x2A912, gamepatch.MOUSE_SET),
                                     ("mouse_init", 0x356F5, gamepatch.MOUSE_INIT)):
            p = by[name]
            self.assertEqual(p.offset, offset)
            self.assertEqual(p.replacement[:3], bytes((0xCD, gamepatch.VEC_CR_SPELLS, number)))
            self.assertEqual(len(p.replacement), len(p.original))
        self.assertEqual(len({gamepatch.CINE_STEP, gamepatch.CINE_END, gamepatch.CINE_WAIT, gamepatch.MOUSE_SET,
                              gamepatch.MOUSE_INIT, gamepatch.DRAW_SITE}), 6)
        self.assertEqual(set(gamepatch.SCENE_POINTER) | set(gamepatch.MOUSE_START),
                         {"cine_step", "cine_end", "cine_wait", "mouse_set", "mouse_init"})

    def test_music_fade(self):
        """A script's song change fades out over 1 second (the music routine's "push 1388h" made 3E8h),
        always applied."""
        p = {p.name: p for p in gamepatch.PATCHES}["music_fade"]
        self.assertEqual((p.offset, p.original, p.replacement), (0x1FB2A, bytes.fromhex("688813"), bytes.fromhex("68e803")))

    def test_music_playing(self):
        """A script's song is skipped only while that song plays (DS:3D75h), not when a script asked for it last (DS:1671h):
        the main menu's after RESTART."""
        p = {p.name: p for p in gamepatch.PATCHES}["music_playing"]
        self.assertEqual((p.offset, p.original, p.replacement), (0x1FB1F, bytes.fromhex("39167116"), bytes.fromhex("3816753d")))

    def test_party_spread(self):
        """The whole party in view: the loading routine's "mov word [1168h],0" DSCLOG's SPREAD_LOAD,
        and the gathering routine's (after a fight) SPREAD_GATHER, one switch (PARTY_SPREAD)."""
        by = {p.name: p for p in gamepatch.PATCHES}
        for name, offset, number in (("party_spread", 0x692CE, gamepatch.SPREAD_SITE),
                                     ("party_gather", 0x1DFE8, gamepatch.GATHER_SITE)):
            p = by[name]
            self.assertEqual((p.offset, p.original), (offset, bytes.fromhex("c70668110000")))
            self.assertEqual(p.replacement, bytes((0xCD, gamepatch.VEC_CR_SPELLS, number)) + b"\x90" * 3)
        self.assertEqual(gamepatch.PARTY_SPREAD, ("party_spread", "party_gather"))
        self.assertEqual(len({gamepatch.SPREAD_SITE, gamepatch.GATHER_SITE, gamepatch.MOUSE_SET, gamepatch.MOUSE_INIT,
                              gamepatch.CINE_STEP, gamepatch.CINE_END, gamepatch.DRAW_SITE, gamepatch.AREA_DMG}), 8)

    def test_spell_to_hit(self):
        """Spells that roll to hit: "mov [bp-6],si" (7A15Ah, past a spell's immunity checks) DSCLOG's
        SPELL_HIT and the missile spells' always-hit stub's "mov ax,1" (78BA3h, in "push bp / mov bp,sp /
        mov ax,1 / pop bp / retf") SPELL_STUB, one switch (SPELL_TO_HIT, the settings' "spell_to_hit"):
        with it off the copy has the game's bytes there; dsclog.asm's site numbers gamepatch's."""
        import re
        from dsloader import launch
        by = {p.name: p for p in gamepatch.PATCHES}
        for name, offset, original, site in (("spell_hit", 0x7A15A, "8976fa", gamepatch.SPELL_HIT_SITE),
                                             ("spell_hit_stub", 0x78BA3, "b80100", gamepatch.SPELL_STUB_SITE)):
            p = by[name]
            self.assertEqual((p.offset, p.original.hex()), (offset, original))
            self.assertEqual(p.replacement, bytes((0xCD, gamepatch.VEC_CR_SPELLS, site)))
        self.assertEqual(gamepatch.SPELL_TO_HIT, ("spell_hit", "spell_hit_stub"))
        self.assertEqual((gamepatch.SPELL_HIT_SITE, gamepatch.SPELL_STUB_SITE),
                         (gamepatch.NS_IMAGE + 74, gamepatch.NS_IMAGE + 75))
        original = fake_dsun()
        on, off = gamepatch.patched(bytes(original)), gamepatch.patched(bytes(original), gamepatch.SPELL_TO_HIT)
        for at in (0x7A15A, 0x78BA3):
            self.assertEqual(off[at:at + 3], original[at:at + 3])
            self.assertNotEqual(on[at:at + 3], original[at:at + 3])
        changed = [i for i in range(len(on)) if on[i] != off[i]]
        self.assertEqual(changed, [0x78BA3, 0x78BA4, 0x78BA5, 0x7A15A, 0x7A15B, 0x7A15C])
        self.assertNotIn("spell_to_hit", launch.CONTENT)  # (always on: game.ALWAYS_ON, no switch to read)
        self.assertIn("spell_to_hit", game.ALWAYS_ON)
        asm = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog.asm")
        with open(asm, encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(re.search(r"^SPELL_HIT_SITE equ NS_IMAGE \+ 74\b", text, re.M))
        self.assertTrue(re.search(r"^SPELL_STUB_SITE equ NS_IMAGE \+ 75\b", text, re.M))

    def test_panel_flip(self):
        """The game's flip of its two screens: "mov ax,0A000h / cmp word [118Eh],0" (14444h, in the
        flip at 14414h, after the screen to show is set and before the VGA is told) DSCLOG's
        FLIP_SITE, which puts the combat log's panel on that screen first; a site of its own, apart
        from the flip's wait (flip_wait, 1445Fh), always on."""
        p = next(p for p in gamepatch.PATCHES if p.name == "panel_flip")
        self.assertEqual((p.offset, p.original), (0x14444, bytes.fromhex("b800a0833e8e1100")))
        self.assertEqual(p.replacement, bytes((0xCD, gamepatch.VEC_CR_SPELLS, gamepatch.FLIP_SITE)) + b"\x90" * 5)
        self.assertEqual(gamepatch.FLIP_SITE, gamepatch.GATHER_SITE + 1)
        wait = next(p for p in gamepatch.PATCHES if p.name == "flip_wait")
        self.assertGreaterEqual(wait.offset, p.offset + len(p.original))

    def test_dam_half(self):
        """The inventory's "DAM:" line written with its count for one half-attack (a slowed
        character's "0.5x"): its formatter's no-count test (72AC0h) for 2 halves alone, not 2 or
        fewer; the jump's target kept."""
        p = next(p for p in gamepatch.PATCHES if p.name == "dam_half")
        self.assertEqual((p.offset, p.original, p.replacement),
                         (0x72AC0, bytes.fromhex("83fa027e55"), bytes.fromhex("83fa027455")))

    def test_enter_out_of_the_save_windows_keys(self):
        """The save/load window's key table (Esc, Enter, Up, Down) without Enter, which PROBE_SAVE_PAGE
        then takes."""
        p = next(p for p in gamepatch.PATCHES if p.name == "save_enter")
        self.assertEqual(p.offset, 0x74300 + 0xB26 + 2)
        self.assertEqual(p.replacement, b"\xff\xff")

    def test_new_counts_as_okay(self):
        """Each of the game's "is it Okay" tests keeps its compare and turns its jz/jnz into
        jbe/ja, so that New (0) passes as Okay (1)."""
        okay = [p for p in gamepatch.PATCHES if p.name.startswith("new_okay_")]
        ammo = [p for p in gamepatch.PATCHES if p.name.startswith("ammo_okay_")]  # (three, with a site)
        self.assertEqual(len(okay) + len(ammo), len(gamepatch.NEW_AS_OKAY))
        self.assertEqual(sorted(p.offset for p in okay + ammo), sorted(o for o, _ in gamepatch.NEW_AS_OKAY))
        for p in okay + ammo:
            self.assertEqual(p.original[:5], bytes.fromhex("26807f1c01"))
            self.assertEqual(p.replacement[5], {0x74: 0x76, 0x75: 0x77}[p.original[5]])
        for p in okay:
            self.assertEqual(p.replacement[:5], p.original[:5])
        self.assertIn(0x802AC, [p.offset for p in okay])  # (the thief skills)

    def test_other_versions_are_refused(self):
        with self.assertRaisesRegex(gamepatch.PatchError, "GOG release"):
            gamepatch.patched(bytes(1000))
        data = fake_dsun()
        data[gamepatch.PATCHES[1].offset] ^= 0xFF
        with self.assertRaisesRegex(gamepatch.PatchError, "save differs"):
            gamepatch.patched(bytes(data))

    def test_a_replacement_of_another_length_is_refused(self):
        """A table entry whose replacement is not as long as its original would move every byte after it:
        the entries after it in the table then failed under another's name ("rand differs", as if the
        player's DSUN.EXE were another version), and as the last entry it gave a program a byte out with
        no word. Refused by its own name now, switched off or not (as a changed site is), in either
        game's table."""
        for title, table, size in (("Shattered Lands", gamepatch.PATCHES, gamepatch.GOG_SIZE),
                                   ("Wake of the Ravager", ravager.PATCHES, ravager.WOTR_SIZE)):
            for now in (bytes(4), bytes(2)):
                wrong = gamepatch.Patch("wrong_entry", 0x30, b"\x01\x02\x03", now)
                for patches in ((wrong, *table), (*table, wrong)):
                    data = bytearray(size)
                    for p in patches:
                        data[p.offset:p.offset + len(p.original)] = p.original
                    for skip in (frozenset(), frozenset({wrong.name})):
                        with self.subTest(game=title, replacement=len(now), first=patches[0] is wrong, off=bool(skip)):
                            with self.assertRaisesRegex(gamepatch.PatchError, "wrong_entry puts"):
                                gamepatch.patched(bytes(data), skip, patches, size)

    def test_a_wrong_entry_writes_no_program(self):
        """Either game's own patcher (launch's gamepatch.write_patched with the table by default, the sequel's
        ravager.write_patched with its own) stops at such an entry and leaves no patched program behind."""
        wrong = gamepatch.Patch("wrong_entry", 0x30, b"\x01\x02\x03", bytes(4))
        for module, write, size, name in ((gamepatch, lambda d, dest: gamepatch.write_patched(os.path.join(d, "DSUN.EXE"), dest),
                                           gamepatch.GOG_SIZE, "DSUNLOG.EXE"),
                                          (ravager, ravager.write_patched, ravager.WOTR_SIZE, ravager.PATCHED_EXE)):
            with self.subTest(name), tempfile.TemporaryDirectory() as d, \
                    patch.object(module, "PATCHES", (*module.PATCHES, wrong)):
                data = bytearray(size)
                for p in module.PATCHES:
                    data[p.offset:p.offset + len(p.original)] = p.original
                with open(os.path.join(d, "DSUN.EXE"), "wb") as f:
                    f.write(data)
                dest = os.path.join(d, name)
                with self.assertRaisesRegex(gamepatch.PatchError, "wrong_entry puts 4 bytes in place of 3"):
                    write(d, dest)
                self.assertFalse(os.path.exists(dest))

    def test_write_patched_leaves_the_original_alone(self):
        with tempfile.TemporaryDirectory() as d:
            src, dest = os.path.join(d, "DSUN.EXE"), os.path.join(d, "DSUNLOG.EXE")
            with open(src, "wb") as f:
                f.write(fake_dsun())
            gamepatch.write_patched(src, dest)
            gamepatch.write_patched(src, dest)  # again: nothing to do
            with open(src, "rb") as f:
                self.assertEqual(f.read(), bytes(fake_dsun()))
            with open(dest, "rb") as f:
                self.assertEqual(f.read(), gamepatch.patched(bytes(fake_dsun())))

    def test_a_view_rectangle_not_made_still_takes_the_pointer_off(self):
        """The routine drawing a rectangle of the view: a child page that can't be made goes to where the pointer
        is taken off the hidden page (248DBh), not past it (an hourglass stayed on the ground, 2026-12-24), and a
        failed first page past both frees after it (the second's number never set). Both games' code is the same."""
        for module, first in ((gamepatch, 0x248B3), (ravager, 0x28412)):
            by_name = {p.name: p for p in module.PATCHES}
            target = lambda name, half: (by_name[name].offset + 2 + getattr(by_name[name], half)[1]) - first + 0x248B3
            for name, at in (("page_free", 0x248B3), ("page_free_second", 0x248CD), ("page_free_none", 0x248F4)):
                with self.subTest(module=module.__name__, name=name):
                    self.assertEqual(by_name[name].offset - first, at - 0x248B3)
                    self.assertEqual((by_name[name].original[0], by_name[name].replacement[0]), (0x74, 0x74))
            self.assertEqual((target("page_free", "original"), target("page_free_second", "original")), (0x248F0, 0x248F0))
            self.assertEqual((target("page_free", "replacement"), target("page_free_second", "replacement")),
                             (0x248DB, 0x248DB))
            self.assertEqual(target("page_free_none", "original"), 0x248FF)  # (the second's free)
            self.assertEqual(target("page_free_none", "replacement"), 0x2490E)  # (past it)

    def test_a_view_rectangle_ends_at_the_last_column(self):
        """Its right edge, rounded up to 4 pixels, is one past the last column: at the screen's right edge 320, which
        no page takes. "dec di" in place of the call before's "pop cx", its word dropped by the next "add sp"."""
        for module, at in ((gamepatch, 0x2489A), (ravager, 0x283F9)):
            by_name = {p.name: p for p in module.PATCHES}
            edge, word = by_name["page_edge"], by_name["page_edge_word"]
            self.assertEqual((edge.offset, edge.original, edge.replacement), (at, b"\x59", b"\x4f"))
            self.assertEqual((word.offset, word.original, word.replacement),
                             (at + 0x10, bytes.fromhex("83c40a"), bytes.fromhex("83c40c")))

    def test_an_empty_clip_window_draws_nothing(self):
        """The map's picture drawer given a window whose right edge is left of its left one: past the test, to the
        drawer's own way out, in both games the same way on (its "pop di / pop si / pop ds / pop bp / retf")."""
        for module, at, out in ((gamepatch, 0x1535F, 0x15829), (ravager, 0x1788F, 0x17D59)):
            p = next(p for p in module.PATCHES if p.name == "pic_window")
            self.assertEqual((p.offset, len(p.original)), (at, len(p.replacement)))
            self.assertEqual(p.replacement[:6], bytes.fromhex("3b06080e0f8c"))  # (cmp ax,[0E08h] / jl)
            self.assertEqual(at + 8 + int.from_bytes(p.replacement[6:8], "little"), out)
            self.assertEqual(p.replacement[8:], b"\x90\x90")

    def test_ac_limit_set_in_both_cases(self):
        """The effects' AC limit (7C593h; the sequel's 85BE6h): the effect's own limit as the game works it
        out, else 7000h, so the "cmp" at 3A87h never takes the stack's leftovers (Merzol's AC -21724 under
        Recompiled); the far call and its fixed-up segment where they were."""
        sl = next(p for p in gamepatch.PATCHES if p.name == "ac_limit_unset")
        wotr = next(p for p in ravager.PATCHES if p.name == "ac_limit_unset")
        for p, reg in ((sl, 0x7E), (wotr, 0x76)):
            new, old = p.replacement, p.original
            self.assertEqual(len(new), len(old))
            self.assertEqual(new[:4] + new[6:19], old[:4] + old[6:19])  # (the test, the pushes, the call, add sp)
            self.assertEqual(new[4:6], bytes((0x74, 0x21)))  # (no effect: to the 7000h)
            self.assertEqual(new[39:51], bytes.fromhex("b800708946fc89") + bytes((reg, 0xFE)) + b"\x90\x90\x90")

    def test_characters(self):
        """Every one of the game's 19/20s for the saved characters made CHARACTERS/+1, a byte each
        (a sign-extended byte: up to 127)."""
        patches = [p for p in gamepatch.PATCHES if p.name.startswith("characters_")]
        self.assertEqual(len(patches), 10)
        self.assertLess(gamepatch.CHARACTERS + 1, 0x80)
        for p in patches:
            self.assertEqual(p.original[:-1], p.replacement[:-1], p.name)
            want = (0x13, gamepatch.CHARACTERS) if p.name == "characters_full" else (0x14, gamepatch.CHARACTERS + 1)
            self.assertEqual((p.original[-1], p.replacement[-1]), want, p.name)

    def test_roster_delete_keeps_the_segment_loads(self):
        """The fixed DELETE: its two "mov ax,<segment>" where the game's were (fixed up on loading),
        and it ends where the game's did."""
        p = next(p for p in gamepatch.PATCHES if p.name == "roster_delete")
        for at in (0x54AE6, 0x54AFD):
            i = at - p.offset
            self.assertEqual(p.original[i:i + 3], bytes.fromhex("b8d002"))
            self.assertEqual(p.replacement[i:i + 3], bytes.fromhex("b8d002"))
        self.assertIn(bytes.fromhex("2603060200"), p.replacement)  # add ax,es:[2]: the scroll
        self.assertEqual(p.original[-4:], p.replacement[-7:-3])  # mov ax,es:[bx+6], then on


if __name__ == "__main__":
    unittest.main()


try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None


@unittest.skipIf(Uc is None, "unicorn is not installed")
class PowerEndTests(unittest.TestCase):
    # The game's loop ending a caster's maintained power (5CEECh-5CF34h) as patched: the
    # power_end_* replacements at their places, the game's own bytes between them.
    LOOP = 0x5CEEC
    CODE = bytes.fromhex("8bde6bdb0ab890038ec0268b870a013b46fe752a3b36241e90b890037d202639bf0801"
                         "751926ffb70d01b8900326ffb70601909090909a4800980559594e463b36241e7cbb5f5ec9cb")

    def test_patches_in_the_loop(self):
        for p in gamepatch.PATCHES:
            if p.name.startswith("power_end_"):
                at = p.offset - self.LOOP
                self.assertEqual(self.CODE[at:at + len(p.replacement)], p.replacement, p.name)

    def test_each_record_removed_by_its_owner(self):
        """Every record of the power (spell, +4) cast by DI (+2) removed by its own owner (+0) and
        handle (+7), records after a removed one moving down and none skipped."""
        import struct
        es, ds, cs, ss = 0x390, 0x2000, 0x1000, 0x3000
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        records = [(1, 5, 30, 12, 7), (2, 5, 30, 12, 8), (3, 6, 30, 12, 9), (4, 5, 31, 12, 10),
                   (0, 5, 30, 12, 11)]  # (owner, caster, spell, id, handle)
        def store():
            for i, rec in enumerate(records):
                mu.mem_write(es * 16 + 0x106 + i * 10, struct.pack("<hhhBBBB", *rec, 0, 0))
            mu.mem_write(ds * 16 + 0x1E24, struct.pack("<H", len(records)))
        store()
        removed = []
        def remove(uc, address, size, data):  # (598:48h: owner, handle on the stack)
            if address != 0x598 * 16 + 0x48:
                return
            sp = uc.reg_read(r.UC_X86_REG_SP)
            owner, handle = struct.unpack("<HH", bytes(uc.mem_read(ss * 16 + sp + 4, 4)))
            hit = next(rec for rec in records if rec[0] == owner and rec[4] == handle & 0xFF)
            removed.append(hit)
            records.remove(hit)
            store()
        mu.hook_add(UC_HOOK_CODE, remove)
        mu.mem_write(0x598 * 16 + 0x48, b"\xcb")
        mu.mem_write(cs * 16 + 0x100, self.CODE[:-4] + b"\xf4")  # (a HLT for the "pop di")
        mu.mem_write(ss * 16 + 0x7FE, struct.pack("<H", 30))  # [BP-2]: the spell
        for name, value in dict(cs=cs, ds=ds, ss=ss, sp=0x7F0, bp=0x800, si=0, di=5).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(cs * 16 + 0x100, 0, count=2000)
        self.assertEqual(removed, [(1, 5, 30, 12, 7), (2, 5, 30, 12, 8), (0, 5, 30, 12, 11)])
        self.assertEqual(records, [(3, 6, 30, 12, 9), (4, 5, 31, 12, 10)])


class ScareTests(unittest.TestCase):
    def test_elf_or_half_elf_priest_saves(self):
        """Scare's race tests (79FEAh, 7A011h): the first's jump now goes where the second's does
        for its race (the usual save, 7A01Dh), so race 3 or 4 saves as usual; the rest still fail."""
        patch = next(p for p in gamepatch.PATCHES if p.name == "scare_elves")
        self.assertEqual(patch.replacement[0], 0x74)  # je
        self.assertEqual(patch.offset + 2 + patch.replacement[1], 0x7A01D)  # the second test's je
        self.assertEqual(patch.offset + 2 + patch.original[1], 0x7A018)  # was: the -100


class SaveExitTests(unittest.TestCase):
    """EXIT: SAVE GAME?'s SAVE marks "quit after the save"; the save window left without a save clears the mark
    (gamepatch.save_exit_mark, both games), and a row, a button or a key the window has no use for leaves it."""

    def run_to_end(self, patches, at, **regs):
        """Run the few instructions of the routine's end from AT: (AX, the bytes that stored to the mark or None)."""
        p = {x.name: x for x in patches}
        left, clear = p["save_exit_left"], p["save_exit_clear"]
        code = left.replacement + clear.replacement
        ax, si, stack, stored = regs.get("ax", 7), 7, [0x99, 0x98], None
        i = at - left.offset
        while i < len(code):
            op = code[i]
            if op == 0x48:  # dec ax
                ax, i = ax - 1 & 0xFFFF, i + 1
            elif op == 0x74:  # jz
                i += 2 + (code[i + 1] if ax == 0 else 0)
            elif op == 0xEB:
                i += 2 + code[i + 1]
            elif op == 0x90:
                i += 1
            elif op == 0x6A:
                stack.append(code[i + 1])
                i += 2
            elif op == 0x9A:  # (the call leaves another AX)
                ax, i = 0x1234, i + 5
            elif op == 0x58:
                ax, i = stack.pop(), i + 1
            elif op in (0xA2, 0xA3):
                stored = (ax, code[i:i + 3])
                i += 3
            elif code[i:i + 2] == b"\x33\xf6":
                si, i = 0, i + 2
            else:
                self.fail(f"{op:02X}h at {left.offset + i:X}h")
        self.assertEqual((i, stack), (len(code), [0x99, 0x98]))  # (on into "mov ax,si", the stack as it was)
        return si, stored

    def test_both_games(self):
        for patches, mark in ((gamepatch.PATCHES, "a3fe54"), (ravager.PATCHES, "a27c62")):
            p = {x.name: x for x in patches}
            left, clear, answer = p["save_exit_left"], p["save_exit_clear"], p["save_exit_answer"]
            self.assertEqual(left.offset + len(left.replacement), clear.offset)
            for ax in (1, 0, 2):  # (EXIT and Esc, whatever the call before found)
                self.assertEqual(self.run_to_end(patches, left.offset, ax=ax), (0, (0, bytes.fromhex(mark))))
            self.assertEqual(self.run_to_end(patches, clear.offset), (0, None))  # (the other ways to the answer 0)
            old = answer.offset + 3 + struct.unpack("<h", answer.original[1:])[0]
            self.assertEqual(clear.original[old - clear.offset:], bytes.fromhex("beffff"))  # (answer -1, gone from here)

    @unittest.skipUnless(os.path.isfile(SL_EXE) and os.path.getsize(SL_EXE) == gamepatch.GOG_SIZE,
                         "DSUN_EXE: the game's DSUN.EXE (GOG 1.1)")
    def test_answer_in_the_program(self):
        with open(SL_EXE, "rb") as f:
            exe = gamepatch.patched(f.read())
        p = next(x for x in gamepatch.PATCHES if x.name == "save_exit_answer")
        new = p.offset + 3 + struct.unpack("<h", p.replacement[1:])[0]
        self.assertEqual(exe[new:new + 4], bytes.fromhex("b8ffffe9"))  # mov ax,-1 / jmp the end


class JumpIntoSiteTests(unittest.TestCase):
    """A near jump from outside a patch must not land past a patch's first byte: there it runs the
    middle of the patch's INT and its site number (Wake of the Ravager's spell_hit: "Illegal Op").
    SL's one such jump, the window routine's failure exit, is sent to the same epilogue nearby."""
    REDIRECTS = {"window_fail": ("window", bytes.fromhex("5ec9cb"))}  # name: (the patch, the epilogue)
    # "jmp rel16" and "call rel16" bytes a byte scan finds landing in a patch that are no instruction
    # (data or the middle of one, checked against a disassembly): rand's, camera_still's, party_spread's
    # pp_click's and main_hand_first's (5C832h, in a table of words), and cr_ready's (67790h, in a table of words,
    # its far call's kept segment), and timed_events_full's (208E1h, the middle of "cmp word [bp-18h],0"),
    # far_search_time's (1B5E8h, the middle of "shr ax,4"), the XP table's (3FDF1h, in a table of words) and text_at_edge's (15CFFh and
    # 15D06h, the middles of "shr cx,1" twice), and kill_paid's (58463h, the last byte of "push [bp-18h]"), and three
    # in other overlays than the powers' of psionicbook (5C008h, 7E02Ch, 7FBEBh), and old_class_awake's (5BEB9h, the
    # last byte of "jl -17h"). (Short jumps, the switch tables' targets and the overlays' entries were checked
    # once against a disassembly too: only "path"'s jnz at 60D82h, in code that patch steps over.)
    NOT_CODE = {0x7BE9, 0x3FDF1, 0x1B5E8, 0x1BFCA, 0x208E1, 0x5C832, 0x6BBCC, 0x67790, 0x89251, 0x15CFF, 0x15D06, 0x58463,
                0x5C008, 0x7E02C, 0x7FBEB, 0x5BEB9}

    @staticmethod
    def target(at: int, code: bytes) -> int:
        """The file offset a 3-byte "jmp/call rel16" at AT goes to."""
        return at + 3 + struct.unpack("<h", code[1:3])[0]

    def test_redirects(self):
        by_name = {p.name: p for p in gamepatch.PATCHES}
        for name, (site, epilogue) in self.REDIRECTS.items():
            p, s = by_name[name], by_name[site]
            self.assertEqual((p.original[0], p.replacement[0]), (0xE9, 0xE9), name)
            old, new = self.target(p.offset, p.original), self.target(p.offset, p.replacement)
            self.assertTrue(s.offset < old < s.offset + len(s.replacement), name)  # (the jump's old place)
            self.assertEqual(s.original[old - s.offset:], epilogue[:s.offset + len(s.original) - old], name)
            self.assertLess(abs(new - p.offset), 0x800, name)  # (near: the same routine's segment)

    @unittest.skipUnless(os.path.isfile(SL_EXE) and os.path.getsize(SL_EXE) == gamepatch.GOG_SIZE,
                         "DSUN_EXE: the game's DSUN.EXE (GOG 1.1)")
    def test_in_the_program(self):
        """Each redirect lands on its epilogue, left unpatched, and a byte scan of every "jmp rel16"
        and "call rel16" of the patched program finds none from outside a patch landing in one past
        its first byte (but NOT_CODE's); the game's own program has the redirects' jumps besides."""
        with open(SL_EXE, "rb") as f:
            exe = f.read()
        patched = gamepatch.patched(exe)
        by_name = {p.name: p for p in gamepatch.PATCHES}
        covered, inside = set(), {}
        for p in gamepatch.PATCHES:
            covered.update(range(p.offset, p.offset + len(p.replacement)))
            for k in range(1, len(p.replacement)):
                if p.replacement[k:] != p.original[k:]:
                    inside[p.offset + k] = p.name
        for name, (_, epilogue) in self.REDIRECTS.items():
            new = self.target(by_name[name].offset, by_name[name].replacement)
            self.assertEqual(patched[new:new + len(epilogue)], epilogue, name)
            self.assertFalse(covered & set(range(new, new + len(epilogue))), name)
        start = gamepatch.struct.unpack_from("<H", exe, 8)[0] * 16  # (the header's end)
        redirects = {by_name[n].offset for n in self.REDIRECTS}

        def into(data, skip):
            return sorted(at for at in (start + m.start() for m in re.finditer(rb"[\xe8\xe9]", data[start:]))
                          if not skip & {at, at + 1, at + 2} and self.target(at, data[at:at + 3]) in inside)
        self.assertEqual(into(patched, covered), sorted(self.NOT_CODE))
        others = covered - {at + k for at in redirects for k in range(3)}
        self.assertEqual(into(exe, others), sorted(self.NOT_CODE | redirects))
