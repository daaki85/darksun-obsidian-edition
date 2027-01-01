# The slave pens' junk, haystacks and wardrobes share their finds

Daaki's report: search one pile and the others are empty. Nothing was changed; this is what the games do.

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
- **The temple's three holes** (script 57 at 2024, area 39) share a count too: number 47, 7 finds.
- Other searches keep their own state in the object (field 86): the sewers' 15 drains (script 124), the hidden finds of script 86, the lava domes.
- Wake of the Ravager: no search with a shared count was found in the scripts' use and look handlers given to two or more objects.

## For the next search test

With the eye, a press on the pile opens its Look box; the green button searches, and `y` answers. The box opens in another place for each pile, so
take a picture first. `gameflags.py n21 n22 n23` reads the counts. `shot.sh` needs the kit's own game folder: grab with `import` in another one.
