import sys; sys.path.insert(0,'/tmp/trailer/tools')
import card
C='/tmp/trailer/cards/'
card.shadowed(['DARK SUN','Obsidian Edition','Shattered Lands  +  Wake of the Ravager'], C+'title.png', y=340, band=False,
    sizes=[170,86,44], fonts=['MarcellusSC-400','MarcellusSC-400','AlegreyaSans-500'], colors=[(240,150,60),card.SAND,(205,190,170)], gap=34)
card.shadowed(['DARK SUN  ·  Obsidian Edition','A free, open-source mod. Bring your own copy of both games (GOG).',
    'Manual: daaki85.github.io/darksun-obsidian-edition','github.com/daaki85/darksun-obsidian-edition',
    'Music from Dark Sun: Shattered Lands (1993) and Wake of the Ravager (1994) by SSI, from the original games.'],
    C+'end.png', y=300, band=False, sizes=[84,40,44,44,28],
    fonts=['MarcellusSC-400','AlegreyaSans-500','AlegreyaSans-700','AlegreyaSans-700','AlegreyaSans-400i'],
    colors=[(240,150,60),(220,205,185),card.SAND,card.SAND,(150,140,130)], gap=40)
