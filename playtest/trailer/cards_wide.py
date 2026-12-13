# cards_wide.py: the 2026-12-09 cut's title and end cards (card.py, /tmp/trailer/cards).
import card
C='/tmp/trailer/cards/'
card.shadowed(['DARK SUN','Obsidian Edition','Shattered Lands  +  Wake of the Ravager'], C+'title.png', y=330, band=False,
    sizes=[170,86,44], fonts=['MarcellusSC-400','MarcellusSC-400','AlegreyaSans-500'], colors=[(240,150,60),card.SAND,(205,190,170)], gap=34)
card.shadowed(['DARK SUN  ·  Obsidian Edition 2.21','Dark Sun Recompiled 0.2 (alpha) for the wide view',
    'A free, open-source mod. Bring your own copy of both games (GOG).',
    'Manual: daaki85.github.io/darksun-obsidian-edition','github.com/daaki85/darksun-obsidian-edition',
    'Music from Dark Sun: Shattered Lands (1993) by SSI, from the original game.'],
    C+'end.png', y=270, band=False, sizes=[84,44,40,44,44,28],
    fonts=['MarcellusSC-400','AlegreyaSans-500','AlegreyaSans-500','AlegreyaSans-700','AlegreyaSans-700','AlegreyaSans-400i'],
    colors=[(240,150,60),(220,205,185),(220,205,185),card.SAND,card.SAND,(150,140,130)], gap=38)
