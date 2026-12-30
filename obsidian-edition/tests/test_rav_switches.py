"""The Options tab's in-game switches in Wake of the Ravager, each on and off: the chance to hit in the line
Tab's choice gets and in the combat log's header (hit_chance), the chance over the enemy under the pointer
(hit_hover), the red ring under the chosen enemy (rings), the Look box's words about a monster (monster_info),
the names over figures (floating_names) and Alt's gold rings and names (show_usable). The feature review of
2026-12-13 found each read on the sequel's path with no test of the sequel with it off. (Steady pace, the
game's own patch, is test_rav_switches_pace's.)

The sequel's dice log is started as the Loader starts it (ravlog.make on a game with DSCLOG2 loaded, the saved
settings, attach) on a small made-up game in fake memory, and run through its whole pass (DiceLog.lines). Each
test then looks at what the player would see: the lines the dice log says, and what DSCLOG2 draws from (its
header's RINGS_ON, HIT_TARGET and LOOK_ON, its RED and RING_TAB tables, the Look box's text, the label slots,
whose masks are read back into their words, and the combat log's picture)."""

import os
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import (combatlog, dicelog, game, heapcheck, hitchance, hover, icons, labels, launch, ravlog,  # noqa: E402
                      rings, stealth, targeting, usable, wotrart)

DS = 0x5000                     # the game's data segment
SEG, HDR = 0xC91B, 0x20         # DSCLOG2's segment, and its header's offset there
BASE = SEG * 16 + HDR
HDR_END = 2142                  # its header's length, as the helper's own (HDR_LEN, +30): every word below is in it
RING, RING_OFF, RING_ENTRIES = 0xC000, 0x100, 16  # its ring of the game's rolls, a segment of its own
LOOK_TEXT = 0x1200              # in its segment: the Look box's text
TAIL, LABELS, LOOK_FULL = 0xD4A0, 0x2000, 0x3000  # its tail: the label slots, the whole description
FAR, DAC, RED, RING_TAB, LIGHT = 0xD000, 0x10, 0x400, 0x600, 0x900  # its far block: the palette, the rings' tables
PANEL_SEG, PANEL_OFF = 0xE000, 0x40  # the combat log's picture
CREATURES, SHEETS, ITEMS, TYPES = 0x70000, 0x78000, 0x80000, 0x88000  # the game's tables
DRAW, TRIGGERS, NAMES, CLOCK = 0x90000, 0x92000, 0x94000, 0x96000  # its draw list, triggers, item names, clock
MIRA, DRAXAN, CHEST = 1, 9, 20  # the map's things: a party member, an enemy, a chest
DRAXAN_CREATURE, CHEST_ITEM = 40, 7
ROUND = "Round 2: Mira, then Draxan"  # the combat log's header in the made-up fight
CHANCE = "10+ (55%)"            # what Mira (THAC0 14) needs to hit the Draxan (AC 4)


class FakeGuest:
    """DOSBox's memory: the game's first megabyte and the upper memory DSCLOG2 loads into."""

    def __init__(self):
        self.mem = bytearray(game.CONVENTIONAL_AND_UPPER)

    def read(self, addr, size):
        return bytes(self.mem[addr:addr + size])

    def write(self, addr, data):
        self.mem[addr:addr + len(data)] = data


class CodeFont:
    """A font whose words can be read back from what is drawn in it: a letter is 5 pixels wide and 7 high, and
    its left column is its character's code, a bit a row from the top."""
    height = 7

    def glyph(self, c):
        return 5, bytes(combatlog.FONT_INK if x == 0 and ord(c) >> y & 1 else 0 for y in range(7) for x in range(5))


class Sequel:
    """Wake of the Ravager in DOSBox with DSCLOG2 loaded; start() puts the Loader's dice log on it.

    The game is in a fight on the map, in its second round, on Mira's turn (party member 1, THAC0 14). Lex, Tor
    and Ysa stand in a row with her and a Draxan (22 hit points, AC 4, THAC0 17, immune to fire) on the next
    square, so she needs a 10 to hit it: 55%. The pointer is on no figure and no key is down."""

    def __init__(self, test):
        self.test = test
        ravlog.apply_layout()  # (the sequel's addresses for the memory made here; the test's cleanup puts SL's back)
        self.guest = FakeGuest()
        self.mem = self.guest.mem
        self.now = 100.0
        self.log = None
        self.resources = None  # (the RESOURCE.GFF the Loader finds for the game: none, unless a test made one)
        self.drawn = []  # (the combat log's pictures as drawn: the header, the picture)
        self._game()
        self._helper()

    # ---- the made-up game and helper ------------------------------------------------------------

    def _game(self):
        m, ds = self.mem, DS * 16
        load = DS - game.DGROUP
        m[ds + game.BORLAND_SIG_OFFSET:ds + game.BORLAND_SIG_OFFSET + len(game.BORLAND_SIG)] = game.BORLAND_SIG
        m[load * 16 + dicelog.RAND_IP:load * 16 + dicelog.RAND_IP + 2] = dicelog.RAND_PATCHED  # (the Loader's DSUNLOG2)
        for pointer, at in ((game.CREATURES_PTR, CREATURES), (game.SHEETS_PTR, SHEETS), (game.ITEMS_PTR, ITEMS),
                            (game.ITEM_TYPES_PTR, TYPES)):
            struct.pack_into("<HH", m, ds + pointer, 0, at // 16)
        self.things = (load + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
        for n, name in enumerate((b"Lex", b"Mira", b"Tor", b"Ysa")):
            self._creature(n, n, name, hp=30, side=0, thac0=14)
            self._place(n, 4 + n, 6)
        self._creature(DRAXAN, DRAXAN_CREATURE, b"Draxan", hp=22, side=7, thac0=17, ac=4)
        self._place(DRAXAN, 6, 5)  # (the square north-east of Mira's)
        # (its resistances' class the game's 1, made here one that fire does no harm)
        m[CREATURES + DRAXAN_CREATURE * game.CREATURE_SIZE + ravlog.CREATURE_RESIST] = 1
        struct.pack_into("<H", m, ds + ravlog.RESIST_IMMUNE + 2 * 1, 0x02)
        m[ds + hitchance.EIGHT_WAYS] = 1
        m[(load + game.INITIATIVE_SEG) * 16 + game.FACING_OFF + DRAXAN_CREATURE] = 0xFF  # (it faces nowhere yet)
        m[ds + game.IN_COMBAT] = 1
        struct.pack_into("<H", m, (DS - game.FIGHT_STATE_FROM_DS) * 16 + game.FIGHT_STATE_ON, 1)
        struct.pack_into("<h", m, ds + game.WHOSE_TURN, MIRA)
        struct.pack_into("<H", m, ds + hover.ON_MAP, 1)  # (the map up, nothing over it)
        struct.pack_into("<H", m, ds + hover.UNDER, hover.NONE)  # (and nothing under the pointer)
        struct.pack_into("<H", m, ds + hover.MODE, hover.WALK)
        m[ds + game.GAME_TIME_SCALE] = 1  # (the game's clock, for the round in the combat log's header)
        struct.pack_into("<HH", m, ds + game.GAME_TIME_PTR, 0, CLOCK // 16)
        struct.pack_into("<i", m, CLOCK, 5000)

    def _creature(self, thing, index, name, hp, side, thac0, ac=10):
        """Map thing THING a creature, with its record and its sheet."""
        m = self.mem
        struct.pack_into("<Bh", m, self.things + thing * 3, 2, index)
        at = CREATURES + index * game.CREATURE_SIZE
        struct.pack_into("<h", m, at, hp)
        struct.pack_into("<H", m, at + game.CREATURE_SHEET_INDEX, index)
        struct.pack_into("<3h", m, at + game.CREATURE_ITEM_LISTS[0], *[game.NO_ITEM] * 3)
        m[at + game.CREATURE_SIDE] = side
        m[at + game.CREATURE_THAC0] = thac0
        m[at + game.CREATURE_ABILITIES:at + game.CREATURE_ABILITIES + 6] = bytes([10] * 6)
        m[at + game.CREATURE_NAME:at + game.CREATURE_NAME + len(name)] = name
        sheet = SHEETS + index * game.SHEET_SIZE
        struct.pack_into("<h", m, sheet + 0x08, hp)  # (its most hit points)
        m[sheet + game.SHEET_BASE_AC] = ac

    def _map_record(self, thing):
        return DS * 16 + targeting.MAP_THINGS + thing * targeting.MAP_THING_SIZE

    def _place(self, thing, column, row):
        """THING on the map's square (COLUMN, ROW): its feet, and its picture drawn there."""
        m = self.mem
        struct.pack_into("<HH", m, DS * 16 + stealth.POSITIONS + thing * stealth.POSITION_SIZE,
                         column * 16 + 8, row * 16 + 8)
        record = self._map_record(thing)
        m[record + hover.MAP_FLAGS] = hover.MAP_SHOWN
        struct.pack_into("<hh", m, record + hover.MAP_LEFT, column * 16, row * 16 - 24)
        struct.pack_into("<H", m, record + hover.MAP_PICTURE, 3)
        m[record + hover.MAP_WIDTH], m[record + hover.MAP_HEIGHT] = 16, 32

    def _helper(self):
        m = self.mem
        m[BASE:BASE + len(ravlog.HDR_SIG)] = ravlog.HDR_SIG
        # (its ring: the rolls written, the slot written next, how many slots, a slot's size, the ring's offset)
        struct.pack_into("<5H", m, BASE + dicelog.TSR_SEQ, 0, 0, RING_ENTRIES, dicelog.Entry.SIZE, RING_OFF)
        for field, value in ((dicelog.TSR_HDR_OFF, HDR), (ravlog.HDR_LEN, HDR_END), (dicelog.TSR_RING_SEG, RING),
                             (labels.TSR_TAIL_SEG, TAIL), (labels.TSR_LABELS, LABELS),
                             (rings.TSR_FAR_SEG, FAR), (rings.TSR_DAC, DAC), (rings.TSR_RED, RED),
                             (rings.TSR_RING_TAB, RING_TAB), (ravlog.FK_LIGHT, LIGHT),
                             (ravlog.DSCLOG2_DAC_CHANGES, 1),  # (it has read the game's palette once)
                             (dicelog.TSR_LOOK_OFF, LOOK_TEXT), (dicelog.TSR_LOOK_FULL_OFF, LOOK_FULL),
                             (targeting.TSR_TARGET, targeting.NONE),
                             (combatlog.TSR_PANEL_SEG, PANEL_SEG), (combatlog.TSR_PANEL_OFF, PANEL_OFF)):
            self.set_word(field, value)
        for i in range(256):  # (the palette it read: greys, then a cube of every hue from colour 32)
            n = i - 32
            colour = (n // 36 * 12, n // 6 % 6 * 12, n % 6 * 12) if 0 <= n < 216 else (i % 32 * 2,) * 3
            m[FAR * 16 + DAC + i * 3:FAR * 16 + DAC + i * 3 + 3] = bytes(colour)

    # ---- the Loader ------------------------------------------------------------------------------

    def start(self, **settings):
        """The Loader's dice log made for this game, given SETTINGS as saved (the Journal tab's file left alone)
        and attached, as __main__ and the window do; then its first pass. Returns the scene."""
        test = self.test
        self.log = ravlog.make(self.guest)
        test.assertIsInstance(self.log, ravlog.RavDiceLog)
        test.addCleanup(self.log.close)
        self.log.use_settings({"journal": False, **settings})
        self._attach()
        real = combatlog.draw

        def draw(background, font, ink, top, *rest, **more):
            picture = real(background, font, ink, top, *rest, **more)
            self.drawn.append((top, picture))
            return picture
        patch = mock.patch.object(combatlog, "draw", draw)
        patch.start()
        test.addCleanup(patch.stop)
        self._first_pass()
        return self

    def _attach(self):
        # (no game's files on this machine: none found, or the copy a test made, self.resources)
        with mock.patch.object(ravlog, "resources_file", lambda: self.resources):
            self.test.assertEqual(self.log.attach(), "Dice log attached.")
        log = self.log
        log._labels_font_tried, log._labels.font = True, CodeFont()  # (the game's font, which no test has)
        log._font_tried, log._panel.font = True, CodeFont()

    def _first_pass(self):
        """The Loader's first pass after attaching, which takes the party it finds for a game just loaded and
        forgets the round in view (another game's); then the fight's round as its initiative rolls give it,
        Mira, then the Draxan, and the pass that shows it."""
        self.tick()
        log = self.log
        log.round_order = [(MIRA, "Mira", 12), (DRAXAN, "Draxan", 8)]
        log.round_number, log._round_time = 2, 5000
        self.tick()

    def restart(self):
        """The game started again inside the same DOSBox, with DSCLOG2 loaded anew where it was: its words and
        tables as its file has them, nothing of the Loader's in them. The Loader finds its game gone and
        attaches the same dice log again, as its window and its loops do ("The game restarted; attaching
        again"); the same game is loaded, and the Loader makes its first pass."""
        log, m = self.log, self.mem
        for at, size in ((BASE, HDR_END), (SEG * 16 + LOOK_TEXT, dicelog.LOOK_SIZE),
                         (TAIL * 16 + LABELS, labels.SLOTS * labels.SIZE), (TAIL * 16 + LOOK_FULL, dicelog.LOOK_FULL_SIZE),
                         (FAR * 16, LIGHT + 256), (RING * 16 + RING_OFF, RING_ENTRIES * dicelog.Entry.SIZE),
                         (PANEL_SEG * 16 + PANEL_OFF, combatlog.PANEL_W * combatlog.PANEL_H)):
            m[at:at + size] = bytes(size)
        self.test.assertFalse(log.still_patched())  # (the helper gone from its place: the game is being started)
        log.detach()
        self._helper()
        self._attach()
        self._first_pass()

    def tick(self, seconds=0.3):
        """SECONDS later, the Loader's next pass: the lines it says."""
        self.now += seconds
        lines = self.log.lines(now=self.now)
        self.test.assertEqual([line for line in lines if "Loader error" in line], [])
        return lines

    # ---- what the game and the player do --------------------------------------------------------

    def word(self, field):
        """A word of DSCLOG2's header."""
        return struct.unpack_from("<H", self.mem, BASE + field)[0]

    def set_word(self, field, value):
        struct.pack_into("<H", self.mem, BASE + field, value)

    def tab(self):
        """Tab pressed in the fight (DSCLOG2 counts the press); the lines of the Loader's next pass."""
        self.set_word(targeting.TSR_TAB, self.word(targeting.TSR_TAB) + 1)
        return self.tick()

    def point_at(self, thing):
        """The pointer put on THING's figure (the game's own word for what is under it too), and two of the
        Loader's passes: the pointer's label waits for two looks that agree."""
        left, top = struct.unpack_from("<hh", self.mem, self._map_record(thing) + hover.MAP_LEFT)
        struct.pack_into("<hh", self.mem, DS * 16 + targeting.POINTER, left + 4, top + 4)
        struct.pack_into("<H", self.mem, DS * 16 + hover.UNDER, thing)
        return self.tick() + self.tick()

    def look_at(self, thing):
        """The eye clicked on THING in the fight: DSCLOG2 asks the Loader about it (LOOK_SEQ, LOOK_WHO), as it
        does with its LOOK_ON set, and waits. The lines of the Loader's next pass."""
        self.set_word(dicelog.TSR_LOOK_WHO, thing)
        self.set_word(dicelog.TSR_LOOK_SEQ, self.word(dicelog.TSR_LOOK_SEQ) + 1)
        return self.tick()

    def cast(self, caster, target, spell):
        """CASTER casts SPELL at TARGET: DSCLOG2 writes the cast into its ring (its CAST_SITE). The lines of the
        Loader's next pass."""
        seq, slot = self.word(dicelog.TSR_SEQ) + 1, self.word(dicelog.TSR_SEQ + 2)
        entry = bytearray(dicelog.Entry.SIZE)
        struct.pack_into("<8H", entry, 0, seq, 0x10, 0x5000, spell, 0xFE00, DS, DS, 0xFE40)
        struct.pack_into("<3h", entry, 16 + 4, caster, target, spell)  # (the caller's [BP+6], [BP+8], [BP+0Ah])
        struct.pack_into("<H", entry, 184, dicelog.KIND_CAST)
        at = RING * 16 + RING_OFF + slot * dicelog.Entry.SIZE
        self.mem[at:at + len(entry)] = entry
        struct.pack_into("<HH", self.mem, BASE + dicelog.TSR_SEQ, seq, (slot + 1) % RING_ENTRIES)
        return self.tick()

    def leave_fight(self):
        """The fight over: the party on the map with the Draxan still in view and a chest beside it, both in the
        game's draw list; no script has named either."""
        m, ds = self.mem, DS * 16
        load = DS - game.DGROUP
        m[ds + game.IN_COMBAT] = 0
        struct.pack_into("<H", m, (DS - game.FIGHT_STATE_FROM_DS) * 16 + game.FIGHT_STATE_ON, 0)
        struct.pack_into("<Bh", m, self.things + CHEST * 3, game.THING_ITEM, CHEST_ITEM)
        item = ITEMS + CHEST_ITEM * game.ITEM_SIZE
        struct.pack_into("<h", m, item, 77)  # (its id)
        struct.pack_into("<H", m, item + usable.ITEM_CONTENTS, 30)  # (a container: its contents a list)
        struct.pack_into("<H", m, item + game.ITEM_TYPE, 5)
        struct.pack_into("<H", m, item + game.ITEM_NAME, 3)  # (the third of the game's item names)
        names = ravlog.NAMES_START + b"Chest\r\x00\x00\x00"
        m[NAMES:NAMES + len(names)] = names
        struct.pack_into("<HH", m, ds + usable.DRAW_LIST, 0, DRAW // 16)
        struct.pack_into("<H", m, ds + usable.DRAW_COUNT, 2)
        struct.pack_into("<hhBBH", m, DRAW, 6 * 16 + 8, 5 * 16 + 8, 0, 0, DRAXAN)
        struct.pack_into("<hhBBH", m, DRAW + usable.DRAW_SIZE, 9 * 16 + 8, 7 * 16 + 8, 0, 0, CHEST)
        struct.pack_into("<HH", m, ds + usable.TRIGGERS_PTR, 0, TRIGGERS // 16)
        for head in (usable.TALK, usable.LOOK, usable.USE, usable.USE_WITH):
            struct.pack_into("<H", m, (load + usable.HEADS_SEG) * 16 + head, usable.NO_TRIGGER)
        return self.tick()

    def hold_alt(self, held=True):
        """Alt held, or let go (the BIOS's shift flags); the lines of the Loader's next pass."""
        self.mem[usable.KEY_FLAGS] = usable.ALT if held else 0
        return self.tick()

    # ---- what the player sees ---------------------------------------------------------------------

    def labels(self):
        """The words DSCLOG2 draws over figures, {the map's thing: its label}: its slots in use, their masks
        read back (CodeFont)."""
        out = {}
        for n in range(labels.SLOTS):
            at = TAIL * 16 + LABELS + n * labels.SIZE
            slot = self.guest.read(at, labels.SIZE)
            if not slot[0]:  # (its number: 0, not shown)
                continue
            mask = slot[8:]
            letters = [sum((mask[(1 + y) * labels.ROW + x // 8] >> x % 8 & 1) << y for y in range(7))
                       for x in range(1, slot[1] - 1, 5)]
            out[struct.unpack_from("<H", slot, 6)[0]] = "".join(map(chr, letters))
        return out

    def ringed(self):
        """The enemy DSCLOG2 draws its ring under, or None: the one in HIT_TARGET, with RINGS_ON set (its
        RING_WANTED)."""
        target = self.word(targeting.TSR_TARGET)
        return target if self.word(rings.TSR_RINGS_ON) and target != targeting.NONE else None

    def palette(self):
        return self.guest.read(FAR * 16 + DAC, 768)

    def ring_colours(self):
        """DSCLOG2's RED: the colour each of the screen's colours takes under a ring."""
        return self.guest.read(FAR * 16 + RED, 256)

    def red(self):
        return rings.red_table(self.palette(), ravlog.RED_FIRST, ravlog.RED_LAST)

    def gold(self):
        return rings.gold_table(self.palette(), ravlog.RED_FIRST, ravlog.RED_LAST)

    def marked(self):
        """The things DSCLOG2 draws Alt's rings under: those its RING_TAB marks, with RINGS_ON set."""
        table = self.guest.read(FAR * 16 + RING_TAB, ravlog.RING_THINGS)  # (past them is clicknear.py's list, or foeways.py's)
        return {thing for thing, mark in enumerate(table) if mark} if self.word(rings.TSR_RINGS_ON) else set()

    def view_redrawn(self):
        """Whether the Loader has asked for the whole view to be drawn again since this was last asked
        (DSCLOG2's VIEW_REDRAW, cleared here as DSCLOG2 clears it once it has drawn)."""
        asked = self.word(ravlog.FK_VIEW_REDRAW)
        self.set_word(ravlog.FK_VIEW_REDRAW, 0)
        return bool(asked)

    def look_box(self):
        """What DSCLOG2's Look box would say: the text the Loader answered its last asking with, None while
        that is not answered."""
        if self.word(dicelog.TSR_LOOK_REPLY) != self.word(dicelog.TSR_LOOK_SEQ):
            return None
        return self._text(SEG * 16 + LOOK_TEXT, dicelog.LOOK_SIZE)

    def look_whole(self):
        """The whole description, for the dialogue window as the box closes (DSCLOG2's LOOK_FULL)."""
        return self._text(TAIL * 16 + LOOK_FULL, dicelog.LOOK_FULL_SIZE)

    def _text(self, at, size):
        return self.guest.read(at, size).split(b"\0")[0].decode("cp437")

    def header(self):
        """The combat log's header on the screen, None with no panel shown: the header of the picture DSCLOG2
        has to show (its PANEL the last one drawn, and PANEL_ON set)."""
        if not self.word(combatlog.TSR_PANEL_ON) or not self.drawn:
            return None
        top, picture = self.drawn[-1]
        shown = self.guest.read(PANEL_SEG * 16 + PANEL_OFF, len(picture))
        self.test.assertEqual(shown, combatlog.planar(picture, combatlog.PANEL_W))
        return top


class SwitchTests(unittest.TestCase):
    """A test of one of the switches: the game of start(), Shattered Lands' layout and rules back after it, and
    nothing of this machine's Loader read (its settings, its dos folder, a game's folder)."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for owner, name, value in ((launch, "SETTINGS", os.path.join(folder.name, "settings.json")),
                                   (launch, "DOS_DIR", os.path.join(folder.name, "dos")),
                                   (launch, "find_game_dir", lambda *given: None),
                                   (wotrart, "find_resources", lambda *given, **more: None)):
            patch = mock.patch.object(owner, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        for owner, name in ((game, "RULES_IN_FORCE"), (game, "BELT_IN_FORCE"), (stealth, "CLOCK"),
                            (heapcheck, "WATCH"), (icons, "COPY_OPEN")):  # (what use_settings and attach set)
            self.addCleanup(setattr, owner, name, getattr(owner, name))
        self.addCleanup(ravlog.restore_layout)

    def start(self, **settings):
        """The sequel's fight with the Loader's dice log on it, SETTINGS as saved (the rest the defaults)."""
        return Sequel(self).start(**settings)


class FullColorTests(SwitchTests):
    def test_recompiled_is_told_of_the_log_s_numbers(self):
        """The byte after Recompiled's mark is among the sequel's writable places: without it the log's numbers were shown in the
        palette's colors, bright pink and blue (2026-12-30)."""
        wotr = self.start()
        guest = wotr.log.guest
        with mock.patch.object(combatlog, "takes_colors", return_value=True):
            self.assertTrue(wotr.log._panel_ranges())
            guest.write(combatlog.COLORS_AT + len(combatlog.COLORS_READ), b"\1")
        self.assertEqual(guest.guest.read(combatlog.COLORS_AT + len(combatlog.COLORS_READ), 1), b"\1")


class HitChanceTests(SwitchTests):
    """The Options tab's "The chance to hit" (hit_chance): what the one whose turn it is needs to hit the enemy
    chosen with Tab, in the line the choice gets in the dice log and in the combat log's header."""

    def test_on_the_choice_says_the_chance_and_the_header_shows_it(self):
        play = self.start()
        self.assertEqual(play.header(), ROUND)
        self.assertEqual(play.tab(), [f"Chosen with Tab: Draxan (22 HP), needs {CHANCE} - Enter attacks it"])
        self.assertEqual(play.header(), f"Needs {CHANCE}")

    def test_off_the_choice_names_the_enemy_alone_and_the_header_keeps_the_round(self):
        play = self.start(hit_chance=False)
        self.assertEqual(play.tab(), ["Chosen with Tab: Draxan (22 HP) - Enter attacks it"])
        self.assertEqual(play.header(), ROUND)
        play.tick(dicelog.CHANCE_EVERY)  # (nor at the header's next working out)
        self.assertEqual(play.header(), ROUND)
        self.assertEqual(play.word(targeting.TSR_TARGET), DRAXAN)  # (chosen all the same: Enter attacks it)

    def test_switched_off_in_a_fight_the_header_is_the_rounds_again(self):
        """The box unticked with an enemy chosen (the window sets the dice log's switch at once): the header
        goes back to the round's line at the next pass; ticked again, the chance is back."""
        play = self.start()
        play.tab()
        play.log.hit_chance = False
        play.tick()
        self.assertEqual(play.header(), ROUND)
        play.log.hit_chance = True
        play.tick()
        self.assertEqual(play.header(), f"Needs {CHANCE}")

    def test_not_the_pointers_switch(self):
        """With the pointer's chance off, Tab's line and the header still say it."""
        play = self.start(hit_hover=False)
        self.assertEqual(play.tab(), [f"Chosen with Tab: Draxan (22 HP), needs {CHANCE} - Enter attacks it"])
        self.assertEqual(play.header(), f"Needs {CHANCE}")


class HitHoverTests(SwitchTests):
    """"The chance to hit under the pointer" (hit_hover): in a fight, on a party member's turn, the chance
    floats over the enemy the pointer is on (the sequel's pass's step hover)."""

    def test_on_the_chance_stands_over_the_enemy_under_the_pointer(self):
        play = self.start()
        self.assertEqual(play.labels(), {})
        self.assertEqual(play.point_at(DRAXAN), [])  # (a label, not a line)
        self.assertEqual(play.labels(), {DRAXAN: CHANCE})

    def test_off_nothing_over_it(self):
        play = self.start(hit_hover=False)
        play.point_at(DRAXAN)
        play.tick()
        self.assertEqual(play.labels(), {})

    def test_not_tabs_switch_nor_the_names(self):
        """Its own switch: it shows with the chance to hit for Tab and the names over figures both off."""
        play = self.start(hit_chance=False, floating_names=False)
        play.point_at(DRAXAN)
        self.assertEqual(play.labels(), {DRAXAN: CHANCE})

    def test_switched_off_while_it_shows(self):
        """The box unticked with the label up: off at the next pass; ticked again, back over the enemy."""
        play = self.start()
        play.point_at(DRAXAN)
        play.log.hit_hover = False
        play.tick()
        self.assertEqual(play.labels(), {})
        play.log.hit_hover = True
        play.tick(), play.tick()
        self.assertEqual(play.labels(), {DRAXAN: CHANCE})


class RingTests(SwitchTests):
    """"A red ring on the ground in a fight", none or under the enemy chosen with Tab (rings, "off" or
    "chosen"): DSCLOG2 draws the ring under the enemy in its HIT_TARGET only with its RINGS_ON set, in RED's
    colours."""

    def test_on_the_chosen_enemy_is_ringed_in_red(self):
        play = self.start()  # (the setting's default: "chosen")
        self.assertIsNone(play.ringed())  # (nobody chosen yet)
        play.tab()
        self.assertEqual(play.ringed(), DRAXAN)
        self.assertEqual(play.ring_colours(), play.red())
        self.assertNotEqual(play.red(), bytes(256))

    def test_off_no_ring_and_tab_chooses_all_the_same(self):
        play = self.start(rings="off")
        self.assertEqual(play.tab(), [f"Chosen with Tab: Draxan (22 HP), needs {CHANCE} - Enter attacks it"])
        self.assertIsNone(play.ringed())
        self.assertEqual(play.word(rings.TSR_RINGS_ON), 0)
        self.assertEqual(play.ring_colours(), bytes(256))  # (its colours never made)
        self.assertEqual(play.word(targeting.TSR_TARGET), DRAXAN)  # (whom Enter attacks)

    def test_switched_in_a_fight(self):
        """The Options tab's choice changed with an enemy chosen: the ring goes at the next pass, and is back
        at the pass after the choice is."""
        play = self.start()
        play.tab()
        play.log.ring_mode = rings.OFF
        play.tick()
        self.assertIsNone(play.ringed())
        play.log.ring_mode = rings.ONLY_CHOSEN
        play.tick()
        self.assertEqual(play.ringed(), DRAXAN)

    def test_switched_on_in_a_fight_started_with_it_off(self):
        play = self.start(rings="off")
        play.tab()
        play.log.ring_mode = rings.ONLY_CHOSEN
        play.tick()
        self.assertEqual(play.ringed(), DRAXAN)
        self.assertEqual(play.ring_colours(), play.red())

    def test_off_alts_gold_rings_still_show(self):
        """The ring's switch is the fight's ring's alone: with it off, Alt's gold rings show out of a fight,
        and go when Alt is let go."""
        play = self.start(rings="off")
        play.leave_fight()
        play.hold_alt()
        self.assertEqual(play.marked(), {DRAXAN, CHEST})
        self.assertEqual(play.ring_colours(), play.gold())
        play.hold_alt(False)
        play.tick()
        self.assertEqual(play.marked(), set())
        self.assertEqual(play.word(rings.TSR_RINGS_ON), 0)


class LookBoxTests(SwitchTests):
    """"What hurts a monster (the Look box)" (monster_info): DSCLOG2 asks the Loader about a creature looked at
    in a fight only with its LOOK_ON set; the Loader answers with the box's short lines, and the whole
    description for the window the box's closing shows."""

    def test_on_the_box_gets_the_monsters_lines(self):
        play = self.start()
        self.assertEqual(play.word(dicelog.TSR_LOOK_ON), 1)
        self.assertEqual(play.look_at(DRAXAN), ["Look: Draxan: HP 22/22, AC 4, THAC0 17.", "    Immune to fire."])
        self.assertEqual(play.look_box(), "HP 22/22 AC 4|THAC0 17|IMM FIRE")
        self.assertEqual(play.look_whole(), "Draxan: HP 22/22, AC 4, THAC0 17. Immune to fire.")

    def test_off_dsclog2_is_told_not_to_ask(self):
        """Saved off: attaching clears LOOK_ON, though an earlier Loader with the box on left it set in this
        DOSBox, so the game's own Look box stays."""
        play = Sequel(self)
        play.set_word(dicelog.TSR_LOOK_ON, 1)
        play.start(monster_info=False)
        self.assertEqual(play.word(dicelog.TSR_LOOK_ON), 0)

    def test_off_nothing_is_answered(self):
        """And were it asked all the same, the Loader says nothing and writes nothing for the box."""
        play = self.start(monster_info=False)
        self.assertEqual(play.look_at(DRAXAN), [])
        self.assertIsNone(play.look_box())
        self.assertEqual((play.word(dicelog.TSR_LOOK_REPLY), play.look_whole()), (0, ""))
        self.assertEqual(play.word(dicelog.TSR_LOOK_ON), 0)

    def test_switched_in_a_fight(self):
        """The box unticked while playing (the window's set_monster_info): LOOK_ON cleared at once; ticked
        again, set, and the next look answered."""
        play = self.start()
        play.log.set_monster_info(False)
        self.assertEqual(play.word(dicelog.TSR_LOOK_ON), 0)
        self.assertEqual(play.look_at(DRAXAN), [])
        self.assertIsNone(play.look_box())
        play.log.set_monster_info(True)
        self.assertEqual(play.word(dicelog.TSR_LOOK_ON), 1)
        play.look_at(DRAXAN)
        self.assertEqual(play.look_box(), "HP 22/22 AC 4|THAC0 17|IMM FIRE")


class FloatingNamesTests(SwitchTests):
    """"Names over figures" (floating_names): a spell's name over its caster as it is cast, "Miss" over
    whoever an attack missed."""
    SPELLS = ["Armor", "Magic Missile"]

    def start(self, **settings):
        play = super().start(**settings)
        play.log.game.spell_names = self.SPELLS  # (the sequel's, read from its RESOURCE.GFF at attach)
        return play

    def test_on_a_spells_name_floats_over_its_caster(self):
        play = self.start()
        play.cast(MIRA, DRAXAN, 1)
        self.assertEqual(play.labels(), {MIRA: "Magic Missile"})
        play.tick(labels.SHOW_FOR)  # (its time up: taken off)
        self.assertEqual(play.labels(), {})

    def test_on_a_miss_floats_over_the_missed(self):
        play = self.start()
        play.log._float(DRAXAN, labels.MISS, labels.MISS_INK, play.now)  # (as a missed attack's line does)
        self.assertEqual(play.labels(), {DRAXAN: "Miss"})

    def test_off_nothing_floats(self):
        play = self.start(floating_names=False)
        play.cast(MIRA, DRAXAN, 1)
        play.log._float(DRAXAN, labels.MISS, labels.MISS_INK, play.now)
        self.assertEqual(play.labels(), {})

    def test_off_the_pointers_chance_and_alts_names_still_show(self):
        """The switch is the floating names' alone: the chance under the pointer and the names Alt shows have
        their own."""
        play = self.start(floating_names=False)
        play.point_at(DRAXAN)
        self.assertEqual(play.labels(), {DRAXAN: CHANCE})
        play.leave_fight()
        play.hold_alt()
        self.assertEqual(play.labels(), {DRAXAN: "Draxan", CHEST: "Chest"})

    def test_switched_off_while_a_name_is_up(self):
        """The box unticked with a name showing: taken off at the next pass, not left for its time."""
        play = self.start()
        play.cast(MIRA, DRAXAN, 1)
        play.log.floating_names = False
        play.tick(0.1)
        self.assertEqual(play.labels(), {})


class ShowUsableTests(SwitchTests):
    """"Showing what can be used" (show_usable): Alt held on the map, out of a fight, puts a gold ring under
    everything a click does something with, and their names over those nearest the pointer."""

    def test_on_alt_rings_and_names_what_can_be_used(self):
        play = self.start()
        play.leave_fight()
        self.assertEqual((play.marked(), play.labels()), (set(), {}))  # (nothing until Alt is held)
        play.view_redrawn()
        play.hold_alt()
        self.assertEqual(play.marked(), {DRAXAN, CHEST})
        self.assertEqual(play.ring_colours(), play.gold())
        self.assertNotEqual(play.gold(), play.red())
        self.assertEqual(play.labels(), {DRAXAN: "Draxan", CHEST: "Chest"})
        self.assertTrue(play.view_redrawn())  # (the view drawn again, with the rings)

    def test_on_alt_let_go_takes_them_off(self):
        play = self.start()
        play.leave_fight()
        play.hold_alt()
        play.view_redrawn()
        play.hold_alt(False)
        self.assertEqual(play.guest.read(FAR * 16 + RING_TAB, ravlog.RING_THINGS), bytes(ravlog.RING_THINGS))
        self.assertEqual(play.ring_colours(), play.red())  # (the fight's ring's colours again)
        self.assertTrue(play.view_redrawn())  # (and the view without the rings)
        play.tick(labels.NAME_FOR)
        self.assertEqual(play.labels(), {})

    def test_switched_off_with_alt_held(self):
        """The box unticked while Alt is down: the rings and the names go as if it were let go."""
        play = self.start()
        play.leave_fight()
        play.hold_alt()
        play.log.show_usable = False
        play.tick()
        self.assertEqual(play.guest.read(FAR * 16 + RING_TAB, ravlog.RING_THINGS), bytes(ravlog.RING_THINGS))
        play.tick(labels.NAME_FOR)
        self.assertEqual(play.labels(), {})


class RestartTests(SwitchTests):
    """The game started again inside the same DOSBox while the Loader stays open: the same dice log attaches
    again, to a DSCLOG2 loaded anew, and the rings show as they did before (their switches on, the defaults)."""

    def test_the_red_ring_shows_after_the_game_is_started_again(self):
        play = self.start()
        play.tab()
        self.assertEqual(play.ringed(), DRAXAN)
        play.restart()
        play.tab()
        self.assertEqual(play.ringed(), DRAXAN)
        self.assertEqual(play.ring_colours(), play.red())

    def test_alts_gold_rings_show_after_the_game_is_started_again(self):
        play = self.start()
        play.restart()
        play.leave_fight()
        play.hold_alt()
        self.assertEqual(play.marked(), {DRAXAN, CHEST})
        self.assertEqual(play.ring_colours(), play.gold())

    def test_the_combat_log_shows_after_the_game_is_started_again(self):
        """In a fight with the combat log shown: the new helper's PANEL_ON is 0, and the panel kept that it had
        last written 1 (to the old one), so it wrote nothing and the panel never showed again."""
        play = self.start()
        self.assertIsNotNone(play.header())
        play.restart()
        self.assertIsNotNone(play.header())

    def test_l_pressed_before_the_game_is_started_again_doesnt_hide_the_log(self):
        """L pressed in the game left behind: the new helper counts its presses from 0, and the panel took the
        step down from the old count for a press of L, hiding itself."""
        play = self.start()
        play.set_word(combatlog.TSR_KEYS, 2)  # (L twice: hidden and shown again)
        play.log._panel.open = True
        play.tick()
        play.log._panel.open = True
        play.restart()
        self.assertTrue(play.log._panel.open)
        self.assertIsNotNone(play.header())

    def test_dust_after_the_game_is_started_again(self):
        """SL's dust on the sequel's helper: DUST_ON set with LIGHT made from the palette, each time DSCLOG2's count
        of palette changes moves. The new helper's count was the old one's (it has read the palette once), so the
        log kept its LIGHT as made and never set the new helper's DUST_ON."""
        play = self.start()
        play.set_word(ravlog.DUST_SIG, ravlog.DUST_SIG_WORD)
        play.tick(1)
        self.assertEqual(play.word(ravlog.DUST_ON), 1)
        play.restart()
        play.set_word(ravlog.DUST_SIG, ravlog.DUST_SIG_WORD)
        play.tick(1)
        self.assertEqual(play.word(ravlog.DUST_ON), 1)

    def test_alts_rings_are_marked_again_when_they_were_up_as_the_game_went(self):
        """Alt down as the game is started again (held, or read as held after Alt+Tab): the new helper's
        table and colours are written for the marks that were up in the old one."""
        play = self.start()
        play.leave_fight()
        play.hold_alt()
        play.restart()
        play.tick()
        self.assertEqual(play.marked(), {DRAXAN, CHEST})
        self.assertEqual(play.ring_colours(), play.gold())
        self.assertEqual(play.labels(), {DRAXAN: "Draxan", CHEST: "Chest"})


if __name__ == "__main__":
    unittest.main()
