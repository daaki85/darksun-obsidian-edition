"""SSI pictures without stock placements. Read only from the owner's installations, the Dragon from their copy of
Crimson Sands (crimsonsands.py)."""
import struct

from . import art, crimsonsands, icons, isles, ravdress

FACES = {"sl": (34, 89, 90, 111), "wotr": (9, 13, 38, 53, 78, 85, 114, 148, 171, 172, 174)}
# Source game, picture and frame. Only the giant uses a whole figure bank.
PICTURES = {
    "ssi/cold-campfire": ("sl", 989, 0),
    "ssi/lit-campfire": ("sl", 989, 1),
    "ssi/magic-circle": ("sl", 1235, 0),
    "ssi/giant": ("wotr", 2900, None),
}
CRIMSON, DRAGON = "crimson", "ssi/dragon"  # (neither game's own: no map needs the other game for it)
# Each destination can have a different palette, even on two copies of the same map.
CAMPFIRE = 8103


def key(ref):
    name = ref.get("art") if isinstance(ref, dict) else None
    if isinstance(name, str) and (name in PICTURES or name == DRAGON):
        return name


def origin(name):
    """The game NAME's picture comes from, and its number there."""
    return (CRIMSON, crimsonsands.DRAGON) if name == DRAGON else PICTURES[name][:2]


def label(name):
    return name.split("/")[1].replace("-", " ").title()


def motion(script):
    """SCMD 2900 stops at the east attack. Keep its original slots and
    append the other directions to a private copy. West has its own swing.
    """
    slots = list(struct.unpack_from("<36H", script))
    step = struct.Struct("<BBBbbBBB")
    steps = list(step.iter_unpack(script[2*len(slots):]))

    def add(slot, poses):
        slots[slot] = len(steps)
        steps.extend(poses)

    # Strides, anchors and end flags come from the corresponding SSI walk.
    for dest, source in ((15, 7), (23, 7), (24, 8), (25, 9), (31, 7)):
        poses = []
        for frame, delay, flags, dx, dy, x, y, extra in steps[slots[source]:]:
            if dest >= 23:
                flags |= 4
                dx = -dx
            if dest in (15, 23):
                dy = -dy
            poses.append((frame, delay, flags, dx, dy, x, y, extra))
            if flags & 2:
                break
        add(dest, poses)
    # South and the west swing are in the walking bank. Return to stance
    # after the swing, as the north and east attacks do.
    flag = steps[0][2] & ravdress.WR_PARTY_FLAG
    south = (0, 0, flag | 2, 0, 0, 16, 47, 0)
    add(16, [south])
    add(17, [(6+i%2, 0, flag | (2 if i == 3 else 0), 0, 8, 16, 48, 0) for i in range(4)])
    for slot, first, anchors, stance in (
            (20, 3, [(21, 32), (15, 48), (16, 47)], south),
            (28, 14, [(42, 32), (30, 48), (32, 47)], steps[slots[24]])):
        add(slot, [(first+i, 0, flag, 0, 0, x, y, 0) for i, (x, y) in enumerate(anchors)] + [stance])
    return struct.pack("<36H", *slots) + b"".join(step.pack(*pose) for pose in steps)


def build(imports, ref):
    from . import areaart
    name = ref["art"]
    if name == DRAGON:
        return isles.build(imports, ref)
    game, bmp, frame = PICTURES[name]
    stock = imports.stock
    local = game == stock.game
    source = stock if local else stock.other
    obj = imports.allocate(f"art {name}", creature=frame is None)
    img = source.objects["BMP ", bmp]
    if frame is None:
        # Private picture so completing the movement never changes SSI's scripts.
        pic = imports.figures.setdefault(name, obj)
        if pic == obj:
            combat = source.objects["CBMP", bmp]
            script = motion(source.objects["SCMD", bmp])
            if not local:
                script = areaart.animation(script, reverse=True)
                mapping = stock.mapping(imports.palette)
                img = areaart.picture(img, mapping)
                combat = areaart.picture(combat, mapping)
            imports.chunks["SCMD", pic] = script
            imports.chunks["BMP ", pic] = img
            imports.chunks[("CBMP", pic) if local else ("BMP ", pic+1)] = combat
        imports.chunks["RDFF", obj] = isles.creature(stock, imports.objects, ref, obj)
        imports.chunks["OJFF", obj] = struct.pack("<Hhh6xHH", 16, 16, 47, pic, 0 if local else pic)
    else:
        if len(ref) != 1:
            raise ValueError(f"Unexpected properties for {name}")
        width, height, rows = art.decode_frame(img, frame)
        palette = source.scripts["PAL ", 10]
        mapping = areaart.colours(palette, imports.palette, reverse=stock.game == "sl", same_game=local)
        data = icons.recolour_frames(icons.encode(rows), mapping)
        pic = CAMPFIRE + imports.area if name == "ssi/lit-campfire" else obj
        for chunks in (stock.resources, imports.objects):
            if ("BMP ", pic) in chunks:
                raise ValueError(f"Picture {pic} already in use")
        imports.chunks["BMP ", pic] = data
        imports.chunks["OJFF", obj] = struct.pack("<Hhh6xHH", 16, width//2, height//2 if bmp == 1235 else height-8, pic, 0)
    return obj


class Catalogue:
    game = "ssi"

    def __init__(self, stock, palette, area):
        from . import areaart
        self.palette = palette
        imports = areaart.Imports(stock)
        imports.palette, imports.area = palette, area
        self.names, self.ids, self.refs, self.objects = {}, {}, {}, {}
        try:
            stock.other
        except (ValueError, OSError):
            available = [stock.game]
        else:
            available = [stock.game, stock.other_game]
        if crimsonsands.find():
            available.append(CRIMSON)
        for i, name in enumerate((*PICTURES, DRAGON), 1):
            if origin(name)[0] in available:
                self.ids[name] = i
                self.names[i] = label(name)
                self.refs[i] = {"art": name}
                obj = imports.resolve(self.refs[i])
                self.objects["OJFF", i] = imports.chunks["OJFF", obj]
        self.objects.update({k: v for k, v in imports.chunks.items() if k[0] == "BMP "})
