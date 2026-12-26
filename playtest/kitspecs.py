# kitspecs.py: the characters the kit sweep (kitsweep.py, ravkitsweep.py) makes in each game: every kit of
# kitpages.KITS, each class's on a race of its own for the pictures, each multiclass kit on its race.
# (n, label, race, female, creation classes, kit 1-3, extra): extra 'water' marks WATER first (the Healer),
# 'sphere2' marks FIRE as an Elementalist's second sphere.
SPECS = [
    (1, 'elementalist', 1, 0, [1], 1, 'sphere2'),
    (2, 'healer', 2, 1, [1], 2, 'water'),
    (3, 'crusader', 7, 0, [1], 3, ''),
    (4, 'grove-warden', 4, 1, [2], 1, ''),
    (5, 'lifebinder', 6, 0, [2], 2, ''),
    (6, 'shapeshifter', 1, 1, [2], 3, ''),
    (7, 'myrmidon', 5, 0, [3], 1, ''),
    (8, 'sentinel', 2, 0, [3], 2, ''),
    (9, 'ravager', 1, 1, [3], 3, ''),
    (10, 'arena-champion', 7, 0, [4], 1, ''),
    (11, 'twin-blade', 3, 0, [4], 2, ''),
    (12, 'brute', 5, 1, [4], 3, ''),
    (13, 'scholar', 3, 1, [5], 1, ''),
    (14, 'battle-mage', 1, 0, [5], 2, ''),
    (15, 'arcanist', 4, 0, [5], 3, ''),
    (16, 'mind-bender', 2, 1, [6], 1, ''),
    (17, 'mind-warrior', 1, 0, [6], 2, ''),
    (18, 'kineticist', 6, 1, [6], 3, ''),
    (19, 'stalker', 3, 0, [7], 1, ''),
    (20, 'justifier', 4, 1, [7], 2, ''),
    (21, 'seeker', 6, 0, [7], 3, ''),
    (22, 'swashbuckler', 1, 0, [8], 1, ''),
    (23, 'assassin', 3, 1, [8], 2, ''),
    (24, 'shinobi', 1, 1, [8], 3, ''),
    (25, 'battle-dancer', 3, 0, [1, 3], 1, ''),
    (26, 'shadowblade', 4, 1, [3, 8], 1, ''),
    (27, 'military-scout', 4, 0, [3, 8], 2, ''),
    (28, 'wilderness-avenger', 4, 1, [2, 3], 1, ''),
    (29, 'rescuer', 4, 0, [1, 7], 1, ''),
    (30, 'ghetto-fighter', 2, 0, [3, 8], 1, ''),
    (31, 'wayfinder', 2, 1, [3, 8], 2, ''),
    (32, 'spellarcher', 4, 0, [3, 5], 1, ''),
    (33, 'titan-mind', 5, 0, [3, 6], 1, ''),
    (34, 'poisoner', 6, 1, [3, 8], 1, ''),
    (35, 'spirit-caller', 6, 0, [6, 1], 1, ''),  # (the psionicist first: the panel then shows the spheres, KITS)
    (36, 'wasteland-seer', 8, 0, [6, 3, 2], 1, ''),
    (37, 'wild-fury', 7, 0, [2, 3], 1, ''),
]
# the portrait clicks from a new character's human man to RACE's (FEMALE: its woman): two portraits a race,
# the mul's and the thri-kreen's one each (no mul or thri-kreen woman)
def portrait_clicks(race, female):
    return 12 if race == 7 else 13 if race == 8 else 2 * (race - 1) + female


CLASS_Y = {1: 13, 2: 21, 3: 29, 4: 37, 5: 45, 6: 53, 7: 61, 8: 69}
