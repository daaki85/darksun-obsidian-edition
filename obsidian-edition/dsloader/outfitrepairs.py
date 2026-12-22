"""Repairs by the pixel to the class outfits (classoutfits.py), laid on after their layers.

SPOTS are for every outfit of a figure: specks of the game's own picture that no outfit painted over (a white dot,
a grey bead of an old bracelet) and pixels several outfits left empty. A spot is repaired only where the outfit
holds what the table says is wrong there, so a kit that covers it keeps its own paint.
PATCHES are for the outfits named: holes in a tunic, and scraps of a cloak that hang from nothing.

Points are (x, y) in the game's own picture, as an outfit's regions are; a scrap can stand left of it or above it.
"""
WALK, FIGHT = False, True
OWN, CLEAR = None, 255  # what a layer holds: the game's own pixel shows, or nothing does
LEGS = 4  # (classoutfits.LEGS: worn leg armour covers the patch as it does the tunic round it)

# (model, combat, frame): {(x, y): (what the outfit holds there, its paint)}
SPOTS = {
    # The halfling woman: white dots in the game's pictures.
    (2070, WALK, 5): {(17, 8): (OWN, 146)},
    (2070, WALK, 7): {(11, 10): (OWN, 129)},
    (2070, WALK, 14): {(4, 8): (OWN, 129)},
    (2070, FIGHT, 2): {(4, 3): (OWN, 134)},
    (2070, FIGHT, 3): {(12, 5): (OWN, 146)},
    (2070, FIGHT, 7): {(0, 20): (OWN, 134)},
    (2070, FIGHT, 12): {(1, 2): (OWN, 129), (3, 12): (OWN, 134)},
    # The halfling man: a grey bead of his bracelets.
    (2068, FIGHT, 1): {(16, 10): (OWN, 134)},
    (2068, FIGHT, 2): {(7, 13): (OWN, 134)},
    (2068, FIGHT, 3): {(9, 5): (OWN, 134)},
    (2068, FIGHT, 4): {(10, 4): (OWN, 134)},
    (2068, FIGHT, 6): {(16, 8): (OWN, 134)},
    (2068, FIGHT, 11): {(15, 8): (OWN, 134)},
    (2068, FIGHT, 13): {(12, 8): (OWN, 134)},
    # The half-giants: the studs of a bracer on the wrist that holds the bow, and on the woman's raised one.
    (2072, FIGHT, 11): {(27, 12): (OWN, 147), (29, 12): (OWN, 147), (26, 13): (OWN, 146), (27, 13): (OWN, 131),
                        (28, 13): (OWN, 146), (29, 13): (OWN, 131), (26, 14): (OWN, 146), (27, 14): (OWN, 134),
                        (28, 14): (OWN, 146), (29, 14): (OWN, 134), (28, 15): (OWN, 88)},
    (2074, FIGHT, 11): {(27, 12): (OWN, 147), (29, 12): (OWN, 147), (26, 13): (OWN, 146), (27, 13): (OWN, 131),
                        (28, 13): (OWN, 146), (29, 13): (OWN, 131), (26, 14): (OWN, 146), (27, 14): (OWN, 134),
                        (28, 14): (OWN, 146), (29, 14): (OWN, 134)},
    (2074, FIGHT, 2): {(6, 0): (OWN, CLEAR), (8, 0): (OWN, CLEAR)},
    (2074, FIGHT, 10): {(15, 31): (OWN, 129), (16, 31): (134, 146)},  # (a hole in the bare thigh, and its rim)
    # The half-elf woman: a hole in her neck.
    (307, WALK, 12): {(13, 6): (CLEAR, 146)},
    # The human woman: two pixels of a bare calf that her picture's black cloak behind them turned black.
    (2099, WALK, 1): {(13, 20): (133, 146), (14, 21): (134, 129)},
}

_FIGHTERS = ("Fighter", "Fighter/Psionicist", "Fighter/Thief", "Fighter/Psionicist/Thief")
# (model, combat, frame): (the outfits, the part of the body or None, {(x, y): its paint})
PATCHES = {
    # The dwarves' Fighter tunic: the ground showed through its hem.
    (2055, WALK, 0): (_FIGHTERS, LEGS, {(7, 14): 89}),
    (2055, WALK, 3): (_FIGHTERS, LEGS, {(11, 13): 207, (6, 14): 89, (9, 14): 17}),
    (2055, WALK, 4): (_FIGHTERS, LEGS, {(6, 12): 207}),
    (2055, FIGHT, 9): (_FIGHTERS, LEGS, {(7, 13): 17, (7, 14): 17}),
    (2055, FIGHT, 11): (_FIGHTERS, LEGS, {(10, 16): 89}),
    (2055, FIGHT, 13): (_FIGHTERS, LEGS, {(4, 4): 17}),
    (2053, WALK, 3): (_FIGHTERS, LEGS, {(9, 14): 17}),
    (2053, FIGHT, 9): (_FIGHTERS, LEGS, {(7, 13): 17, (7, 14): 17}),
    # The human man's Druid cape: a loop of single pixels in the air behind his shoulder.
    (2095, WALK, 2): (("Druid",), None, dict.fromkeys(((-2, 9), (-1, 9), (-3, 10)), CLEAR)),
    (2095, WALK, 11): (("Druid",), None, dict.fromkeys(((-1, 9), (0, 9), (-2, 10)), CLEAR)),
    (2095, WALK, 12): (("Druid",), None, dict.fromkeys(((1, 9), (2, 9), (0, 10)), CLEAR)),
    (2095, WALK, 13): (("Druid",), None, dict.fromkeys(((-1, 8), (0, 8), (-2, 9), (1, 9)), CLEAR)),
    (2095, WALK, 14): (("Druid",), None, dict.fromkeys(((1, 9), (2, 9), (0, 10)), CLEAR)),
    (2095, FIGHT, 7): (("Druid",), None, dict.fromkeys(((2, 9), (3, 9), (1, 10), (2, 11), (3, 11), (3, 12)), CLEAR)),
    # The human woman's Psionicist wrap: what was left of the cloak it took the place of.
    (2099, FIGHT, 6): (("Psionicist",), None, dict.fromkeys(
        ((7, 15), (8, 15), (7, 16), (8, 16), (7, 17), (8, 17), (8, 18), (9, 18)), CLEAR)),
    (2099, FIGHT, 11): (("Psionicist",), None, dict.fromkeys(((3, 11), (3, 12), (3, 13)), CLEAR)),
}


def mended(frame, model, role, combat, f, origin):
    """FRAME, pose F of ROLE's outfit on MODEL, with its repairs. ORIGIN: the game's first pixel on its image."""
    left, top = origin
    for (x, y), (wrong, paint) in SPOTS.get((model, combat, f), {}).items():
        if frame.image[y + top][x + left] == wrong:
            frame.image[y + top][x + left] = paint
    roles, part, patch = PATCHES.get((model, combat, f), ((), None, {}))
    if role not in roles:
        return frame
    for (x, y), paint in patch.items():
        frame.image[y + top][x + left] = paint
        if part is not None:
            frame.regions[part].append((x, y))
    gone = {point for point, paint in patch.items() if paint == CLEAR}
    return frame._replace(cloak=tuple(fold for fold in frame.cloak if fold[:2] not in gone),
                          armor_trim=frame.armor_trim - gone)
