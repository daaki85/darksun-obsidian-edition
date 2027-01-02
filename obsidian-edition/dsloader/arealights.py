"""A light in a placed person's hand: an actor's `light`, from the layout through the installed maps' marker
(areaweather.attach) to npclights, which draws it and drops it as it does the approved people's."""
from . import dataitems, isles

KINDS = {"torch": 1, "lantern": 2}  # npclights' light profiles
PLACE = 4  # where in an area's row of the marker the lights are, after the sky, its two clocks and the stalls

# Races from the character sheet: the peoples (game.RACE_NAMES), yuan-ti and mind flayers. The rest are told
# by name, as one race and kind can be both a Silt Runner and a Silt Horror.
PEOPLES = {*range(1, 9), 15, 16}
HANDS = {
    "Convert", "Skull Elder", "Tara's Follower", "Zombie", "Magera", "Silt Runner", "Laussa", "Shaman Follower",
    "Ssovan", "Ssurran", "Tribesman", "First Folk", "Outcast", "Undermt Folk", "Blind One", "Drummer", "Guard",
    "Slave", "Slave Leaders", "Magera Guard", "Wagon Guard", "Worker", "Slig",
    "Aravinda", "Beasthead Giant", "Garzak", "Giant Skeleton", "Lord Warrior", "Ptar", "Ptar's Friend", "Revenant",
    "Scout", "Skel. Warrior", "SkeletonWarrior"}
TOWNSFOLK = 12, 15  # the race and kind of Wake's farmers and guards, Kell and Nortemus among them
BEASTS = {"silt-spawn", "floater", "kank", "erdlu", "wall-walker", "jaguar", "white-jaguar", "braxat",
          "white-horror", "red-horror", "black-horror", "razorwing", "dragon"}  # of our own figures, and Crimson Sands' Dragon


def check(actor):
    """The actor's light, or None. ValueError for one that no actor can have."""
    if "light" not in actor:
        return None
    light = actor["light"]
    if not isinstance(light, str) or light not in KINDS:
        raise ValueError("Choose torch or lantern for a person's light")
    if "mood" not in actor:
        raise ValueError("Only a person can carry a light")
    return light


def marked(row, lights):
    """An area's row in the marker with LIGHTS, {object: a light}, added. The same row when there are none."""
    if not lights:
        return row
    row = list(row or [None, None])
    row += [[], None][len(row) - 2:]
    return [*row, {str(obj): light for obj, light in sorted(lights.items())}]


def read(row):
    """{object: light profile} from an area's row in the marker."""
    lights = row[PLACE] if len(row) > PLACE else None
    if not isinstance(lights, dict):
        return {}
    return {int(obj): KINDS[light] for obj, light in lights.items() if light in KINDS}


def of(gd):
    """{area: {object: light profile}} of the installed maps."""
    lights = getattr(gd, "area_lights", None)
    return lights if isinstance(lights, dict) else {}


def carried(gd):
    """{object: light profile} of every map's people: a script can send one to another map, light and all."""
    return {obj: kind for lights in of(gd).values() for obj, kind in lights.items()}


def has_hands(stock, ref):
    """Whether the creature a placement names can hold a light, as far as its race, kind and name tell."""
    from . import areasheet
    if isinstance(ref, dict) and "art" in ref:
        return ref["art"].split("/")[-1] not in BEASTS
    source, n = (stock.other, ref["object"]) if isinstance(ref, dict) else (stock, abs(ref))
    sheet = areasheet.read(dataitems.records(source.objects["RDFF", n])[0], source.game == "wotr")
    race, kind = sheet["race"], sheet["monster kind"]
    return (race in PEOPLES or (race, kind) == (0, 0) or sheet["name"] in HANDS
            or source.game == "wotr" and (race, kind) == TOWNSFOLK)


def warnings(stock, actor):
    """What Check area says of an actor's light."""
    try:
        light = check(actor)
    except ValueError as error:
        yield str(error)
        return
    if not light:
        return
    ref = actor["at"][2]
    if isles.lying(ref):
        yield f"Someone lying down can't carry a {light}"
        return
    try:
        if has_hands(stock, ref):
            return
    except (ValueError, OSError, TypeError, IndexError, KeyError):
        return  # (no such creature, or no sheet to go by: said elsewhere if it matters)
    yield f"Warning: this creature has no hands for a {light}. The light will hang in front of it"
