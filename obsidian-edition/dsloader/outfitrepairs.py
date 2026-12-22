"""Repairs by the pixel to the class outfits (classoutfits.py), laid on after their layers.

SPOTS are for every outfit of a figure: specks of the game's own picture that no outfit painted over (a white dot,
a grey bead of an old bracelet) and pixels several outfits left empty. A spot is repaired only where the outfit
holds what the table says is wrong there, so a kit that covers it keeps its own paint.
PATCHES are for the outfits named: holes in a tunic, a part of the outfit that one pose left out (the top of a
tunic, trousers, a shoulder guard), and scraps of a cloak that hang from nothing.

Points are (x, y) in the game's own picture, as an outfit's regions are; a scrap can stand left of it or above it.
"""
from typing import NamedTuple, Union

WALK, FIGHT = False, True
OWN, CLEAR = None, 255  # what a layer holds: the game's own pixel shows, or nothing does
# classoutfits' regions: armour worn on that part covers the patch as it does the outfit round it.
CHEST, ARMS, LEGS = 1, 2, 4
CLOTH = "cloth"  # an outfit's own cape or hood, which a worn cloak dyes

# The half-giants' wrist that holds the bow, where the game's picture has the studs of a bracer: lit from above.
_BOW_WRIST = {(27, 12): (OWN, 147), (28, 12): (OWN, 146), (29, 12): (OWN, 146), (26, 13): (OWN, 146),
              (27, 13): (OWN, 146), (28, 13): (OWN, 145), (29, 13): (OWN, 145), (26, 14): (OWN, 131),
              (27, 14): (OWN, 131), (28, 14): (OWN, 132), (29, 14): (OWN, 132)}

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
    # The halfling man: a grey bead of his bracelets, and two on his ankles.
    (2068, WALK, 7): {(3, 15): (OWN, 146)},
    (2068, WALK, 9): {(11, 15): (OWN, 129)},
    (2068, FIGHT, 1): {(16, 10): (OWN, 134)},
    (2068, FIGHT, 2): {(7, 13): (OWN, 134)},
    (2068, FIGHT, 3): {(9, 5): (OWN, 134)},
    (2068, FIGHT, 4): {(10, 4): (OWN, 134)},
    (2068, FIGHT, 6): {(16, 8): (OWN, 134)},
    (2068, FIGHT, 11): {(15, 8): (OWN, 134)},
    (2068, FIGHT, 13): {(12, 8): (OWN, 134)},
    # The half-giants: the bow wrist, and the studs on the woman's raised one.
    (2072, FIGHT, 11): {**_BOW_WRIST, (28, 15): (OWN, 88),
                        (9, 25): (OWN, 134), (23, 27): (OWN, 129)},  # (and studs of his old clothes)
    (2074, FIGHT, 11): _BOW_WRIST,
    (2074, FIGHT, 2): {(6, 0): (OWN, CLEAR), (8, 0): (OWN, CLEAR)},
    (2074, FIGHT, 10): {(15, 31): (OWN, 129), (16, 31): (134, 146)},  # (a hole in the bare thigh, and its rim)
    # The half-elf woman: a hole in her neck.
    (307, WALK, 12): {(13, 6): (CLEAR, 146)},
    # ... and what was left of the human woman's long hair behind her shoulder.
    (307, FIGHT, 9): {(1, 6): (180, CLEAR), (2, 6): (179, CLEAR), (1, 7): (179, CLEAR)},
    # The human woman: two pixels of a bare calf that her picture's black cloak behind them turned black.
    (2099, WALK, 1): {(13, 20): (133, 146), (14, 21): (134, 129)},
}


class Patch(NamedTuple):
    roles: tuple
    part: Union[int, str, None]  # the region the paint joins, CLOTH, or None for a scrap that goes
    points: dict  # {(x, y): its paint}
    trim: bool  # it keeps its own colours under worn armour, as the rest of that guard does


PATCHES = {}  # (model, combat, frame): the patches of that pose


def _patch(models, roles, part, poses, trim=False):
    """POSES of MODELS: {(combat, frame): {(x, y): the paints from there to the right}}."""
    for (combat, f), runs in poses.items():
        points = {(x + i, y): paint for (x, y), run in runs.items() for i, paint in enumerate(run)}
        for model in models:
            PATCHES.setdefault((model, combat, f), []).append(Patch(roles, part, points, trim))


_FIGHTERS = ("Fighter", "Fighter/Psionicist", "Fighter/Thief", "Fighter/Psionicist/Thief")
# The dwarves' Fighter tunic: the ground showed through its hem.
_patch((2055,), _FIGHTERS, LEGS, {
    (WALK, 0): {(7, 14): (89,)},
    (WALK, 3): {(11, 13): (207,), (6, 14): (89,)},
    (WALK, 4): {(6, 12): (207,)},
    (FIGHT, 11): {(10, 16): (89,)},
    (FIGHT, 13): {(4, 4): (17,)}})
_patch((2053, 2055), _FIGHTERS, LEGS, {
    (WALK, 3): {(9, 14): (17,)},
    (FIGHT, 9): {(7, 13): (17,), (7, 14): (17,)}})
# The human man's Druid cape: a loop of single pixels in the air behind his shoulder.
_patch((2095,), ("Druid",), None, {
    (WALK, 2): {(-2, 9): (CLEAR, CLEAR), (-3, 10): (CLEAR,)},
    (WALK, 11): {(-1, 9): (CLEAR, CLEAR), (-2, 10): (CLEAR,)},
    (WALK, 12): {(1, 9): (CLEAR, CLEAR), (0, 10): (CLEAR,)},
    (WALK, 13): {(-1, 8): (CLEAR, CLEAR), (-2, 9): (CLEAR,), (1, 9): (CLEAR,)},
    (WALK, 14): {(1, 9): (CLEAR, CLEAR), (0, 10): (CLEAR,)},
    (FIGHT, 7): {(2, 9): (CLEAR, CLEAR), (1, 10): (CLEAR,)}})
# The human woman's Psionicist wrap: what was left of the cloak it took the place of.
_patch((2099,), ("Psionicist",), None, {
    (FIGHT, 6): {(7, 15): (CLEAR, CLEAR), (7, 16): (CLEAR, CLEAR), (7, 17): (CLEAR, CLEAR), (8, 18): (CLEAR, CLEAR)},
    (FIGHT, 11): {(3, 11): (CLEAR,), (3, 12): (CLEAR,), (3, 13): (CLEAR,)}})
# The half-elf woman's: a piece of sleeve, or of the bare arm, that hung in the air beside her head.
_patch((307,), ("Psionicist", "Gladiator"), None, {
    (FIGHT, 9): {(4, 5): (CLEAR,), (3, 6): (CLEAR, CLEAR), (2, 7): (CLEAR, CLEAR), (2, 8): (CLEAR,)}})
# The Mul's hood with the bow: a piece of it hung in the air before his face.
_patch((2093,), ("Thief", "Fighter/Thief", "Psionicist/Thief", "Fighter/Psionicist/Thief", "Cleric/Thief",
                 "Cleric/Fighter/Thief", "Druid/Thief", "Druid/Fighter/Thief"), None, {
    (FIGHT, 9): {(14, 2): (CLEAR, CLEAR), (14, 3): (CLEAR, CLEAR), (14, 4): (CLEAR, CLEAR)}})

# The Mul's tunic where he bends low: only its skirt was drawn. These follow the light on the chest and back they
# cover, with the open neck of the other poses.
_patch((2093,), ("Psionicist",), CHEST, {
    (FIGHT, 2): {(12, 8): (71, 40, 70), (13, 9): (71, 70), (13, 10): (70, 69), (14, 11): (69,)},
    (FIGHT, 12): {(10, 4): (70,), (9, 5): (71, 70, 69), (9, 6): (70, 71, 70), (9, 7): (71, 71),
                  (8, 8): (40, 71, 70, 69), (8, 9): (40, 71, 70, 69)}})
_patch((2093,), ("Fighter", "Fighter/Psionicist"), CHEST, {
    (FIGHT, 12): {(10, 4): (61,), (9, 5): (199, 61), (9, 6): (194, 196), (9, 7): (209, 209), (9, 8): (210, 209),
                  (8, 9): (210, 209, 208)}})
_patch((2093,), ("Cleric", "Cleric/Fighter", "Cleric/Psionicist"), CHEST, {
    (FIGHT, 12): {(10, 4): (206,), (9, 5): (61, 206), (9, 6): (61, 61), (9, 7): (199, 61), (8, 8): (199, 62, 61, 206),
                  (8, 9): (62, 199)}})

# The half-giants' tunic in the low swing: the side and the hip were bare below the arm. (The woman's picture is a
# row lower.)
for _model, _down in ((2072, 0), (2074, 1)):
    for _roles, _shades in ((("Psionicist",), (69, 70, 71)), (("Fighter", "Fighter/Psionicist"), (208, 17, 209))):
        _dark, _mid, _light = _shades
        _patch((_model,), _roles, CHEST, {(FIGHT, 2): {
            (19, 12 + _down): (_light, _mid, _dark), (21, 13 + _down): (_dark,), (20, 16 + _down): (_dark,),
            (18, 17 + _down): (_dark, _mid, _dark), (18, 18 + _down): (_mid, _light, _mid)}})

# The half-giant man's skirt with the bow: two studs of his old clothes, in the woman's paint for each outfit.
for _roles, _edge, _fold in ((("Cleric", "Cleric/Fighter", "Cleric/Psionicist", "Cleric/Ranger"), 92, 97),
                             (("Fighter", "Fighter/Psionicist"), 204, 209), (("Gladiator",), 195, 195),
                             (("Psionicist", "Psionicist/Ranger"), 70, 70), (("Ranger",), 94, 93)):
    _patch((2072,), _roles, LEGS, {(FIGHT, 11): {(21, 29): (_edge,), (12, 30): (_fold,)}})

# The halflings' Psionicist seen walking from behind: a belt and the blue trousers of the other poses, a fold down
# each leg and shade between them. A raised foot stays in front. (The woman's picture is a row lower, and in frame 7
# a column to the right.)
_BELT = (90, 88, 207, 92, 90, 88)
_TROUSERS = {
    1: {(7, 11): _BELT, (6, 12): (70, 71, 70, 70, 69, 70, 71, 69), (5, 13): (70, 71, 70, 70, 69, 69, 70, 71, 69),
        (5, 14): (70, 71, 70, 69, 69, 69, 70, 70, 71, 69), (5, 15): (70, 71, 69), (13, 15): (71, 69),
        (5, 16): (69,)},
    7: {(4, 11): _BELT[:5], (3, 12): (70, 71, 70, 70, 69, 70, 69), (3, 13): (70, 71, 70, 69, 69, 70, 71, 69),
        (3, 14): (70, 71, 70, 69, 69, 70, 71, 69), (3, 15): (70, 71), (9, 15): (69,), (3, 16): (69,)},
    8: {(3, 11): _BELT, (3, 12): (70, 71, 70, 70, 69, 70, 69), (3, 13): (70, 71, 70, 69, 69, 70, 71, 69),
        (3, 14): (70, 71, 69), (3, 15): (70, 71, 69), (3, 16): (70,)},
    9: {(5, 11): _BELT, (4, 12): (70, 71, 70, 70, 69, 70, 69), (4, 13): (70, 71, 70, 69, 70, 71, 69),
        (4, 14): (70, 71, 69, 69, 70, 71, 69), (4, 15): (70, 69), (9, 15): (71, 69)},
    10: {(5, 11): _BELT, (4, 12): (70, 71, 70, 70, 69, 70, 69), (4, 13): (70, 71, 70, 69, 70, 71, 69),
         (5, 14): (70, 69, 69, 70, 71, 69), (9, 15): (71, 69)},
}
for _f, _runs in _TROUSERS.items():
    _patch((2068,), ("Psionicist",), LEGS, {(WALK, _f): _runs})
    _patch((2070,), ("Psionicist",), LEGS, {
        (WALK, _f): {(x + (_f == 7), y + 1): run for (x, y), run in _runs.items()}})

# The Fighters' shoulder guards of bone, which came and went from pose to pose: light on top, a softer shade where
# they meet the arm. (From behind, the Fighter/Thief's cloak covers them.)
_patch((2061, 306), ("Fighter",), ARMS, {
    (WALK, 12): {(5, 6): (61, 199), (5, 7): (199,), (6, 8): (196,)},
    (WALK, 13): {(3, 6): (61, 199), (4, 8): (196,)},
    (FIGHT, 0): {(5, 15): (199,), (4, 16): (155, 61)},
    (FIGHT, 3): {(2, 8): (199,), (3, 9): (61,)},
    (FIGHT, 4): {(5, 16): (199, 61), (4, 17): (155,)},
    (FIGHT, 5): {(15, 7): (199,), (15, 8): (155, 61)},
    (FIGHT, 10): {(7, 9): (61,)}}, trim=True)
_patch((2061,), ("Fighter/Thief",), ARMS, {
    (WALK, 12): {(5, 6): (61, 199), (5, 7): (199,), (6, 8): (196,)},
    (WALK, 13): {(3, 6): (61, 199), (4, 8): (196,)},
    (FIGHT, 0): {(5, 15): (199,), (4, 16): (155, 61)}}, trim=True)
_patch((2059,), ("Fighter", "Fighter/Thief"), ARMS, {
    (WALK, 2): {(4, 7): (61, 155)},
    (WALK, 11): {(5, 7): (61, 155)},
    (WALK, 12): {(8, 7): (61, 155)},
    (WALK, 13): {(4, 7): (155, 61)},
    (WALK, 14): {(8, 7): (61,), (8, 8): (155,)},
    (FIGHT, 0): {(4, 16): (61,), (3, 17): (155,)},
    (FIGHT, 9): {(11, 7): (199,)},
    (FIGHT, 11): {(5, 10): (155,), (5, 11): (61,), (12, 9): (199,)}}, trim=True)
_patch((2059,), ("Fighter",), ARMS, {
    (FIGHT, 3): {(8, 6): (199, 61)},
    (FIGHT, 4): {(9, 17): (199, 61)},
    (FIGHT, 5): {(13, 7): (199, 61)}}, trim=True)
# (as the half-giant woman's)
_patch((2072,), ("Fighter",), ARMS, {
    (FIGHT, 1): {(9, 6): (62, 63), (9, 7): (62, 63, 121), (9, 8): (206, 199)},
    (FIGHT, 12): {(13, 6): (63, 62, 194), (13, 7): (62, 206, 205)}})


# The human man's Druid cape, which the game's side views show long: only its short mantle was drawn from behind and
# in a lunge. The folds spread from under the mantle to an uneven hem. (The letters are _CLOTH's.)
_CAPE = {
    (WALK, 1): {11: (8, "bb.ba"), 12: (7, "bc.b.ba"), 13: (7, "gdgbbgb"), 14: (7, "gdegbgb"), 15: (6, "gdegbgdb"),
                16: (6, "gdedgbgdb"), 17: (6, "gdegcbgdb"), 18: (5, "bgdgcbcgdb"), 19: (5, "bgdgb.bcgb"),
                20: (7, "gb...bgb")},
    (WALK, 7): {11: (4, "bb.bb.a"), 12: (4, "bc.b.bb"), 13: (4, "gdgbbgb"), 14: (3, "gdegbbgb"), 15: (3, "gedgbgdb"),
                16: (2, "gdedgbgdb"), 17: (2, "gdedgcbgb"), 18: (1, "bgdgcbcgdb"), 19: (1, "bgdgb.bc"),
                20: (2, "bgb...b"), 21: (3, "b")},
    (WALK, 8): {12: (5, "b.bbb"), 13: (4, "bgdbbgb"), 14: (4, "gdegbgb"), 15: (3, "gdegbbgd"), 16: (3, "gdedgbgdb"),
                17: (3, "gdegcbgdb"), 18: (2, "bgdgcbcbgb"), 19: (2, "bgdgbbcbgb"), 20: (2, "bgb.bb.bcgb"),
                21: (3, "b.....bgb"), 22: (10, "b")},
    (WALK, 9): {11: (5, "bb.bb"), 12: (5, "c.cbb.b"), 13: (5, "gdgbbgb"), 14: (5, "gdegbgb"), 15: (4, "gdegbgdb"),
                16: (4, "gdedgbgdb"), 17: (4, "gdegcbgdb"), 18: (3, "bgdgcbcgdb"), 19: (3, "bgdgb.bcgb"),
                20: (4, "bgb...bgb")},
    (WALK, 10): {12: (5, "bb.bb"), 13: (5, "gdgbbgb"), 14: (5, "gdegbgb"), 15: (4, "gdegbgdb"), 16: (4, "gdedgbgdb"),
                 17: (4, "gdegcbgdb"), 18: (4, "gdegcbcgdb"), 19: (3, "bgdgbbcbgb"), 20: (3, "bgb.bb.bcgb"),
                 21: (4, "b.....bgb")},
    (FIGHT, 3): {15: (4, "bb.bb"), 16: (3, "bgd.bb"), 17: (3, "gdegbg"), 18: (3, "gdegb"), 19: (2, "gdegbgd"),
                 20: (2, "gdegbbgd"), 21: (2, "gdegcbgdb"), 22: (1, "bgdgcbcgdb"), 23: (1, "bgdgb.bcg"),
                 24: (2, "bgb...b"), 25: (3, "b")},
    (FIGHT, 4): {18: (5, "b.bb"), 19: (7, "cb.b"), 20: (5, "gdgbbgb"), 21: (5, "gdegbgb"), 22: (4, "gdegbbgd"),
                 23: (4, "gdegbbgd"), 24: (4, "gdegcbgd"), 25: (3, "bgdgcbcgdb"), 26: (3, "bgdgb.bcgb"),
                 27: (4, "bgb...bgb"), 28: (5, "b")},
    (FIGHT, 5): {11: (16, "b.bbb"), 12: (17, "bcbbb"), 13: (16, "gdgbbgb"), 14: (15, "gdegbbgb"), 15: (15, "gdegbbgd"),
                 16: (15, "degbbbgd"), 17: (14, "gdedgbcgdb"), 18: (14, "bgdgcbcgdb"), 19: (14, "bgb.bb.bcgb"),
                 20: (15, "b.....bgb"), 21: (22, "b")},
    (FIGHT, 10): {15: (6, "bb.b"), 16: (6, "gdgbgb"), 17: (6, "gdegbg"), 18: (5, "gdegbbg"), 19: (5, "gdegbbgd"),
                  20: (5, "gdedgbgdb"), 21: (5, "gdegcbgdb"), 22: (4, "bgdgcbcgdb"), 23: (4, "bgdgb.bcg"),
                  24: (5, "bgb...bg")},
    (FIGHT, 7): {11: (1, "ohb"), 12: (1, "bseo"), 13: (1, "bdea"), 14: (0, "bcec"), 15: (-1, "bdecb"),
                 16: (-2, "bdecbc"), 17: (-3, "bcecbcc"), 18: (-2, "bdecb"), 19: (-1, "bde"), 20: (0, "b")},
    (FIGHT, 8): {8: (0, "o"), 9: (0, "bs"), 10: (0, "bde"), 11: (-1, "bcec"), 12: (-2, "bdecb"), 13: (-3, "bdecbc"),
                 14: (-4, "bcecbcc"), 15: (-3, "bdecb"), 16: (-2, "bde"), 17: (-1, "b")},
}
_CLOTH = {"a": 17, "o": 208, "s": 69, "b": 188, "c": 189, "d": 54, "e": 55, "g": 53, "h": 227}
for _pose, _rows in _CAPE.items():
    _patch((2095,), ("Druid",), CLOTH, {_pose: {
        (x + i, y): (_CLOTH[fold],) for y, (x, row) in _rows.items() for i, fold in enumerate(row) if fold != "."}})

_HALF_ELF_DRUIDS = ("Druid", "Druid/Fighter", "Druid/Psionicist", "Druid/Thief", "Druid/Fighter/Thief",
                    "Druid/Psionicist/Thief", "Druid/Preserver", "Druid/Fighter/Preserver",
                    "Druid/Preserver/Psionicist", "Druid/Preserver/Thief", "Druid/Fighter/Psionicist")
# The half-elf man's Druid cape in the low swing, seen from behind: only its edges were drawn, on a bare back. The
# mixes that carry a second class's cloth down the middle of it keep that.
_patch((306,), _HALF_ELF_DRUIDS, CLOTH, {(FIGHT, 5): {
    (17, 7): (188,), (19, 8): (53, 188), (19, 9): (53,), (19, 10): (54, 53), (19, 11): (53, 188),
    (19, 12): (53, 53, 188), (19, 13): (188, 53, 188), (19, 14): (54, 188, 53, 69), (19, 15): (69,),
    (21, 15): (188,)}})
_patch((306,), _HALF_ELF_DRUIDS[:6], CLOTH, {(FIGHT, 5): {(18, 13): (53,), (17, 14): (54, 53)}})

# The human woman's Thief hood: the hair that hung out of it, tucked in. A lock behind her head is the hood's end,
# lit on top. (Her hair still lies loose where she has fallen, as the other women's does.)
_patch((2099,), ("Thief",), CLOTH, {
    (WALK, 2): {(0, 7): (20,), (0, 8): (18,)},
    (WALK, 11): {(3, 7): (20, 18), (7, 7): (17,), (4, 8): (20, 18, 17), (5, 9): (18,)},
    (WALK, 12): {(5, 3): (20, 22), (4, 4): (20, 22, 22), (4, 5): (18, 20, 20), (5, 6): (18, 18), (7, 7): (17,)},
    (WALK, 13): {(9, 7): (20,), (8, 8): (20, 18, 17), (10, 9): (18,)},
    (WALK, 14): {(5, 2): (20,), (3, 3): (20, 22, 22), (2, 4): (20, 22, 22), (2, 5): (18, 20, 20), (3, 6): (18, 18),
                 (4, 7): (17, 18)},
    (FIGHT, 0): {(6, 11): (20,), (5, 14): (18,), (3, 15): (20, 22, 20, 18), (3, 16): (20, 21, 19)},
    (FIGHT, 7): {(11, 1): (20, 20), (8, 2): (20, 22, 22, 22), (7, 3): (20, 20, 20, 20, 20), (8, 4): (18, 18, 19),
                 (9, 5): (17, 18), (10, 6): (17,), (10, 7): (18,), (11, 8): (17,)},
    (FIGHT, 8): {(15, 7): (17, 17), (14, 8): (17, 17, 17), (14, 9): (18, 17)},
    (FIGHT, 9): {(3, 5): (22,), (1, 6): (20, 22, 20, 18), (1, 7): (18, 20, 17), (2, 8): (18,)},
    (FIGHT, 10): {(1, 11): (20, 22, 19), (1, 12): (20, 20, 18), (2, 13): (18, 17, 17)}})
_patch((2099,), ("Thief",), None, {(FIGHT, 7): {(7, 2): (CLEAR,)}})

# How light a worn cloak's dye is on each paint of that cloth.
_FOLDS = {17: 0, 208: 0, 69: 0, 188: 1, 189: 2, 54: 3, 55: 4, 227: 4, 53: 2, 18: 1, 19: 1, 20: 2, 21: 2, 22: 2}


def mended(frame, model, role, combat, f):
    """FRAME, pose F of ROLE's outfit on MODEL, with its repairs."""
    left, top = frame.corner
    for (x, y), (wrong, paint) in SPOTS.get((model, combat, f), {}).items():
        if frame.image[y + top][x + left] == wrong:
            frame.image[y + top][x + left] = paint
            if paint == CLEAR:
                frame = _without(frame, {(x, y)})
    for patch in PATCHES.get((model, combat, f), ()):
        if role not in patch.roles:
            continue
        for (x, y), paint in patch.points.items():
            frame.image[y + top][x + left] = paint
        if patch.part in (None, CLOTH):
            frame = _without(frame, patch.points.keys())
            if patch.part == CLOTH:
                folds = tuple((x, y, _FOLDS[paint]) for (x, y), paint in patch.points.items())
                cape = frame.equipped_cape
                if cape:  # a worn cloak cut for another outfit: this longer cloth hangs out from under it, as its hem
                    over = {fold[:2] for fold in cape}
                    cape += tuple((*point, paint) for point, paint in patch.points.items() if point not in over)
                frame = frame._replace(cloak=frame.cloak + folds, equipped_cape=cape)
            continue
        frame = frame._replace(regions=_regions_without(frame, patch.points))
        frame.regions[patch.part].extend(patch.points)
        if patch.trim:
            frame = frame._replace(armor_trim=frame.armor_trim.union(patch.points))
    return frame


def _regions_without(frame, points):
    return {part: [point for point in held if point not in points] for part, held in frame.regions.items()}


def _without(frame, points):
    """FRAME with POINTS in none of its parts, so nothing worn there is drawn on them."""
    return frame._replace(regions=_regions_without(frame, points),
                          cloak=tuple(fold for fold in frame.cloak if fold[:2] not in points),
                          head=tuple(point for point in frame.head if point not in points),
                          armor_trim=frame.armor_trim - points)
