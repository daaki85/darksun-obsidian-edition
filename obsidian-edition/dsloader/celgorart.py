"""Celgor's own pictures (celgor.py): his map figure, walking and standing (15 frames, in the order of the
arena Defiler's picture 2123) and fighting (12 frames, as 2124), and his talk portrait (32 x 32), painted for
the mod by Codex at Daaki's ask (2026-12-14, pull request #854; the sources are art/celgor/*.png).

The figure's frames are indexes of the game's palette, 0 clear; the portrait's of the portraits' palette
(GPLDATA's PAL 1), only 16-79 and 128-223. Each blob is zlib, base64: for each frame its width and height
(a byte each), then its rows (tests/test_celgor_figure.py checks them against the PNGs).
"""

import base64
import zlib
from typing import List, Optional

Rows = List[List[Optional[int]]]

WALK = (
    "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"
    "4UDJhOf+NAJXM8a5YxYwSwvyPM3AdoCZ9ZCEhxkXLjzLPNBypedZFk5n+SwmlX4PjzJH/YiwKhDqSMYkTaW5IA5xbXmAgW1J"
    "uN3LVgsm98xR/KaoBUTZKtZVV9FUyi8AGddXMvNa9xhniBldLAW2yLgJ7dYQx3Rz1Qid3QAs+6+ZHJBM/obK/hPGvkHhBoRb"
    "DG4guEXgFoDr/AX66trjx/QZVkV2ewk3t54+1lUWSezl2UsDfE0KCUTtWQf0rGfPJDB6ea6ZPDuQBxwthFKeGTwDE+c17RK1"
    "NZXnS9drlq5pINZVNuSyXyruF5pdu6pXiNgQ0C31fNxAa0s4txjdQnQg9F9jtZyvaS5WNRfrmug2piubCEzXNqP7bHWTZ0zW"
    "NzkQuxXO0YxYGkzoIjZpUrii6wCCayd3ftMAKGxn41ZCEFIZP4UvjYxiPvRBnLK8OXqBAtmKrmr3+lJwI1ACJzhlVMnYHjK+"
    "RM0U4QDVe1WF7LDJ8j2rLt2aZenLOVVd3js5CZH36jrF4jIEQlt6mcLAPckkryxRxWSNisenLzLWnHK0h5zqxiKtK4ldppZn"
    "zZLLoVl6eX16lmAXCinW41kuybvX48vzMSxsW17K1s/17uXJxQwKOMlWc6+laoon8ohx2lD5PD0OZZ4U/BhL2X9pdh8UOPk5"
    "73t2k56Z9N3zUfXEp2ffwz8pzoSPnYf+UHXZ0WG5SdEo7yHp5GCgIeR3cisOXejq00GjR79/2kc1i+oWq8dS0JVOExlYefn1"
    "0YLm2lutwNBv32fxFT7WAFkjJEqXiETJghGOzSFhAAIl4yu9tw4TMynr7xacWMHsHPvXIA3aPg1SAE/WXw1UQDtUiu7mGVyi"
    "NGLMSsQ2UAvHyiQoS9LmYRQ0dzgZtprjgEtr4R4844+8TzlQ82CBourdBWF3Oqws8QvRN0XDUoTnKKvUXByqy/P7Yjmien+b"
    "l7nKv1yd24lbSJ97icpWSFi1mPWV8ZU3Zh4lWmrN/yw19yVHKxitUNRDNJEfx5Aeh1JGSIw7ydZ5iqadrId0W+7ThH45FXWv"
    "IjEkiV+4Z8WhOXiZsjHMp0QZoh5ej9mBPQpNHBxJ8mKBbAq3zoRda87J4+OjUg103hmX5Nfm4KF3AgCltAtR1emKYaGqKrc+"
    "1YmNOONT5dIOffE7G5hXde3efnSrB1T1cPTZHy8iFCuqUwTsi5zmirF4x7a51DDn9D/99uZ4"
)
FIGHT = (
    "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"
)
FACE = (
    "eNo9kl2KwzAMhK+y9+hz0l7LktBzEMaEPU6g+xJY4r/sdXaUn5o2NP080njkr6/X6/X07/M5WYxmExHLgtdxxGccbzxRTPM8"
    "pxQj2STLeC0gF5Ol+ft7TjO4eYX64a7mU31SEl5quzYc8rpYTFjoDyrCrfZaLo7V2xSja+GPRUgcZ8eD47Z3cr27Q3Mqj94u"
    "fuhrb5ZgO5p3ZzHesSGPw0ffIhN4hNiEokjr4OMwDKe+w/ocoUUJSqpCveUBBQ5eKiDEYlEMSSipcM2DrydizNX9BIusobS3"
    "VGHD+83RIIQ1rGxhXUN4wJ+QVhS7ufDvVoOYrlv7FUb/YqorifvDIYVJVGISDeubUR0ZKppBf4Rg5uZTQvLylugH0TUo3zy6"
    "f8KD9YcRszB79Y/eTy0YcGJJihmhOiJQvfkIjIKm4Y3/YYYfsHIc8OTkufj4TBG/yANTPI5/cZj3wdFkiA5r0TOdwTMupfjB"
    "wrHQWOWB4nCXi+v9LiAAjMbHi8vj7gJzKDXXYej73iv5iVACakYtYJLSa8/A/W/3An47PBgXB8GPgsK9QFyxRxcffTJzecAV"
    "nPLJvXvpe9VFyLu7HBmQOu+ANZdjQ/a65wkIETrecSuwci697fVAGgj378K9AW7Oa0OF4MlQ9DYn9tYb+Oav7a+iLwYFhycG"
    "zeDYgQUzexVQuNhudc7bP6BsM5E="
)


def frames(blob: str, clear: bool = True) -> List[Rows]:
    """BLOB's frames as rows of indexes (0 as None where CLEAR)."""
    raw, out, at = zlib.decompress(base64.b64decode(blob)), [], 0
    while at < len(raw):
        w, h = raw[at], raw[at + 1]
        at += 2
        out.append([[None if clear and p == 0 else p for p in raw[at + y * w:at + (y + 1) * w]] for y in range(h)])
        at += w * h
    return out


def walk() -> List[Rows]:
    return frames("".join(WALK))


def fight() -> List[Rows]:
    return frames("".join(FIGHT))


def face() -> Rows:
    return frames("".join(FACE), clear=False)[0]

