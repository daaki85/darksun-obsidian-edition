# Juggling, Close-quarter Fighting and a Swashbuckler's dagger

Under test: branch `claude/thief-juggling-close-quarter`, both games on DOSBox at 320x240. The party of `fountain-user` and of
`ravager-after-ambush` remade in memory as thieves of level 12 (`profset.py`), so no save was made. `profcheck.py` held every HIT or miss against
its needed number and every hit's damage against the hit points the game took off.

| | Shattered Lands | Wake of the Ravager |
|---|---|---|
| The fight | the ambush at the fountain | the soldiers' house (`startat.py --rav 0x32 94 8`) |
| Close-quarter Fighting | 29 attacks, none wrong: a thief with DEX 18 made it, one with DEX 6 failed and had it in another try | 104 attacks, none wrong: two made it, two failed |
| Its THAC0 line | `+2 Close-quarter Fighting` for a short sword and a dagger, none for a long sword | The same |
| Juggling | One sling stone caught (DEX 18), one not (DEX 6), none tried by an Assassin | Three caught or tried, each thief's first stone in the round alone |
| A Shinobi | Its check for Close-quarter Fighting is 2 harder | The same, and its check for Juggling has no -2 |
| Arrows | Never caught | Never caught |
| A Swashbuckler who chose the dagger | 32 attacks, none wrong: `AC 4, 1 better as Lex parries with the dagger = 3` | 10 attacks, none wrong: the same line, and with a tumble too |

On Dark Sun Recompiled at 1920x1080, with this build's entry lists: 51 attacks in Shattered Lands and 18 in Wake, none wrong, nothing missing in the
program's log. A sling stone at a Swashbuckler meets AC 5, a blow in melee AC 4: the dagger parries melee attacks alone.

The slave pens and the soldiers' house are both under a roof, so Close-quarter Fighting is rolled there.

## Learned

- **Foes with slings**: in `fountain-user`, `setitem.py ITEM 64` (a sling) or `0` (a staff sling) on an Arena Guard's bow, before the fight. They
  shoot with either. Given a chatkcha (48) they use their sword instead.
- In Wake the foes of the soldiers' house walk up and fight by hand. `ravsetitem.py ITEM 705::2` on **every** melee weapon they hold makes those
  who stand back shoot.
- Remaking a ranger (Jenna) leaves the species enemy window open: EXIT at 210,158, then the box's EXIT at 124,93, before the fight.
- Gerakis wears heavy armour, so he can't juggle or tumble. Another party member is the better target.
- **On Recompiled** `loadsave.sh` clicked too early while other work slowed the computer: the title's film was still running, and the clicks opened CREATE
  CHARACTERS. Run nothing beside it, or click the film away by hand and look before each step. `ravload_recomp.sh` needs `$WORK/rav`, so give a work
  folder of its own a link to it.
- In the wide view `ravfight.py begin` doesn't start the fight: right-click a foe for the sword, then click it.
