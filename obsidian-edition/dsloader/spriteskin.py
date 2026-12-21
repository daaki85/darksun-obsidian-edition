"""Sunlit flesh on the registered party poses, underneath the equipment layers."""

from . import classoutfits, greyhair, spriteparts as sp


class Skin(int):
    """Keep the old index for fitting and shading gear. Only surviving paint gets the new shade."""
    def __new__(cls, original, shade):
        pixel = super().__new__(cls, original)
        pixel.shade = shade
        return pixel


def shattered(p):
    return p.shade if isinstance(p, Skin) else p


# Match by lightness, keeping the pale glints at the very top of the ramp.
SUN = {144: 139, 145: 139, 146: 140,
       147: 141, 148: 142, 149: 143}


def _lines(parts):
    """Paired strokes under the pectorals, shorter ones either side of the belly."""
    if parts.facing != sp.FRONT or not parts.shoulders or not parts.waist:
        return set()
    top, left, right = parts.shoulders
    middle = (left + right) // 2
    chest = top + (parts.waist - top) // 2
    span = 3
    lines = {(middle + side * i, chest - (i == span))
             for side in (-1, 1) for i in range(1, span + 1)}
    for y in range(chest + 2, parts.waist, 2):
        lines.update((middle + side * i, y) for side in (-1, 1) for i in (1, 2))
    return lines


def mark(out, rows, model, frame, combat, parts, costume, pad, own):
    """Tag skin on the undressed canvas. A weapon painted in the same colour replaces the tag."""
    # Both half-giants and the Mul keep their original colours in both games.
    if model in (2072, 2074, 2093) or model not in classoutfits.MAP_OUTFITS.values():
        return
    lines = _lines(parts)
    keep = set(own.parts.hair) if own else greyhair.hair(rows, model, frame, combat)
    if costume:
        keep.update(costume.regions[classoutfits.BOW])
        keep.update(costume.belt or ())
        # The human and half-elf women wear red leather shoes on the skin ramp.
        if model == 2099:
            keep.update(costume.regions[classoutfits.LEFT_FOOT])
            keep.update(costume.regions[classoutfits.RIGHT_FOOT])
    head = set(parts.hair)
    h = parts.head
    hair = greyhair.COLOURS.get(model, sp.MODELS[model][2])
    for y, row in enumerate(out, -pad):
        for x, p in enumerate(row, -pad):
            if p is None or not 130 <= p <= 153 or (x, y) in keep:
                continue
            if p in hair and ((x, y) in head or parts.facing is None):
                continue
            shade = p
            # Protect the face above the shoulders, including the half-elf's
            # one-pixel nose. It still needs the sequel's skin translation.
            if h and parts.shoulders and h.top <= y < parts.shoulders[0] and h.left <= x <= h.right:
                row[x + pad] = Skin(p, p)
                continue
            if (x, y) in lines and (x, y) not in head:
                shade = 134
            elif p in SUN or p == 131:
                # Follow the light-facing edges of each muscle. Keep a pink
                # transition on the far side.
                left = row[x + pad - 1] if x + pad else None
                edge = left is None or not 144 <= left <= 153
                if p == 131 and edge:
                    if model in classoutfits.DWARVES:
                        shade = 137
                    elif model == 2095 or left in (132, 133, 134):
                        shade = 132
                elif p in SUN and edge:
                    shade = SUN[p]
            row[x + pad] = Skin(p, shade)
