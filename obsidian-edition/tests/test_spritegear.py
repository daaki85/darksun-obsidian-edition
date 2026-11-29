"""Weapons drawn in a party member's hands on their map sprite."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import spritegear as sg
from dsloader import spriteparts as sp
import test_spriteparts
from test_spriteparts import rows

SWORD, CLUB, SHIELD, POLEARM, BOW = 63, 18, 4, 19, 1
METAL, WOOD, BONE = 4, 0, 1
PAD = 10


def drawn(before, after):
    """The pixels ARMED added: {(x, y): colour}."""
    old = sg.padded(before, PAD)
    return {(x, y): q for y, r in enumerate(after) for x, q in enumerate(r) if q != old[y][x]}


class WeaponTests(unittest.TestCase):
    def test_polearm_turns_at_the_hand_to_keep_its_point_in_the_picture(self):
        hand = (18, 1)
        size = (26, 33)
        shape, scale, raised = sg.POLEARM, 1.35, 275
        fitted = sg.fit_weapon_angle(hand, raised, shape, scale, size, True)
        self.assertNotEqual(fitted, raised)
        pixels = {(hand[0] + x, hand[1] + y) for x, y, *_ in sg._weapon_pixels(shape, fitted, scale)}
        self.assertIn(hand, pixels)
        self.assertTrue(all(-sg.COMBAT_MARGIN <= x < size[0] + sg.COMBAT_MARGIN
                            and -sg.COMBAT_MARGIN <= y < size[1] for x, y in pixels))
        self.assertEqual(sg.fit_weapon_angle(hand, fitted, shape, scale, size, True), fitted)

    def test_the_dwarf_axe_head_meets_its_haft_after_rotation(self):
        for shape, angle in ((sg.AXE, 115), (sg.GREAT_AXE, 285), (sg.GREAT_AXE, 0)):
            ink = {(x, y) for x, y, *_ in sg._weapon_pixels(shape, angle, 0.9)}
            reached = {(0, 0)}
            pending = list(reached)
            for x, y in pending:
                adjacent = {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
                joined = (adjacent & ink) - reached
                reached.update(joined)
                pending.extend(joined)
            self.assertEqual(ink, reached, (shape, angle))

    def test_every_weapon_has_a_shape(self):
        """Every weapon type (the game's and the Loader's, as specialization sorts them) is drawn
        in the hand: a new warrior's bone short sword was drawn as nothing."""
        from dsloader import specialize
        missing = sorted(t for t in specialize.KIND_OF_TYPE if t not in sg.WEAPON_SHAPES)
        self.assertEqual(missing, [])
        before = rows()
        from dsloader import game
        new = drawn(before, sg.armed(before, 2095, 0, True, {"right": (game.BONE_SHORT_SWORD_TYPE, METAL)}, PAD))
        self.assertTrue(new)

    def test_blade_lengths_and_pick_follow_the_equipped_kind(self):
        from dsloader import game
        body = rows()
        def right_hand(kind, material=METAL):
            return drawn(body, sg.armed(body, 2095, 0, True, {"right": (kind, material)}, PAD))
        dagger, short, long = (right_hand(k) for k in (game.METAL_DAGGER_TYPE, game.METAL_SHORT_SWORD_TYPE, SWORD))
        self.assertLess(len(dagger), len(short))
        self.assertLess(len(short), len(long))
        self.assertEqual(right_hand(97), long)  # Hornblade is a long sword.
        stone = right_hand(112, 2)
        metal = right_hand(game.METAL_PICK_TYPE)
        self.assertEqual(set(stone), set(metal))
        self.assertNotEqual(stone, metal)
        self.assertNotEqual(set(metal), set(right_hand(POLEARM)))
        self.assertTrue(set(metal.values()) & set(sg.MATERIAL_COLOURS[WOOD]))

    def test_magic_on_a_partly_hidden_mace_stays_on_the_visible_head(self):
        # A foreground figure covers the lit face. One dark tip and the wooden
        # grip remain. Moving the figure over the tip should hide the last glint.
        body = [[0] * 12 for _ in range(7)]
        for x in range(1, 6):
            body[3][x] = None
        body[3][9] = None
        for visible in (True, False):
            with self.subTest(visible=visible):
                body[3][9] = None if visible else 0
                canvas = [r[:] for r in body]
                sg.draw_weapon(canvas, body, (2, 3), 0, sg.MACE, sg.MATERIAL_COLOURS[METAL],
                               True, glint=True, shine=sg.GLOWS[sg.BLUE_GLOW])
                glints = {(x, y) for y, row in enumerate(canvas) for x, value in enumerate(row)
                          if value in sg.GLOWS[sg.BLUE_GLOW]}
                self.assertEqual(glints, {(9, 3)} if visible else set())

    def test_sword_in_the_right_hand(self):
        """In a fight, facing the viewer: from the hand, in metal."""
        before = rows()
        new = drawn(before, sg.armed(before, 2095, 0, True, {"right": (SWORD, METAL)}, PAD))
        self.assertTrue(new)
        self.assertTrue(set(new.values()) <= set(sg.MATERIAL_COLOURS[METAL]))

    def test_stowed_blade_shines_on_fittings_and_retains_the_leather_between(self):
        body = [[None] * 16 for _ in range(8)]
        plain, enchanted = [r[:] for r in body], [r[:] for r in body]
        for canvas, glint in ((plain, False), (enchanted, True)):
            sg.draw_weapon(canvas, body, (3, 3), 0, sg.SWORD, sg.MATERIAL_COLOURS[METAL],
                           False, glint=glint, shine=sg.GLOWS[sg.GREEN_GLOW], sheath=True)
        self.assertEqual([plain[3][5], plain[3][6]], [206, 205])
        self.assertEqual(plain[3][5:11], enchanted[3][5:11])
        self.assertIn(enchanted[3][4], sg.GLOWS[sg.GREEN_GLOW])
        self.assertIn(enchanted[3][11], sg.GLOWS[sg.GREEN_GLOW])

    def test_sheathed_at_the_hip(self):
        """Walking, a sword is worn at the belt on its hand's side: the hilt above the waist, the
        rest hanging down, and nothing out at the hand."""
        before = rows()
        new = drawn(before, sg.armed(before, 2095, 0, False, {"right": (SWORD, METAL)}, PAD))
        p = sp.find(before, 2095, 0)
        hx, _ = p.hands["right"]
        middle = (p.head.left + p.head.right) / 2
        self.assertTrue(new)
        self.assertTrue(any(y <= p.waist + PAD for _, y in new))  # (the hilt)
        self.assertGreater(sum(1 for _, y in new if y > p.waist + PAD + 1), len(new) // 2)
        self.assertTrue(all(x - PAD < middle + 1 for x, _ in new))  # (that side)
        self.assertNotIn((hx + PAD, p.hands["right"][1] + PAD), new)

    def test_material(self):
        before = rows()
        new = drawn(before, sg.armed(before, 2095, 0, False, {"right": (CLUB, WOOD)}, PAD))
        self.assertTrue(set(new.values()) <= set(sg.MATERIAL_COLOURS[WOOD]))

    def test_two_handed_upright(self):
        """A polearm is carried upright: most of it above the hand."""
        before = rows()
        new = drawn(before, sg.armed(before, 2095, 0, False, {"right": (POLEARM, BONE)}, PAD))
        hy = sp.find(before, 2095, 0).hands["right"][1] + PAD
        self.assertGreater(sum(1 for _, y in new if y < hy), sum(1 for _, y in new if y > hy))

    def test_shield_on_the_other_arm(self):
        before = rows()
        new = drawn(before, sg.armed(before, 2095, 0, False, {"left": (SHIELD, 5)}, PAD))
        hx, _ = sp.find(before, 2095, 0).hands["left"]
        self.assertTrue(new)
        self.assertTrue(all(abs(x - (hx + PAD)) <= 4 for x, _ in new))  # (about 7 wide, on the forearm)
        self.assertGreaterEqual(len(new), 40)

    def test_named_blades(self):
        """Kreenfang's blades in the green the game cycles (its icon's), its shaft bone; a plain gythka all bone."""
        before = rows()
        plain = drawn(before, sg.armed(before, 2095, 0, True, {"right": (44, BONE)}, PAD))
        named = drawn(before, sg.armed(before, 2095, 0, True, {"right": (44, BONE, "Kreenfang")}, PAD))
        self.assertTrue(set(plain.values()) <= set(sg.MATERIAL_COLOURS[BONE]))
        self.assertTrue(set(named.values()) & set(sg.GLOWS[sg.GREEN_GLOW]))
        self.assertFalse(set(named.values()) & set(sg.FLAME))
        self.assertTrue(set(named.values()) & set(sg.MATERIAL_COLOURS[BONE]))
        self.assertEqual(set(plain), set(named))  # (the same shape)

    def test_spell_weapons(self):
        """Shillelagh drawn whole in the fire colours the game cycles, as the Flame Blade, and
        Spiritual Hammer in the blue (their icons'), whatever their material."""
        before = rows()
        for item_type, glow in ((28, sg.FIRE_GLOW), (30, sg.BLUE_GLOW), (29, sg.FIRE_GLOW)):
            with self.subTest(item_type=item_type):
                new = drawn(before, sg.armed(before, 2095, 0, True, {"right": (item_type, WOOD, sg.MAGIC, glow)}, PAD))
                lit = [q for q in new.values() if q in sg.GLOWS[glow]]
                self.assertGreater(len(lit), len(new) // 2)  # (a mace's handle stays wood)
        self.assertEqual(sg.SPELL_WEAPONS, {28: sg.FIRE_GLOW, 30: sg.BLUE_GLOW})

    def test_side_shield_past_the_chest(self):
        """Walking from the side, the shield on the far arm shows past the front of the chest."""
        body = [[None] * 12 for _ in range(20)]
        for y in range(2, 18):
            for x in range(3, 8):
                body[y][x] = 146
        parts = sp.Parts(sp.SIDE, None, set(), (4, 3, 7), {}, 12, [], 19)
        x, y = sg.side_shield(body, parts)
        self.assertGreater(x, 7)  # (forward of the chest, which ends at 7)
        out = [list(r) for r in body]
        sg.draw_shield(out, body, (x, y), sg.SIDE_FAR, sg.MATERIAL_COLOURS[WOOD], True)
        shown = {(cx, cy) for cy, r in enumerate(out) for cx, q in enumerate(r) if q != body[cy][cx]}
        self.assertTrue(shown)
        self.assertTrue(all(cx > 7 for cx, _ in shown))  # (behind the body: only past it)

    def test_fight_shield_by_hand(self):
        """In a fight, a shield where it is set by hand for the frame; and one even where the frame
        shows no second hand (behind the body, at the chest, on the side away from the swing)."""
        before = rows()
        sg.SHIELD_SPOTS[(2095, 1)] = (3, 12, False)
        try:
            new = drawn(before, sg.armed(before, 2095, 1, True, {"left": (SHIELD, 5)}, PAD))
        finally:
            del sg.SHIELD_SPOTS[(2095, 1)]
        self.assertTrue(new)
        self.assertTrue(all(abs(x - (3 + PAD)) <= 4 for x, _ in new))
        p = sp.parts(before, 2095, 1, True)
        spot = sg.fight_shield(before, 2095, 1, p, (99, 0))  # (a swing far off: no other arm near)
        self.assertIsNotNone(spot)

    def test_nothing_in_the_bow_frames(self):
        """The game draws the bow there itself."""
        before = rows()
        for frame in sp.BOW_FRAMES:
            self.assertEqual(drawn(before, sg.armed(before, 2095, frame, True, {"right": (SWORD, METAL)}, PAD)), {})

    def test_missile_weapons_not_drawn_in_hand(self):
        before = rows()
        self.assertEqual(drawn(before, sg.armed(before, 2095, 0, False, {"right": (BOW, WOOD)}, PAD)), {})

    def test_behind_the_body(self):
        """A grip marked behind leaves the body's pixels alone."""
        before = rows()
        sg.MODEL_GRIPS[(2095, True, 0)] = {"right": (0, True)}  # (pointing right, across the body)
        try:
            new = drawn(before, sg.armed(before, 2095, 0, True, {"right": (SWORD, METAL)}, PAD))
        finally:
            del sg.MODEL_GRIPS[(2095, True, 0)]
        old = sg.padded(before, PAD)
        self.assertTrue(new)
        self.assertTrue(all(old[y][x] is None for x, y in new))

    def test_bow_and_quiver_on_the_back(self):
        """From behind, over the back; from the front, behind the body but for the strap across the
        chest; in the bow frames (the game's bow in the hands) only the quiver."""
        before = rows()
        old = sg.padded(before, PAD)
        carried = {"missile": (BOW, WOOD), "ammo": (62, WOOD)}
        back = drawn(before, sg.armed(before, 2095, 1, False, carried, PAD))
        self.assertTrue(set(sg.STAVE) & set(back.values()))
        self.assertTrue(any(old[y][x] is not None for x, y in back))  # (over the back)
        front = drawn(before, sg.armed(before, 2095, 0, False, carried, PAD))
        on_body = {p: c for p, c in front.items() if old[p[1]][p[0]] is not None}
        self.assertTrue(on_body)
        self.assertEqual(set(on_body.values()), {sg.QUIVER[0]})  # (only the strap)
        shooting = drawn(before, sg.armed(before, 2095, sp.BOW_FRAMES[1], True, carried, PAD))
        self.assertTrue(shooting)
        self.assertFalse(set(sg.STAVE[1:]) & set(shooting.values()) - set(sg.QUIVER))

    def test_armour_recolours_the_clothes(self):
        """Body armour draws nothing: the model's own clothing changes colour, the rest as it was.
        The chest piece: clothing above the waist; the black outline stays."""
        before = rows()
        new = drawn(before, sg.armed(before, 2095, 0, False, {}, PAD, armour=(88,)))
        p = sp.find(before, 2095, 0)
        old = sg.padded(before, PAD)
        self.assertTrue(new)
        self.assertTrue(set(new.values()) <= set(sg.METAL_SHADES))
        self.assertTrue(all(old[y][x] in sg.CLOTHES[2095] for x, y in new))  # (only clothing)
        self.assertTrue(all(y <= p.waist + PAD for _, y in new))
        for x, y in new:  # (black only inside the outline)
            self.assertTrue(all(old[y + dy][x + dx] is not None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))))

    def test_each_piece_its_part(self):
        """Leg armour: the clothing below the waist only; arm armour: by the hands only."""
        before = rows()
        p = sp.find(before, 2095, 0)
        legs = drawn(before, sg.armed(before, 2095, 0, False, {}, PAD, armour=(26,)))
        self.assertTrue(legs)
        self.assertTrue(all(y > p.waist + PAD for _, y in legs))
        arms = drawn(before, sg.armed(before, 2095, 0, False, {}, PAD, armour=(25,)))
        for x, y in arms:
            self.assertTrue(any(abs(x - PAD - hx) <= 2 and hy - 4 <= y - PAD <= hy + 1 for hx, hy in p.hands.values()))

    def test_never_the_hair(self):
        """Dark strands in the hair, in the clothes' own colours, stay as they are."""
        strands = list(test_spriteparts.FIGURE)
        strands[1] = ".....hhkhhh....."
        strands[2] = ".....hkkssh....."
        before = rows(strands)
        new = drawn(before, sg.armed(before, 2095, 0, False, {}, PAD, armour=(88,)))
        self.assertNotIn((7 + PAD, 1 + PAD), new)
        self.assertNotIn((6 + PAD, 2 + PAD), new)

    def test_armour_keeps_a_models_own_cloak(self):
        cloak = [line.replace("k", "c") for line in test_spriteparts.FIGURE]
        colours = dict(test_spriteparts.COLOURS, c=55)
        before = [[colours[ch] for ch in line] for line in cloak]
        self.assertEqual(drawn(before, sg.armed(before, 2099, 0, False, {}, PAD, armour=(6,))), {})

    def test_circlet(self):
        """A helm is a band at the brow blended into the head, the face below it as it was; the
        bone helm's low spikes above the band; no helm on a thri-kreen."""
        before = rows()
        p = sp.find(before, 2095, 0)
        new = drawn(before, sg.armed(before, 2095, 0, False, {"helm": (sg.game.BONE_HELM_TYPE, 1)}, PAD))
        self.assertTrue(new)
        self.assertTrue(set(new.values()) <= set(sg.HELM_COLOURS[sg.SPIKES]))
        self.assertTrue(all(y <= p.head.brow + 1 + PAD for _, y in new))  # (nothing on the face)
        self.assertTrue(any(y < p.head.brow + PAD for _, y in new))  # (the spikes)
        self.assertEqual(drawn(before, sg.armed(before, sp.KREEN, 0, False, {"helm": (5, 5)}, PAD)), {})

    def test_cloak_from_her_template(self):
        """A cloak of hers (a frame's green pixels) fitted to the wearer: from behind over the back
        but not the hair, from the shoulders down, in the cloak's colours; her own cloak recoloured."""
        her = [line.replace("k", "c") for line in test_spriteparts.FIGURE]
        her_rows = [[dict(test_spriteparts.COLOURS, c=54)[ch] for ch in line] for line in her]
        template = sg.cloak_template(her_rows, sg.CLOAK_MODEL, 1, False)
        self.assertIsNotNone(template)
        before = rows()
        p = sp.find(before, 2095, 1)
        new = drawn(before, sg.armed(before, 2095, 1, False, {"cloak": (65, 5)}, PAD, cloak=template))
        self.assertTrue(new)
        self.assertTrue(set(new.values()) <= set(sg.CLOAK_COLOURS[65]))
        head = {(x + PAD, y + PAD) for y in range(p.head.top, p.shoulders[0]) for x in range(p.head.left, p.head.right + 1)}
        self.assertFalse(({(x + PAD, y + PAD) for x, y in p.hair} | head) & set(new))  # (up to the hair, not over it)
        own = drawn(her_rows, sg.armed(her_rows, sg.CLOAK_MODEL, 1, False, {"cloak": (65, 5)}, PAD))
        self.assertTrue(own and set(own.values()) <= set(sg.CLOAK_COLOURS[65]))
        self.assertEqual(drawn(her_rows, sg.armed(her_rows, sg.CLOAK_MODEL, 1, False, {}, PAD)), {})

    def test_boots_and_belt(self):
        """Boots recolour the feet and shins, a belt a row at the waist; the outline stays."""
        before = rows()
        p = sp.find(before, 2095, 0)
        old = sg.padded(before, PAD)
        boots = drawn(before, sg.armed(before, 2095, 0, False, {"boots": (68, 5)}, PAD))
        self.assertTrue(boots)
        self.assertTrue(set(boots.values()) <= set(sg.BOOTS[68]))
        self.assertTrue(all(y > p.waist + PAD for _, y in boots))
        self.assertTrue(all(old[y][x] is not None for x, y in boots))  # (nothing added)
        belt = drawn(before, sg.armed(before, 2095, 0, False, {"belt": (35, 5)}, PAD))
        self.assertTrue(belt)
        self.assertEqual({y for _, y in belt}, {p.waist + PAD})
        self.assertIn(sg.BUCKLE, belt.values())

    def test_tables(self):
        self.assertEqual(len(sg.WALK_GRIPS), sp.WALK_FRAMES)
        self.assertEqual(len(sg.COMBAT_POSES), sp.COMBAT_FRAMES)
        for frame in sp.BOW_FRAMES + (sp.DEAD_FRAME,):
            self.assertIsNone(sg.COMBAT_POSES[frame])
        stable = lambda c: c == 254 or 16 <= c <= 79 or 128 <= c <= 222  # (only colours no region changes)
        for colours in sg.MATERIAL_COLOURS.values():
            self.assertTrue(all(map(stable, colours)))
        for _, shades, _ in sg.ARMOUR.values():
            self.assertTrue(all(map(stable, shades)))
        self.assertEqual(sorted(sg.CLOTHES), sorted(m for m in sp.MODELS if m != sp.KREEN))



class OutfitFixTests(unittest.TestCase):
    """The class outfits' hand-set placements as tables (the code audit's S4): PART_FIXES, GRIP_FIXES,
    CARRY_FIXES. (Every outfit picture was hashed before and after the move, 88,090 of them: the same.)"""

    def test_grip_fixes(self):
        found = (10, True)
        self.assertEqual(sg.fixed_grip(found, 2095, 3, True, "right", sg.SWORD, False), found)  # (none for it)
        self.assertEqual(sg.fixed_grip(found, 2095, 1, True, "left", sg.CAHULAKS, False), (330, False))
        self.assertEqual(sg.fixed_grip(found, 2095, 1, True, "left", sg.CAHULAKS, True), (332, False))
        self.assertEqual(sg.fixed_grip(found, 2095, 1, True, "left", sg.SHIELD, False), found)
        self.assertEqual(sg.fixed_grip(found, 2059, 12, True, "right", sg.SWORD, False), (160, True))  # (its own side)
        self.assertIsNone(sg.fixed_grip(None, 2059, 12, True, "right", sg.SWORD, False))  # (none found: none)
        self.assertEqual(sg.fixed_grip(None, 2053, 12, True, "right", sg.SHIELD, False), (150, False))
        self.assertEqual(sg.fixed_grip(found, 2099, 6, False, "left", sg.STAFF, False), (52, False))
        self.assertEqual(sg.fixed_grip(found, 2099, 6, False, "left", sg.SWORD, False), found)

    def test_part_and_carry_fixes(self):
        for (model, combat, frame), fields in sg.PART_FIXES.items():
            self.assertTrue(set(fields) <= set(sp.Parts._fields), (model, combat, frame))
        self.assertEqual(sg.PART_FIXES[2059, True, 11]["head"].top, 3)
        self.assertEqual(sg.PART_FIXES[2061, True, 11]["head"].top, 4)
        self.assertEqual(sg.carried((90, True), 2053, 11, sg.MACE), (130, True))
        self.assertEqual(sg.carried((90, True), 2055, 11, sg.STAFF), (315, False))
        self.assertEqual(sg.carried((90, True), 2095, 11, sg.MACE), (90, True))

if __name__ == "__main__":
    unittest.main()
