# The slave pens' junk, haystacks and wardrobes share their finds

Daaki's report: search one pile and the others are empty. That is what the original game does. Daaki then chose a count for each pile, and one
find for each of the temple's holes: [the change, played](#the-change-played).

## In play

| Game | First pile | Second pile |
|---|---|---|
| With the mod, DOSBox | Haystack at square (98, 48): 6 finds in 10 searches (number 22 at 6) | Haystack (125, 52): 6 searches, "You don't find anything of interest." |
| With the mod, DOSBox | Junk (47, 86): 6 finds in 7 searches (number 21 at 6) | Junk (44, 87): 3 searches, nothing |
| With the mod, DOSBox | Wardrobe (98, 92): 6 searches (number 23 at 6) | Wardrobe (28, 75): "The wardrobe is empty." at once |
| Original game (`start_stock.sh`, no Loader) | Haystack (125, 52): 6 finds in 10 searches | Haystack (121, 63): 5 searches, nothing |

For the original game, the save was made with the mod, number 22 put back to 0 first, and the party was put beside the second haystack with
`teleport.py`. Junk and wardrobes were not played there: script 8's three searches are the same commands in both, but for one reworded line.

## Why

- Script 8 has one search for each kind, and one count for each: global numbers 21 (junk), 22 (hay) and 23 (wardrobes). No count
  knows which pile was searched. Junk and hay count finds; a wardrobe counts every search.
- Script MAS 41 (the pens) gives those searches to 2 junk piles (2029, 2047), 5 haystacks (2048, 2049) and 4 wardrobes (1217, 1218, 1220, 1221);
  MAS 45 to one wardrobe more (1221). Wardrobes in other areas have no search. Merzol's hay (script 137) is apart.
- **The sewer temple's eight holes and grates** (script 57 at 2024, area 39; objects 1523 to 1525) share a count too: number 47, 7 finds.
- Other searches keep their own state in the object (field 86): the sewers' 15 drains (script 124), the hidden finds of script 86, the lava domes.
- Wake of the Ravager: two bookshelves of Tyr's Archives (object 3011, script 161 at 881) share one find of two scrolls. No other search with a
  shared count was found. The check read every use and look handler of things placed twice or more, in both games and the mod's areas; only the
  places in the tables here were played.

## For the next search test

With the eye, a press on the pile opens its Look box; the green button searches, and `y` answers. The box opens in another place for each pile, so
take a picture first. `gameflags.py n21 n22 n23` reads the counts. `shot.sh` needs the kit's own game folder: grab with `import` in another one.

## The change, played

With `pilesearches.py`, in DOSBox, from `pens-after-arena`:

| Step | Seen |
|---|---|
| Haystack (98, 54) | number 22 from 0 to 6, then "You don't find anything of interest." |
| Haystack (98, 48), the same object number (2049) | its first find is the "1st find of 6 in this haystack" |
| Junk (44, 87), then junk (47, 86) | 6 finds, then nothing; the other's first find is its 1st |
| A quick save, the game started again and the save loaded | the searched-out junk and haystack still give nothing; the other junk pile counts from 0 |
| Wardrobe (98, 92), then the one in area 45 (55, 44) | 6 searches; the other's first search is its 1st |
| Temple (area 39), hole (48, 77) | 3 searches with nothing, then a sack of ceramic pieces; 5 more searches, nothing, number 47 at 7 |
| Hole (35, 77), the same object number (1525) | a hit on the first search, number 47 at 1 |

An earlier build kept the bare count in field 86. The first searches read "2nd" and "5th", because the files start the field at 1 to 4 for these
things: that is why 16 is added. Before that was changed, a trip to area 45 and back kept a haystack's count.

To press a pile behind the party, aim at its edge: on a member the eye opens the USE screen.
