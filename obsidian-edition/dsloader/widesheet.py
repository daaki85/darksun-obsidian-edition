"""Selected-party sheet text and the wide item parchment's rows (item_rows: DSI4, each item with a
blurb; a weapon's kind, hands and trait) for Recompiled. A private directory belongs to one launch."""
import os
import struct
import tempfile
from typing import Dict, Optional, Tuple

from . import creationinfo, game, itemgate, itempowers, ravager, specialize, speciesenemy

_session = None
_pid = None
_last = None


def environment(env):
    global _session, _pid, _last, _last_items
    _last_items = None
    _kinds.clear()
    _powers.clear()
    if env.get("DS_WIDE") == "0":
        _session = _pid = _last = None
        return env
    try:
        _session = tempfile.TemporaryDirectory(prefix="darksun-sheet-")
    except OSError:
        _session = None
        return env
    _pid = _last = None
    env = dict(env, DS_WIDE_SHEETS=os.path.join(_session.name, "party"),
               DS_WIDE_ITEMS=os.path.join(_session.name, "items"))
    creation = os.path.join(_session.name, "creation")
    if creationinfo.write(creation):  # (the creation board's class and kit panel)
        env["DS_WIDE_CREATION"] = creation
    return env


def started(pid):
    global _pid
    _pid = pid


def publish(log):
    global _last, _last_items
    if _session is None or log.game is None:
        return
    guest = getattr(log.guest, "guest", log.guest)
    if guest.proc.pid != _pid:
        return
    _ef_wide(log)
    path = os.path.join(_session.name, "party")
    records = []
    natural = []
    born = []
    for member in range(game.PARTY_SIZE):
        sheet = log.game.sheet(member)
        classes = sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]
        names = " / ".join(game.CLASS_NAMES[c] for c in classes if c in game.CLASS_NAMES)
        kit = speciesenemy.kit_line(log.game, member) if names else ""
        score = log.read_languages(member) if game.THIEF in classes else 255
        scores = (-128, -128)
        if names:
            attacks = log.game.weapon_hits(member, include_natural=True)
            if attacks and attacks[-1].item == -1:
                scores = attacks[-1].thac0, attacks[-1].bite_thac0()
        natural.extend(value if -128 < value <= 127 else -128 for value in scores)
        records.append(struct.pack("<72sB64s384s", sheet, score, names.encode("cp437"),
                                   (kit or "").encode("cp437", "replace")))
        birth = _born(log.game, member) if names else None
        day, year = birth or ("", "")
        born.append(struct.pack("<24s40s", day.encode("cp437", "replace")[:23], year.encode("cp437", "replace")[:39]))
    # (DSS1: the four rows and the natural attacks' THAC0; then each row's birthday and the year it was born
    # in, the Merchants' Calendar's (tyrcalendar), for the inventory's Born lines: a program that reads less
    # reads the rest as before)
    data = b"DSS1" + b"".join(records) + struct.pack("<8b", *natural) + b"".join(born)
    if data != _last and _write(path, data):
        _last = data
    global VULTURE_MEAL
    if VULTURE_MEAL != getattr(log, "vulture_on", True):
        VULTURE_MEAL = getattr(log, "vulture_on", True)
        _kinds.clear()
        _powers.clear()
    items = item_rows(log.game)
    if items is not None and items != _last_items and _write(os.path.join(_session.name, "items"), items):
        _last_items = items


def _born(gd, member) -> Optional[Tuple[str, str]]:
    """("16 Fortuary", "Friend's Defiance") for party member MEMBER (aging.born), None without an age."""
    from . import aging
    try:
        return aging.born(gd, member)
    except (struct.error, IndexError, ValueError):
        return None


def _ef_wide(log) -> None:
    """The helper's EF_WIDE (dicelog.TSR_EF_WIDE: DSCLOG's +307, DSCLOG2's +2079) set: the game is shown wide, so
    its Effects screen leaves out a thief's READ LANG., which the wide inventory's Skills give as READ."""
    from . import dicelog
    if not log.header_holds(dicelog.TSR_EF_WIDE + 1):  # (an older sequel helper: +2079 may be its code)
        return
    at = log.tsr_hdr + dicelog.TSR_EF_WIDE
    if log.guest.read(at, 1) != b"\x01":
        allow = getattr(log.guest, "allow", None)  # (the sequel's read-only view: this byte made writable)
        if allow is not None:
            allow([(at, 1)])
        log.guest.write(at, b"\x01")


def _write(path: str, data: bytes) -> bool:
    try:
        with open(path + ".new", "wb") as stream:
            stream.write(data)
        os.replace(path + ".new", path)
        return True
    except OSError:
        return False  # The guest's stats keep updating if its optional display is closed.


# The item board's extra rows (the board Daaki approved, 2026-12-04): the weapon's kind when its
# name doesn't say it, the hands each party member needs for it, and the kind's trait as the
# player guide's Equipment section tells it: a heading, the trait's whole effect on the board (when,
# the numbers, any save; Daaki's ask, 2026-12-06) and its exceptions once INFO is pressed. A trait the Options tab has turned off isn't shown.
TRAITS = {
    "gythka": ("PIERCING STRIKE", "The first attack each round is at -4 to hit. If it does damage, the foe's AC gets "
               "1 worse until the fight ends. This adds up, but AC never gets worse than 10.",
               "The round's other attacks are normal. It works on any foe, and foes with a gythka use it too.",
               game.RULE_WEAPON_TRAITS),
    "cahulaks": ("TANGLE", "One more attack a round, for the same damage. That attack is at -4 to hit and the others at -2. "
                 "A man-sized or smaller foe that takes damage must save against petrification or lose its next turn.",
                 "Low DEX makes both penalties worse. Rangers and Twin-blades have none in light armor, "
                 "and Justifiers have none in any armor. Half-giants, large monsters and Enlarged or bodiless creatures can't "
                 "be tangled.", game.RULE_WEAPON_TRAITS),
    "staff sling": ("STINKPOTS", "Throws stinkpots for 1D3 damage to a foe of any size. A foe that is hit must save against "
                    "poison or be nauseated, with -2 to hit for 1D3+1 rounds.",
                    "Undead, and anything immune to poison, are never nauseated.", game.RULE_WEAPON_TRAITS),
    "polearm": ("REACH", "Attacks a foe beside you or two squares away. The two squares can be straight ahead, or two "
                "ahead and one to the side, but not two diagonally.",
                "It works only with no other weapon in hand. A shield is fine, and so is a bow in the missile slot. "
                "It reaches over a creature in between, but not through a wall. Foes with polearms can do the same.", 0),
    "lotulis": ("SECOND FOE", "With a weapon spec in the lotulis, your AC is 1 better against melee attacks. With two "
                              "or more attacks a round, your last goes to a second foe beside you.",
                "The second foe must be on the first one's side, standing and next to you. That attack is "
                "rolled against the second foe's AC.", 0),
    "double spear": ("TWIRL", "An intelligent foe you attack is at -1 to hit and damage for 2 rounds, once a fight. "
                              "With a weapon spec in the double spear, you get one more attack a round. It goes to a "
                              "second foe beside you, for 1 less damage.",
                     "The second foe must be on the first one's side, standing and next to you. That attack is "
                     "rolled against the second foe's AC. Only gladiators can use it.", 0),
    "trikal": ("TRIP", "Attacks from two squares away, like a polearm. If you specialize in the trikal and damage a "
               "man-sized or smaller foe, it must save against paralysis or trip and lose its next turn.",
               "You can reach two squares only with no other weapon in hand. Half-giants, large monsters and Enlarged or bodiless "
               "creatures can't be tripped. Only gladiators can use it.", 0),
}
# What each item is, a line under its rows (Daaki's ask, 2026-12-06), in our own words: the Athasian
# weapons from the Dark Sun weapons guide he gave (https://www.geocities.ws/danach.geo/guide_1.html), the
# armour from its Bloodletter's Armoury (guide_2.html), the other weapons from the Arms and Equipment
# Guide; the spells' weapons from their spells. Blurbs only: the numbers stay the mod's (TRAITS).
BLURBS = {
    "gythka": "A thri-kreen polearm with wicked blades at either end; its thick shaft serves as a staff too.",
    "cahulaks": "A long rope with a four-bladed head tied to each end. You hold one head in each hand.",
    "lotulis": "Barbed crescent blades on both ends of a long shaft: a weapon even a half-giant is wary of.",
    "double spear": "A spear with a second spearhead on its butt end.",
    "trikal": "A six-foot shaft topped by three blades over sharp serrations, its other end weighted.",
    "chatkcha": "A thri-kreen's crystal throwing wedge; its spin brings it back to the thrower when it misses.",
    "long sword": "A one-handed blade three to four feet long, made for slashing: a warrior's mainstay, light "
                  "and quick for its size.",
    "short sword": "A blade about two feet long for one hand, nearly as quick as a dagger but deadlier; a good "
                   "second weapon for archers.",
    "two-handed sword": "A long sword lengthened to five or six feet and swung with both hands for great damage.",
    "dagger": "A short, pointed, double-edged blade, one of the oldest weapons and the last one a fighter lets "
              "go of.",
    "club": "A stout length of wood, narrow at the grip and heavy at the end. The oldest weapon there is.",
    "mace": "The club's descendant: a short haft with a heavy head, flanged, spiked or knobbed, for crushing "
            "through armor.",
    "axe": "A single-edged blade on a stout four-foot haft, held in one hand and swung with the whole body's "
           "weight.",
    "great axe": "A battle axe made big enough for both hands; its long haft puts great force behind every blow.",
    "pick": "A miner's pick turned weapon, with a heavy point made to punch through armor.",
    "quarterstaff": "The humblest of weapons: a plain length of hardwood, six to nine feet long, held in both "
                    "hands.",
    "polearm": "A blade or hook on a long shaft held in both hands, striking from beyond a sword's reach.",
    "bow": "A bent stave and a string, striking from far beyond the reach of claws and blades.",
    "sling": "A strap with a pouch, whirled overhead to hurl a stone: cheap, quiet and easy to make.",
    "staff sling": "A sling on a three- to four-foot rod, swung to hurl heavy loads such as clay stinkpots.",
    "javelin": "A light spear with a small leaf-shaped head, as good in the hand as thrown.",
    "darts": "Small, easily hidden throwing shafts with leaf-shaped heads, quick to throw.",
    # (by the item's name: the sequel's net, the arrows, the spells' weapons)
    "net": "A weighted mesh of cord, thrown from a distance to entangle a foe.",
    "arrows": "Feathered shafts tipped with stone, bone or obsidian, loosed from a bow.",
    "flame blade": "A blade of fire, made by the Flame Blade spell. The caster holds it without getting burned.",
    "shillelagh": "A club the Shillelagh spell makes magic, striking harder than any wood should while the spell "
                  "lasts.",
    "spiritual hammer": "A hammer of pure force. It began as a prayer.",
    "rainbow": "A bow of shimmering color, made by the Rainbow spell.",
    # armour and shields
    "leather": "Hide of carru, erdlu or mekillot, boiled in oil and shaped to fit: the commonest armor of the "
               "Tyr region.",
    "hide": "The thick hide of a mekillot or an inix: stiff to move in, but its protection makes up for it.",
    "ring": "Leather with rings of bone, chitin or horn stitched onto it. Metal rings are rare and cost a lot.",
    "brigandine": "Small plates of bone or chitin riveted between canvas and cloth: stiff, with gaps between the "
                  "plates.",
    "scale": "Leather covered in overlapping scales of erdlu or crodlu hide, or rarely metal, like a scaled "
             "beast's skin.",
    "chain": "Interlocking metal rings over quilted padding. It is heavy, but no metal armor is easier to "
             "find in the markets.",
    "plate": "Shaped metal plates over chain, held by buckles and straps: rare relics, cruel to wear in the "
             "sun.",
    "drake": "The hide of a drake, rare and splendid; the templars of every city-state put its wearer to death.",
    "chitin": "Cured chitin plates bound over a thri-kreen's own shell.",
    "shield": "A frame of bone with hide stretched over it, strapped to the forearm.",
    "metal shield": "A shield of metal, a rare thing on Athas, strapped to the forearm and gripped in the hand.",
    "helm": "A helm of hardened hide, bone or chitin; some warriors wear a hollowed-out thri-kreen skull.",
    # other worn things, by where they are worn (and the head's and neck's by name); fruit and gems by name
    "bracers": "Magic wrist guards. Blades slide off whoever wears them.",
    "robe": "A loose, belted robe that reaches the ankles. There's a protecting spell in the cloth.",
    "girdle": "A broad belt of leather or metal links, buckled at the waist over clothes or armor.",
    "boots": "Footwear of hide or soft leather; magic boots shrink or stretch to fit any foot, a halfling's or a half-giant's.",
    "gloves": "Gloves of thick leather, sewn tight to the hand for a firm grip on a weapon.",
    "cloak": "A loose, sleeveless cloak, often hooded and pinned at the throat against wind and sand; armor fits "
             "beneath it.",
    "displacement cloak": "A plain-looking cloak that bends the light around it. Whoever wears it stands a step "
                          "away from where you see them.",
    "smoking mirror": "A dagger of black obsidian, polished like a mirror. Cowards who look into it see something "
                      "dark looking back.",
    "arachnida cloak": "A black cloak of spider silk with a red spider on its back. No web or snare will hold to it.",
    "manual": "A slim book of drills, each page a figure in motion. Whoever works through it becomes more agile, "
              "and its ink fades.",
    "maca": "A flat wooden club with obsidian blades set along both edges. Draj's soldiers carry it to war.",
    "stoneheart": "A golem's heart on a bone handle. Eleven chisels broke before it looked like a mace.",
    "moonlight": "Tectuktitlay calls himself Master of the Two Moons. He held this blade up to both of them, and it "
                 "kept their light.",
    "jaguar helm": "The skull and hide of a white jaguar. It killed four of Tectuktitlay's hunters first.",
    "braxat shield": "The back shell of a braxat. His brother ate the rest of him, and wore this in Draj's arena.",
    "moonscale": "The Moon Priests scrubbed these bones with sand until they were white. It took them a whole year.",
    "fire ring": "A gold ring with a red stone, always warm. Flames bend away from the hand that wears it.",
    "finger ring": "A ring for the finger. Most magic rings look alike: only wearing one shows what it does.",
    "necklace": "A chain of metal worn at the neck, often set with stones; on Athas any metal makes it precious.",
    "amulet": "A charm hung on a chain at the neck, or pinned to a shirt or cloak; the magic is in the charm, not "
              "the chain.",
    "circlet": "A band worn around the brow. It's too thin to stop a blade.",
    "ioun stone": "A small magic stone that circles its owner's head. The magic stops if it's caught or carried off.",
    "clothing": "Woven cloth or felt sewn into clothes: light on the skin, and some shade from the sun.",
    "wand": "A slender wand of bone, ivory or wood, about a foot long. The tip is metal or stone.",
    "rod": "A rod of metal, wood or bone, about three feet long. Some are plain, and some are carved.",
    "scroll": "A spell written in magic signs; read aloud, its magic is cast and the writing is gone.",
    "spell scroll": "A spell written in magic signs. The writing fades once somebody learns it.",
    "psionic": "A psionic item: a psionicist poured a mental power into it, and something of a mind lives on "
               "inside.",
    "lyre": "A small harp, plucked by hand; a magic one works its power when it is played.",
    "deck": "A pack of stiff parchment cards, each with a picture; drawing a card lets its magic loose.",
    "orb": "A sphere like a crystal ball, kept in a stand so it won't roll; many great relics are orbs.",
    "torch": "A stick wrapped in pitch-soaked rag. It burns for about an hour and lights all around.",
    "lantern": "An oil flame in thick glass under a metal cap, carried by a handle on top; it lights all around.",
    "light lantern": "Behind the glass there is no flame, only a Continual Light spell. It needs no oil and shines "
                     "as white as day.",
    "dark lantern": "Darkness pours from its black glass, day or night. No torch shines in it, and nobody sees in "
                    "or out.",
    "light coin": "A coin on a cord, worn at the neck like a necklace. A Continual Light spell on it shines like "
                  "day and never burns out.",
    # pack things by their names (PACK_NAMES); the vulture's by the cooked vulture switch
    "vulture meal": "A carrion bird of the arena, all sinew and gristle; only a skilled cook could make a "
                    "meal of it.",
    "vulture": "A carrion bird of the arena, all sinew and gristle: hardly worth the chewing.",
    "shovel": "A spade of bone lashed to a wooden haft, for digging in hard earth and drifted sand.",
    "rope": "A coil of strong rope, for climbing down or tying up.",
    "junk": "Odds and ends of no use to anyone.",
    "genie bottle": "A stoppered bottle with a genie bound inside; whoever holds it may ask the genie for a wish.",
    "bone crank": "A crank of carved bone, shaped to turn the winding gear of a heavy door.",
    "statue piece": "A piece broken off an old carved statue, its stone worn smooth by the wind.",
    "wind potion": "A sealed flask holding a captive wind; it presses at the stopper, eager to be free.",
    "skull": "A bleached skull, old and dry.",
    "crystal heart": "A heart of clear crystal, a lost spirit's keepsake, cold to the touch.",
    "journal": "A book written by hand, full of its owner's notes.",
    "key": "A key to the locks of the slave pens.",
    "bag": "A small sack or pouch of cloth, leather or burlap; a magic one looks just like any other.",
    "crown": "A crown of precious metal and fine stones, made for a ruler's head; few dare wear one openly.",
    "gem": "A cut stone, faceted or polished smooth; its worth lies in its size, color, clearness and cutting.",
    "tome": "A magic book that looks like any other work of lore; once studied it is gone, and its reader is "
            "changed.",
    "spellbook": "A book of spells in a wizard's hand. Other wizards can learn a spell from it, and so can a few thieves.",
    "fruit": "On Athas, potions are put in the juice of fruit. The fruit keeps for a century.",
    "potion": "A small flask of magic brewed by a wizard or priest: drunk, it works its one power and is gone.",
    "thieves' tools": "A satchel of picks and probes. Some of them are worn thin.",
    "air lens": "A lens of air made by the Air Lens spell: it bends the sun onto a foe, burning it while the spell "
                "lasts.",
    "bramble staff": "A staff of thorny brambles made by the Bramblestaff spell. It has grown to the caster's hands.",
    # the sequel's story things by their names (RAV_PACK_NAMES), from its walkthroughs: what each thing is, in
    # the world's own voice, never who wants it or how to use it (Daaki, 2026-12-19), giving nothing away
    "air drake hide": "The hide of an air drake. It's tough, but a child could carry it.",
    "fire drake hide": "The hide of a fire drake. Hot coals don't leave a mark on it.",
    "feyr teeth": "Teeth of slain feyrs, the beasts born of fear. Nobody likes to look at them for long.",
    "voucher": "A mine's stamped voucher for ore delivered. Some traders take it in place of ceramic pieces.",
    "ore": "A chunk of ore hacked from a mine; on metal-poor Athas, worth the hauling.",
    "giant skull": "The skull of a giant, bleached by sun and sand. A halfling could sleep in it.",
    "rav key": "A key to some lock, worn smooth by its owner's hand.",
    "medallion": "A medallion of carved stone, too wide to wear at the throat.",
    "egg": "The leathery egg of a giant snake, a delicacy to some.",
    "berries": "Berries from the forest's bushes, good to eat; the forest folk gather them.",
    "groza root": "A groza root, a hardy vegetable from a farm's dry fields.",
    "conch": "A great sea shell, given as a pledge; its call carries far across the silt.",
    "cork": "A cork as big as a shield, made to stop up a burrow.",
    "crowbar": "An iron bar for prying things open or loose.",
    "plank": "A loose plank, long and sound. Good timber is scarce in the wastelands.",
    "half flute": "One half of a flute snapped in two; alone, it plays no tune.",
    "flute": "A wind instrument, a pipe of reed, wood or bone played by blowing across it; its tune holds a "
             "strange power.",
    "rudder": "A silt skimmer's rudder, for steering across the dusty Sea of Silt.",
    "canvas": "A roll of sail canvas, to catch the wind over the silt.",
    "mast": "A skimmer's mast: a long, costly pole of wood, rare on Athas.",
    "feather fan": "A fan of feathers; the air it stirs tingles with old magic.",
    "dye": "A pot of cloth dye, its color deep and rich.",
    "tapestry": "A woven hanging, torn and spoiled, its picture half lost.",
    "coal ember": "A glowing coal from a brazier, still hot enough to start a fire.",
    "thread": "Fine thread unpicked from a shirt.",
    "rune": "A rune drawn from an element itself: one of four, for earth, air, fire and water.",
    "test tube": "A glass tube for taking a sample of some chemical.",
    "beaker": "A glass beaker of some alchemist's bubbling liquid.",
    "flask": "An empty glass flask with a tight stopper.",
    "wheel": "A small iron wheel, such as a mine cart runs on: a treasure of metal on Athas.",
    "whistle": "A carved whistle, a token from one who promised to answer its call.",
    "crystal rod": "A rod of clear crystal, its power unknown.",
    "cup of life": "A drinking cup with a handle. This is the Cup of Life, the relic of Water.",
    "fire ruby": "The Fire Ruby, relic of Fire. The fire of the volcano where it lay buried still burns inside it.",
    "drake claws": "The claws of a drake, long and wickedly hooked.",
    "mirror shard": "A shard of a broken mirror, its edge as sharp as obsidian.",
    "grappling hook": "A hooked iron grapple on a rope, for climbing where no path goes.",
    "mushroom": "A cave mushroom that heals the one who eats it.",
    "broken weapon": "A weapon broken beyond use; only its pieces are left.",
    "ingredient": "A rare ingredient for an alchemist's mixture.",
    # (from the Encyclopedia Magica pages Daaki gave, 2026-12-06, and plain words for plain things)
    "rolled scroll": "A rolled sheet kept in a tube of bone, leather or wood; its writing may be a message, a map "
                     "or a spell.",
    "book": "It looks like any other book of lore. You can't tell a magic one until you read it.",
    "creature part": "Part of a creature. Alchemists boil such things into potions.",
    "alchemy": "An alchemist's stuff, brewed or gathered for a mixture.",
    "rare bloom": "A rare desert flower. It opens only when there's a fight going on around it.",
    "meteor metal": "Metal that fell from the sky. On Athas, that's the easiest way to find some.",
    "metal rod": "A rod of metal, hot from the coals, ready for the smith's anvil.",
    "sword blank": "A sword's rough blank, not yet forged or edged.",
    "bellows": "A smith's bellows, to blow the coals white-hot.",
    "diary": "Somebody's private diary. It may tell more than the writer meant.",
    "bowl": "A carved bowl, kept with care.",
    "jar": "A clay jar with a stopper.",
    "water pot": "A clay pot for carrying water, empty now.",
    "pot of water": "A clay pot full of water, as precious as coin under the dark sun.",
    "broken pot": "A clay pot broken to shards.",
    "grain": "Grain, in a sack or a pot: food, and trade goods in a hungry land.",
    "heavy bones": "Big, heavy bones of some great beast.",
    "remains": "The remains of one who fell, carried for a proper rest.",
    "relics": "Holy things kept by the faithful.",
    "horn": "A horn to blow, its call carrying far over the sands.",
    "seedpod": "A plant's seed pod.",
    "coins": "A handful of coins.",
    # the Grey Isles' things (areas/sl) and the arena vulture's feather
    "skimmer key": "A key off a silt skimmer, with the ship stamped on it. There's gray silt in its teeth.",
    "golem heart": "A lump of obsidian out of Tectuktitlay's golem. It hums, and it gets louder when somebody shouts.",
    "tally cord": "A salt hauler's cord, with a knot tied for every load. The last knot is only half tied.",
    "halfling cure": "An old brew of the halfling healers. It takes a whole flower to brew one small pot.",
    "halfling bloom": "The flower that halfling healers use. Only one grows at a time, and this one is wrapped in wet moss.",
    "old metal helm": "A plain metal helm from the black ruins. Whoever had it last hid in a tomb with it, and died there.",
    "living coal": "A coal from a fire that never goes out. It glows brighter with the lid on the jar.",
    "black earth": "Black earth from the Druid's grove. Even at noon it's cool and damp.",
    "spring water": "A jar of water from the Druid's spring. It keeps moving, even with the lid on.",
    "jar of wind": "A jar of wind from the giants' highest ledge. Hold it to your ear, and it sings.",
    "signet ring": "The seal ring of House Tsalaxa. For a year it sealed letters that the head of the house never wrote.",
    "black relic": "A black stone from the ruins, as big as a fist. It stays cold, even in the sun.",
    "face-binder": "An old halfling device, a wooden wheel with a violet stone in it. They made it to hunt things that steal faces.",
    "worn mysk": "A clear, limp disk as wide as a face. The halflings made it, long before the silt came.",
    "feather": "A long gray feather from a carrion bird.",
    "stick": "A stick of wood, rare enough on Athas to be worth picking up.",
    "hoe": "A farmer's hoe, for the dry fields.",
    "silk": "Layers of silk, bound tight: light to wear, yet they turn a blow.",
    "armour": "Armor, made to turn blows aside.",
    "thing": "Something you picked up on the way. You may find a use for it on the road ahead.",
    "poison": "A dose of poison: some must be swallowed, some go on a blade, the worst need only touch the skin.",
    "rock": "A chunk of common stone, bigger than a sling stone.",
    "mirror": "A mirror of polished metal or glass; a magic one costs a fortune to make and may fail if it is moved.",
    "glass sphere": "A sphere of clear glass, used as a lens. Look through it, and you may see tiny or hidden things.",
    "glass powder": "Glass ground to a glittering powder.",
    "plant": "A cutting of a plant; some plants' pollen or sap puts creatures to sleep, poisons or heals them.",
    "herb": "A dried herb. Someone who knows plants could use it for healing, cooking or worse.",
    "goop": "A slimy mass like mold or fungus. It sticks to everything.",
    "flayer ichor": "The thick ichor of a mind flayer.",
    "cosmic scepter": "A carved rod. The magic in it is very old.",
    "map": "A map drawn on parchment or hide.",
    "note": "A note written on a scrap of parchment.",
    "cloth": "A length of woven cloth.",
    "bottle": "A stoppered bottle.",
    "sword shard": "A shard of a broken sword blade.",
    "cracker": "A dry, hard biscuit that keeps on the road.",
    "bird": "A small bird.",
    "bust": "A carved stone bust, a head and shoulders.",
}
# The mod's items with a name of their own, and a few of the games', by the name the game keeps: what each is
# and where it comes from, in place of its kind's line above. A weapon's trait comes first in the box: with four lines of it (a gythka's, a
# staff sling's) there is room for one line here, with three (a polearm's) for two, with five (cahulaks') for none.
# The numbered ones (Lotulis +1) keep their kind's. The same lore as Alagorn's stories (alagorn.py).
OWN_BLURBS = {
    "Hayneedle": "A thin dagger cut from a mekillot's shin. The slave who carved it cut a notch in it for "
                 "every night it took.",
    "Stillwater": "A bone blade cut from one great rib. It's as smooth as still water, and cool to hold at noon.",
    "Drakejaw": "An axe with a piece of a drake's jaw for a head. The drake's own teeth are the edge.",
    "Spellthorn": "A champion won forty arena fights with it.",
    "Kreenfang": "A gythka blessed by a thri-kreen elder.",
    "Galefang": "A metal dagger from a mountain shrine. The clerics of the air hung it in the wind for a "
                "year.",
    "Greenbright": "An iron blade from the Green Age. It has been sharpened so often that it's half as long as it "
                   "was.",
    "Shadowseeker": "The head guard of the Draj slave pens carried this sword. Slaves bought spells to hide "
                    "from him. He found them anyway.",
    "Headsman": "A great axe of iron. The executioners of the arena used it until a champion took it from them.",
    "Linebreaker": "An iron blade on an agafari haft. One man held a city gate with it.",
    "Ironwhirl": "Two hooked iron blades on a chain. A dead guard in a buried temple wouldn't let go of it.",
    "Nightsliver": "A sliver of black glass from the lava rifts. It cut the assassin who hid it up his "
                   "sleeve.",
    "Searing Blade": "A blade of volcanic glass. The clerics of fire sang over it, and it has glowed like a coal ever since.",
    "Mindshard": "A psionicist shaped this obsidian blade with her mind alone. There isn't a tool mark on it.",
    "Glasshewer": "An axe with a head chipped from one block of obsidian. A slaver earned it by bringing "
                  "back forty runaways.",
    "Emberlash": "Two blades of volcanic glass on a cord of giant's hair. They glow when they're swung.",
    "Deepbiter": "A stone pick made by a dwarf of the Undermountain. Rock crumbles under it like dry earth.",
    "Gutterknot": "A knot of agafari root with an iron spike through it. Every gang boss of the Draj warrens has carried it.",
    "Windlash": "A sling braided with an elf's own hair.",
    "Skycutter": "A chatkcha of obsidian and crystal, blessed by the clerics of the air. It whistles on its "
                 "way back to your hand.",
    "Dunesong": "An elven bow of bone and sinew. The string sings when an arrow leaves it.",
    "Fine Bow": "A bow that took an old bowyer a whole year to make. He sold it once, and he bought it back "
                "the next day.",
    "Chill Arrows": "Arrows with frost on the shafts. The tips are cold enough to burn your fingers.",
    "Shocking Arrows": "Sparks jump between the tips of these arrows. Pick one up, and it stings your hand.",
    "Vampiric Arrows": "Arrows with a violet gleam at the tips. They're warm, as if they were alive.",
    "Inixhide": "Leather from the first inix ever broken to harness. A beast trainer wore it in the arena, and he "
                "died of old age.",
    "Chitinward": "A chest plate cut from a cilops' shell. It took a whole thri-kreen pack to bring the beast "
                  "down.",
    "Chitinward Arms": "The thri-kreen tooth marks in these arm plates go right through the cilops' shell.",
    "Chitinward Legs": "Leg plates cut from a cilops' shell. An elf stole them once, and thri-kreen hunters took "
                       "them back.",
    "Grey's Scale": "Metal scales the Druid of the Grey Isles made for his newborn son. The boy was "
                    "stolen away and never wore them.",
    "Gutterward": "A shield of agafari planks sealed with sewer pitch. It still smells of the Draj warrens.",
    "Ironbulwark": "An iron shield from the Green Age. A noble once sold a whole village to buy it.",
    "Arrowbane": "A silver circlet made for a caravan master. Raiders shot at him for years and never hit him.",
    "Sunking Crown": "The gold crown of a king who ruled before Draj was a city. A few of his gray hairs are "
                     "caught in it.",
    "Bracers/Defns": "Wrist cuffs with a spell in them. There are old knife marks across both.",
    "Ashen Robe": "A preserver's robe, once white. A defiler stole it, and his ash has turned it gray.",
    "Veiled Robe": "A robe of the Veiled Alliance. The wizard who wore it hid spells in the seams.",
    "Girdle/Back Def": "A belt made for a templar who was afraid of his own guards. The point of a knife is "
                       "stuck in the back of it.",
    "Girdle of Urnst": "A golden belt. Urnst wore it in the old tales, and swords never cut him.",
    "Boots/Elvenkind": "Soft boots sewn by the desert elves. An elf in these walked through a sleeping camp "
                       "and left with all its water.",
    "Boots of Speed": "Boots made for a messenger between the cities. In them he could outrun a crodlu.",
    "Cloak/Protectn": "A cloak with a spell in its weave. The tailor broke three knives cutting the cloth.",
    "Cloak/Elvenkind": "A gray cloak of spider silk, woven by the desert elves. A caravan once camped beside "
                       "an elf in one and never knew.",
    "Amulet/MagicRes": "An amulet that defilers wear when they fight each other. The stone is cloudy from old "
                       "magic.",
    "Ring/Protection": "A ring from the old schools of magic, made before the sorcerer-kings closed them.",
    "Tome/Understand": "A thick book by an old cleric of water. The writing gets shakier and shakier, and "
                       "the last page is half empty.",
    "Warden's Helm": "The helm of Haldren, the last Warden. He wore it when he held a mountain pass alone.",
    "Warden's Chest": "The breastplate of Haldren, the last Warden. He once walked out of a burning fort in it.",
    "Warden's Arms": "Bandits robbed the caravan that was taking these arm plates to Haldren's tomb. He was "
                     "buried without them.",
    "Warden's Legs": "Haldren's squire ran off to hide these leg plates, and he died for it.",
    # (the games' own, in place of their kind's line: from Alagorn's stories)
    "Llod's Rod": "Llod made this rod as a toy while he worked for a king. Nobody remembers the king's name.",
    "Swiftbite": "The man who made this bone sword wanted to win every fight. Thieves hunted him for years to get "
                 "it.",
    "Hornblade": "Renegade halflings in the south carve these swords from horn. They'd sooner cut you with one than "
                 "sell it.",
    "Draketooth": "A sword made from a drake's tooth. It had to be pulled while the drake was alive.",
    "El's Drinker": "The wizard El did great evil with this sword. They say it drank the blood of his enemies.",
    "Dark Flame": "A sword made centuries ago, as fine as any from the Green Age. The smith never put a mark on it.",
    # (the sequel's)
    "Agafari Sage": "A sword carved from agafari wood. The words cut into the blade could get a slave killed "
                    "for reading them.",
    "Sandstrider": "A light stone dagger with an elf's mark on it. A runner won it in a race that lasted "
                   "three days.",
    "Drakeclaw Glove": "A glove set with a drake's claws. A thief climbed the walls of Tyr with it.",
    "Ranger Boots": "Old boots. A ranger crossed the wastes in them for thirty years. The soles are still good.",
    "Cloud Helm": "A helm from a nest of air drakes, high in the clouds. What was left of its owner was in "
                  "the nest too.",
    "Dusk Robe": "A dark robe that a defiler wore for forty years. Leaves curl up and die when it brushes "
                 "past them.",
    "Scarab/Protectn": "A dark stone beetle on a gold chain. It was found on a dead man that nothing had dared to "
                       "touch.",
    "Ring/Strength": "A ring that feels far too heavy for its size. A stonecutter wore it and worked like two "
                     "men.",
    "Steadfast Ring": "A plain ring that belonged to a caravan guard. He lived to be ninety.",
    "Ring of Insight": "A ring that an old druid wore. People walked for days to ask for his advice.",
    "Wind Ring": "A ring with a wind of its own. It blows arrows out of the air, and sand into your friends' "
                 "eyes.",
    "El's Ring": "The ring of the wizard El, who had a clubfoot. He was quick on his feet when he wore it.",
    "Kalkin's Necklace": "A silver chain that shuts other minds out. Templars hate to see one on a man they're "
                         "questioning.",
    "Last Word": "A judge's staff from the Green Age. One end is worn flat from banging on the floor for silence.",
    "Judge's Collar": "A broad gold collar with a city's laws cut into it. The last few had to go on the inside.",
    "Wyrm Silk Robe": "Four hunters went out for the wyrm silk in this robe. Two came back.",
    "Ular's Collar": "A leather collar hung with bone claws. The old beast master put it on Ular so the "
                     "guards wouldn't throw her to the beasts.",
    "Messenger's Scroll": "A letter, rolled up tight. The messenger carried it inside his jerkin, and it smells like "
                          "him.",
    "Unsent Letter": "A letter to Tectuktitlay in a careful hand. It stops in the middle of a sentence.",
    "Belt of Might": "A broad belt with a heavy buckle. The man who wore it once lifted a kank over his head.",
    "Helm of Might": "An old leather helm from the arena. When its last owner died, it took four guards to "
                     "carry him out.",
    "Helm/Contempltn": "A bright metal helm, polished like a mirror. Something in the wastes looked into it and "
                       "turned to stone.",
}
NAMED = (("Flame Blade", "flame blade"), ("Shillelagh", "shillelagh"), ("Spiritual Hammer", "spiritual hammer"),
         ("Spirit Hammer", "spiritual hammer"), ("Rainbow", "rainbow"), ("Net", "net"), ("Arrow of", "arrows"),
         ("Heartseeker", "arrows"), ("Air lens", "air lens"), ("Bramble staff", "bramble staff"),
         ("Cloak/Displacmt", "displacement cloak"), ("Tome/Understand", "tome"), ("Manual/Quicknss", "manual"),
         ("Smoking Mirror", "smoking mirror"),
         ("Maca", "maca"), ("Ring/FireResist", "fire ring"), ("Cloak/Arachnida", "arachnida cloak"),
         ("Stoneheart", "stoneheart"), ("Moonlight", "moonlight"), ("Jaguar Helm", "jaguar helm"), ("Moonscale", "moonscale"),
         ("Braxat Shield", "braxat shield"))
ARMOUR_WORDS = (("Chitin", "chitin"), ("Drake", "drake"), ("Brgnd", "brigandine"), ("Brigandine", "brigandine"),
                ("Chain", "chain"), ("Promere", "chain"), ("Silk", "silk"), ("Ring ", "ring"), ("Scale", "scale"), ("Plate", "plate"), ("Hide", "hide"),
                ("hide", "hide"), ("Leather", "leather"), ("Helm", "helm"), ("Shield", "shield"))
CHEST, WAIST, ARM, FOOT, HAND, HEAD, NECK, CLOAK, FINGER = range(1, 10)  # (the type's +9: where it is worn)
WORN = {CHEST: "robe", WAIST: "girdle", ARM: "bracers", FOOT: "boots", HAND: "gloves", CLOAK: "cloak",
        FINGER: "finger ring"}
NECK_WORDS = (("Amulet", "amulet"), ("Scarab", "amulet"), ("Talisman", "amulet"), ("Pendant", "amulet"),
              ("Ruby", "gem"))
SL_SCROLL, SL_PSIONIC, SL_WANDS = 96, 99, range(70, 74)  # (Shattered Lands' spell and psionic scrolls, named
# by their spell or power; its wands: itemwatch)
LETTERS = "Messenger's Scroll", "Unsent Letter"  # (messengers.py: a scroll with no spell)
PACK_WORDS = (("Wand", "wand"), ("Llod's Rod", "rod"), ("Rod", "rod"), ("One-use Scroll", "scroll"),
              ("Bracelet", "psionic"), ("Powerstone", "psionic"), ("Lyre", "lyre"), ("Deck of", "deck"), ("Orb of", "orb"))
PACK_NAMES = {"Vulture": "vulture", "Shovel": "shovel", "Rope": "rope", "Junk": "junk", "Slavepen key": "key",
              "Genie Bottle": "genie bottle", "Bone Crank": "bone crank", "Statue Piece": "statue piece",
              "Wind Potion": "wind potion", "skull": "skull", "Tristram-heart": "crystal heart",
              "Degula's Tear": "gem", "Dreaming Eye": "gem", "Thieves' Tools": "thieves' tools", "Scroll": "rolled scroll",
              **dict.fromkeys(LETTERS, "rolled scroll"),
              "Potion": "potion", "Amulet": "amulet",
              **{name: "creature part" for name in ("Beetle Wing", "Butterfly Wing", "Fire Eel Tongue",
                                                    "Sand Howler Eye", "Mastyrial Sting")},
              "Pith Extract": "alchemy", "Dagolar Powder": "alchemy", "Jar of Slime": "alchemy",
              "Terror Bloom": "rare bloom", "Terror extract": "alchemy", "Meteor Metal": "meteor metal",
              "Metal Rod": "metal rod", "Sword Blank": "sword blank", "Bellows": "bellows",
              "Book of Focuses": "book", "Book of Guidance": "book", "Personal Diary": "diary", "a diary": "diary",
              "Elder's Bowl": "bowl", "Jar": "jar", "Empty Water Pot": "water pot", "Pot of Water": "pot of water",
              "broken pot": "broken pot", "Grain": "grain", "A pot of grain": "grain", "Heavy bones": "heavy bones",
              "Hero's Body": "remains", "Holy Relics": "relics", "Orb of Knowledge": "orb", "Horn": "horn", "Seedpod": "seedpod",
              "Skimmer Key": "skimmer key", "Toma's Tally Cord": "tally cord", "Golem's Heart": "golem heart", "Feather": "feather",
              **{name: name.lower() for name in ("Halfling Cure", "Halfling Bloom", "Old Metal Helm", "Living Coal",
                                                 "Black Earth", "Spring Water", "Jar of Wind", "Signet Ring",
                                                 "Black Relic", "Face-Binder", "Worn Mysk")}}  # (story things by name, from the walkthrough)
RAV_PACK_NAMES = {"Air drake hide": "air drake hide", "Fire drake hide": "fire drake hide", "Feyr Teeth": "feyr teeth",
                  "Voucher": "voucher", "Ore": "ore", "Skull": "giant skull", "Egg": "egg",
                  "Key": "rav key", **{name: "rav key" for _, name in ravager.KEYS.values()},
                  "Medallion": "medallion", "Berries": "berries", "Groza root": "groza root", "Conch": "conch", "Cork": "cork",
                  "Crowbar": "crowbar", "Plank": "plank", "Half of Flute": "half flute", "Flute": "flute",
                  "Rudder": "rudder", "Canvas": "canvas", "Mast": "mast", "Feather fan": "feather fan", "Dye": "dye",
                  "Tapestry": "tapestry", "Coal ember": "coal ember", "Thread": "thread", "Rune": "rune",
                  "Test tube": "test tube", "Beaker": "beaker", "Flask": "flask", "Wheel": "wheel",
                  "Whistle": "whistle", "Crystal rod": "crystal rod", "Cup of life": "cup of life",
                  "Fire ruby": "fire ruby", "Drake claws": "drake claws", "Shard": "mirror shard",
                  "Grappling hook": "grappling hook", "Mushroom": "mushroom", "Broken Weapon": "broken weapon",
                  "Orb": "orb", "Book": "book", "Poison": "poison", "Rock": "rock", "Mirror": "mirror",
                  "Glass sphere": "glass sphere", "Glass powder": "glass powder", "Plant": "plant",
                  "Plant spray": "plant", "Herb": "herb", "Weed": "plant", "Goop": "goop", "Flayer ichor": "flayer ichor",
                  "Cosmic scepter": "cosmic scepter", "Map": "map", "Note": "note", "Cloth": "cloth",
                  "Bottle": "bottle", "Sword shard": "sword shard", "Cracker": "cracker", "Bird": "bird",
                  "Bust": "bust", "Scroll": "rolled scroll",
                  "Coins": "coins", "Stick": "stick", "Hoe": "hoe", "Jar": "jar",
                  **{name: "ingredient" for name in ("Baya leaf", "Erdlu blood", "Randar", "Hervelian", "Bartini",
                                                     "Garvinalia", "Gavinalia", "Sethuli oil")}}
# (the sequel's, from its walkthroughs; its names, which Shattered Lands' never are: "Crystal rod", not "Crystal Rod")
VULTURE_MEAL = True  # (the cooked vulture switch, from the dice log: the vulture's blurb hints at a meal)
CLOTHES = ("Pants", "Shirt", "Tunic", "Coat", "Robes", "Vest", "Hat")  # (worn clothing, the sequel's Pants,
# Robes, Vest and Hat; its Hat is marked as a helm)
HEAD_WORDS = (("Ioun", "ioun stone"), ("Crown", "crown"), ("Circlet", "circlet"), ("Arrowbane", "circlet"))
FRUIT = ("Apple", "Banana", "Corn", "Grapes", "Guava", "Lemon", "Lime", "Orange", "Passion Fruit", "Pear",
         "Starfruit", "Fruit")
TEXTS = b"TXT1"  # (after the powers: a program that doesn't know it stops before it)
ITEM_ROW = "<32s24s4s24s224s224s128s40s"  # name, kind, the hands for each member (1, 2; 0: not a weapon), heading,
# sentence, INFO, blurb, the full name (FULL_NAMES; empty when the game's is whole)
FULL_NAMES = {  # (the names the games cut short to fit their small item box, whole on the wide parchment)
    "Lantern/Light": "Lantern of Continual Light", "Lantern/Dark": "Lantern of Continual Darkness",
    "Ring/Protection": "Ring of Protection", "Cloak/Protectn": "Cloak of Protection",
    "Boots/Elvenkind": "Boots of Elvenkind", "Cloak/Elvenkind": "Cloak of Elvenkind", "Cloak/Displacmt": "Cloak of Displacement",
    "Ring/FireResist": "Ring of Fire Resistance", "Cloak/Arachnida": "Cloak of Arachnida",
    "Bracers/Defns": "Bracers of Defense", "Helm/Contempltn": "Helm of Contemplation",
    "Amulet/MagicRes": "Amulet of Magic Resistance", "Girdle/Back Def": "Girdle of Back Defense",
    "Girdle of Urnst": "Golden Girdle of Urnst", "Tome/Understand": "Tome of Understanding", "Manual/Quicknss": "Manual of Quickness in Action",
    "Metal Detection": "Wand of Metal Detection", "Brgnd. Arm Armor": "Brigandine Arm Armor",
    "Brgnd.Chst Armor": "Brigandine Chest Armor", "Brgnd.Leg Armor": "Brigandine Leg Armor",
    "Scarab/Protectn": "Scarab of Protection", "Ring/Strength": "Ring of Strength",
    "Bow/Accuracy": "Bow of Accuracy",
}
_last_items: Optional[bytes] = None
_kinds: Dict[Tuple[int, int], Tuple[str, str, bool, str]] = {}
_powers: Dict[bytes, list] = {}  # ({itempowers.key: an item's rows}, read once as the names are)


def _blurb_key(gd, item_type: int, name: str, typ: bytes, kind: Optional[int]) -> str:
    """BLURBS' key for an item: its name's (a spell's weapon, the net, arrows), its weapon kind's, or its
    armour's by its name, its type's other names, its slot and material; "" for none."""
    from . import restrict
    for word, key in NAMED:
        if name.startswith(word):
            return key
    if "Arrows" in name or name == "Arrow":
        return "arrows"
    low = name.lower()  # (the lights, whatever their type says: the sequel's names are capitals)
    if low == "torch":
        return "torch"
    if low.startswith("lantern/"):
        return "dark lantern" if low == "lantern/dark" else "light lantern"
    if "lantern" in low:
        return "lantern"
    if low.startswith("eternal light"):
        return "light coin"
    sequel = type(gd).__name__ == "RavGameData"
    if not sequel and item_type == SL_SCROLL and name not in LETTERS:  # (named "Scroll", as the story's are)
        return "spell scroll"
    if name in PACK_NAMES or name in RAV_PACK_NAMES or name in CLOTHES:
        return _worn_key(typ, name)
    if kind is not None:
        return specialize.KINDS[kind]
    if len(typ) < game.ITEM_TYPE_SIZE:
        return ""
    if restrict.is_chitin(typ):
        return "chitin"
    if typ[9] == NECK:  # (the sequel's Scarab of Protection and Fire Ruby are marked as armour)
        return _worn_key(typ, name)
    if restrict.is_shield(typ):
        return "metal shield" if restrict.material(typ) == restrict.METAL else "shield"
    if not restrict.is_armour(typ):
        if not sequel and item_type == SL_PSIONIC:
            return "psionic"
        if not sequel and item_type in SL_WANDS:
            return "wand"
        return _worn_key(typ, name)
    for word, key in ARMOUR_WORDS:
        if word in name:
            return key
    if item_type in (game.PLATE_CHEST_TYPE, game.PLATE_ARMS_TYPE, game.PLATE_LEGS_TYPE):
        return "plate"
    if typ[9] == HEAD:
        return "helm"
    # (SL's leather pieces, and leather armour named for its magic: Shimmer Armor)
    plain = name.split(" +")[0] in ("Armor", "Arm Armor", "Chest Armor", "Leg Armor") or "Shimmer" in name
    return "leather" if plain and restrict.material(typ) == restrict.LEATHER else "armour"


def _worn_key(typ: bytes, name: str) -> str:
    """BLURBS' key for a thing that is neither weapon nor armour: by where it is worn (bracers and robes by
    restrict's tests), a head's or neck's by its name; lights, and fruit, gems, books, wands, rods and the like
    in the pack, by name; "" for none."""
    from . import restrict
    slot = typ[9]
    if name in PACK_NAMES:
        key = PACK_NAMES[name]
        return "vulture meal" if key == "vulture" and VULTURE_MEAL else key
    if name in RAV_PACK_NAMES:
        return RAV_PACK_NAMES[name]
    if name.endswith((" Journal", " Book")):  # (Nagi's Journal is marked for the hands)
        return "journal"
    if name in CLOTHES:  # (the sequel's Shirt in the pack, worn nowhere, too)
        return "clothing"
    if name == "Gem" or name.endswith(" Gem"):  # (one of the sequel's is marked for the hands)
        return "gem"
    if slot == HAND and not ("Glove" in name or "Gauntlet" in name):  # (the sequel's Cosmic Scepter, Rock)
        return ""
    if slot == ARM and not restrict.is_bracers(typ) or slot == CHEST and not restrict.is_robe(typ):
        return ""
    if slot == WAIST and not ("Belt" in name or "Girdle" in name):
        return ""
    if slot in WORN:
        return WORN[slot]
    words = {HEAD: HEAD_WORDS, NECK: NECK_WORDS + (("", "necklace"),)}.get(slot)
    if words is not None:
        return next((key for word, key in words if word.lower() in name.lower()), "")
    if slot == 0 and name in FRUIT:
        return "fruit"

    if slot == 0 and name.startswith("Manual"):
        return "manual"
    if slot == 0 and name.startswith(("Tome", "Spellbook")):
        return "tome" if name.startswith("Tome") else "spellbook"
    if slot == 0 and name not in ("Metal Rod", "Crystal Rod"):
        low = name.lower()  # (the sequel's "Psionic powerstone")
        key = next((key for word, key in PACK_WORDS if low == word.lower() or low.startswith(word.lower()) or
                    low.endswith(" " + word.lower())), "")
        if key:
            return key
    if slot == 0 and name.lower().startswith("bag"):
        return "bag"
    return "gem" if slot == 0 and (name == "Gem" or name.endswith(" Gem")) else ""


def _text(value: str, size: int) -> bytes:
    return value.encode("cp437", "replace")[:size - 1]


def item_rows(gd) -> Optional[bytes]:
    """DSI4, the names of the party's half-giants who hold a two-handed weapon in one hand (16 bytes
    for each member, empty for the rest), the number of rows, then a row for each item of the game's item
    table that has a blurb, by its name as the item box shows it (without its plus): a weapon's kind, the
    hands each party member needs (1, 2, or 1 for a half-giant with the Options' rule; 0 for no weapon),
    its trait, its blurb and its full name where the game cuts it short; then the items' powers (itempowers.block);
    then TEXTS, how many, and the blurb of each item that isn't its name's (a spell's Scroll beside the story's): type, name, blurb."""
    try:
        items = game.far_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
        table = gd.guest.read(items, itemgate.ITEM_RECORDS * game.ITEM_SIZE)
        types = game.far_pointer(gd.guest, gd.ds, game.ITEM_TYPES_PTR)
    except Exception:
        return None
    if len(table) < itemgate.ITEM_RECORDS * game.ITEM_SIZE:
        return None
    one_hand = []
    for member in range(game.PARTY_SIZE):
        sheet = gd.sheet(member)
        one_hand.append(len(sheet) > game.SHEET_RACE and sheet[game.SHEET_RACE] == game.RACE_HALF_GIANT
                        and bool(game.RULES_IN_FORCE & game.RULE_HALF_GIANT))
    rows: Dict[str, bytes] = {}
    texts: Dict[str, bytes] = {}  # (each row's blurb)
    others: Dict[Tuple[int, int], bytes] = {}
    powers: Dict[bytes, list] = {}
    unnamed: Dict[Tuple[int, int], Tuple[str, str, bool, str, bool]] = {}  # (this poll's only: see below)
    for at in range(0, len(table), game.ITEM_SIZE):
        rec = table[at:at + game.ITEM_SIZE]
        item_type, name_index = struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], struct.unpack_from("<H", rec, game.ITEM_NAME)[0]
        kind = specialize.kind_of(item_type)
        if kind is None:  # (the sequel's Bloodletter, Promere Hammer and Jasmine by their nearest kind)
            kind = specialize.spec_kind_of(item_type)
        key = (item_type, name_index)
        entry = _kinds.get(key) or unnamed.get(key)
        if entry is None:
            name = gd.item_name(name_index)
            typ = gd.guest.read(types + item_type * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE) if types else b""
            blurb = _blurb_key(gd, item_type, name, typ, kind) or "thing"  # (Daaki: every item says something)
            weapon = kind is not None and blurb == specialize.KINDS[kind]
            wielded = weapon or blurb in ("net", "flame blade", "shillelagh", "spiritual hammer", "rainbow")
            entry = (name, specialize.KINDS[kind] if weapon else "", wielded and gd.two_handed_type(item_type),
                     blurb, wielded)  # (the Rainbow spell's bow takes both hands, as its box says: Recompiled's #563)
            # (a name not read yet, "item N", the names' table not there yet: kept for this poll alone and
            # looked up again at the next, Codex's #891)
            (unnamed if name.startswith("item ") else _kinds)[key] = entry
        name, family, both, blurb, wielded = entry
        if not blurb or name.startswith("item "):
            continue
        its = itempowers.key(rec)
        if its not in powers:
            if its not in _powers:
                typ = gd.guest.read(types + item_type * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE) if types else b""
                _powers[its] = itempowers.rows(gd, rec, typ, name, blurb)
            powers[its] = _powers[its]
        text = _text(OWN_BLURBS.get(name) or BLURBS.get(blurb, ""), 128)
        if texts.setdefault(name, text) != text:
            others[key] = text
        if name in rows:
            continue
        shown = name.lower() if family and sorted(name.lower()) == sorted(family) else family  # (the sequel's Chatchka)
        trait = TRAITS.get(family)
        if trait and trait[3] and not game.RULES_IN_FORCE & trait[3]:
            trait = None
        pair = item_type in game.CAHULAKS_TYPES  # (a blade in each hand: both hands, a half-giant's too)
        hands = bytes((1 if not both or (one_hand[m] and not pair) else 2) if wielded else 0
                      for m in range(game.PARTY_SIZE))
        heading, sentence, info = trait[:3] if trait else ("", "", "")
        rows[name] = struct.pack(ITEM_ROW, _text(name, 32), _text(shown[:1].upper() + shown[1:], 24), hands,
                                 _text(heading, 24), _text(sentence, 224), _text(info, 224),
                                 text, _text(FULL_NAMES.get(name, ""), 40))
    names = b"".join(struct.pack("16s", _text(gd.creature_name(m) if one_hand[m] else "", 16))
                     for m in range(game.PARTY_SIZE))
    return b"DSI4" + names + struct.pack("<H", len(rows)) + b"".join(rows[n] for n in sorted(rows)) + \
        itempowers.block({at: lines for at, lines in powers.items() if lines}) + \
        TEXTS + struct.pack("<H", len(others)) + b"".join(struct.pack("<HH128s", *at, others[at]) for at in sorted(others))
