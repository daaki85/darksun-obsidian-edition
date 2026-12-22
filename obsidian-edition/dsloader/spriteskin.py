"""Restore the native figure’s ink and skin strokes underneath equipment."""

from . import classoutfits, greyhair, spriteparts as sp


class Skin(int):
    """Keep the old index for fitting and shading gear. Only surviving paint gets the new shade."""
    def __new__(cls, original, shade, ravager=None):
        pixel = super().__new__(cls, original)
        pixel.shade = shade
        pixel.ravager = shade if ravager is None else ravager
        return pixel


def shattered(p):
    return p.shade if isinstance(p, Skin) else p


# Deep folds and outlines on the native party models (L* below 25).
# Use the source only for light and shade. Never transfer clothing colours.
DARK = frozenset((16, 17, 18, 19, 20, 48, 69, 88, 89, 90, 91, 92, 112, 113,
                  128, 129, 158, 159, 174, 175, 188, 195, 203, 204, 207, 208, 209, 254))


def _shade(p, source, model, edge, half_elf):
    """Follow the original arm strokes. In the space once filled by cloth,
    use the folds to place shadows but keep the bare drawing's highlights.
    """
    if model == 2068:  # The halfling man already has more ink than his model.
        return p
    if source in DARK:
        if edge:
            # The giants and halflings already have a continuous dark rim.
            if model in (2070, 2072, 2074):
                return p
            if model in classoutfits.ELVES and p >= 145:
                return p
            if model == 2093 and p >= 139:
                return p
            if model == 2099 and not half_elf and p >= 144:
                return p
            return 254 if source == 254 else 129
        if model in classoutfits.ELVES and p in (130, 131):
            return p
        if p <= 138:
            return 254 if source == 254 and p in (133, 134, 135) else 129
        if p <= 145:
            return 128 if source == 254 or model in (2072, 2074) else 131
        if p == 146:
            return 131
        # A single hard glint beside a black crease, as on the stock upper arm.
        if p >= 147 and source == 254:
            return min(153, p + 2)
    # A half-elf woman's narrower cut exposes an extra strip at the side.
    if model == 2099:
        if half_elf and source is None and (p < 135 or edge):
            return 129
        return p
    if source in range(130, 154):
        return source
    return p


def _edge(out, x, y):
    return (x == 0 or y == 0 or x == len(out[y]) - 1 or y == len(out) - 1
            or out[y][x-1] is None or out[y][x+1] is None
            or out[y-1][x] is None or out[y+1][x] is None)


# SL midtones in order from shade to light. The front of the abdomen
# catches a short strip of light immediately below the Gladiator strap.
_TORSO = {134: 133, 133: 132, 132: 131, 131: 130, 130: 144}
_RIBS = {134: 132, 133: 130, 132: 144, 131: 145, 130: 146, 144: 147, 145: 148}


def _torso(model, parts, costume):
    """Keep native tunic shadows from merging with the shoulder strap.
    Follow the chest mask as the body turns and bends, leaving arm strokes alone.
    """
    torso, lit = set(), set()
    if model not in (2095, 2099, *classoutfits.ELVES) or not parts.shoulders or not parts.waist:
        return torso, lit
    for x, y in costume.regions[classoutfits.CHEST]:
        if parts.facing == "front":
            lit.update(((x + 1, y), (x, y + 1)))
        for row in range(max(parts.shoulders[0], y - 1), min(parts.waist, y + 3)):
            torso.update((col, row) for col in range(x - 2, x + 3))
    for region in (classoutfits.ARMS, classoutfits.FOREARM):
        torso.difference_update(costume.regions[region])
    return torso, lit


def _woman_shadow(p, shade, edge):
    """2099 has a dark contour, while 779 carries the shadow inside the arm."""
    if edge:
        sl = 129 if 132 <= p <= 134 and shade not in DARK else shade
        wr = 134 if shade == 129 and p != 134 else shade
        return Skin(p, sl, wr)
    if shade not in DARK and (130 <= shade <= 134 or shade in (144, 145) and p == shade):
        return Skin(p, 129 if shade in (133, 134) else 128)
    return Skin(p, shade)


def mark(out, rows, model, frame, combat, parts, costume, pad, own):
    """Tag skin on the undressed canvas. A weapon painted in the same colour replaces the tag."""
    if not costume:
        return
    source = own.source if own else rows
    keep = set(own.parts.hair) if own else greyhair.hair(rows, model, frame, combat)
    keep.update(costume.regions[classoutfits.BOW])
    keep.update(costume.belt or ())
    # The human and half-elf women wear red leather shoes on the skin ramp.
    if model == 2099:
        keep.update(costume.regions[classoutfits.LEFT_FOOT])
        keep.update(costume.regions[classoutfits.RIGHT_FOOT])
    torso, lit = _torso(model, parts, costume)
    head = set(parts.hair)
    h = parts.head
    hair = greyhair.COLOURS.get(model, sp.MODELS[model][2])
    for y, row in enumerate(out, -pad):
        for x, p in enumerate(row, -pad):
            if p is None or not 129 <= p <= 153 or (x, y) in keep:
                continue
            if p in hair and ((x, y) in head or parts.facing is None):
                continue
            if own and (x, y) in own.ears and p == rows[y][x]:  # (skin where the source has none, but no shadow)
                row[x + pad] = Skin(p, p)
                continue
            sx = own.back(x, y) if own and own.back else x
            original = source[y][sx] if 0 <= y < len(source) and 0 <= sx < len(source[y]) else None
            if p == 129 and not (model in (2072, 2074) and original in range(130, 154)):
                continue
            shade = p
            if not (h and parts.shoulders and h.top <= y < parts.shoulders[0] and h.left <= x <= h.right):
                edge = _edge(out, x + pad, y + pad)
                if not edge and (x, y) in torso:
                    shade = (_RIBS if (x, y) in lit else _TORSO).get(p, p)
                else:
                    shade = _shade(p, original, model, edge, own is not None)
                if model == 2099 and own is not None:
                    row[x + pad] = _woman_shadow(p, shade, edge)
                    continue
            row[x + pad] = Skin(p, shade)
