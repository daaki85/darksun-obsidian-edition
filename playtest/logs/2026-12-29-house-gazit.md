# House Gazit's psurlons (Wake of the Ravager), 2026-12-29

A quest SSI wrote and switched off, brought back (`ravscripts._house_gazit`, `_gazit_calls`; Daaki's choice: the first half).
Played on Recompiled with 3.0.2's build and a party of four back in Tyr.

- **The call**: once Acar knows the party, Bohumir (-121) stands on the road when it comes in from outside: 73,78 from the
  caravans, 17,27 from the mountains. (Number 22 keeps the way in; sewers and houses have other bits, and from there he
  doesn't call. The first build went by flag 354, which the game's opening sets, so he would have called too early.) He asks at
  three squares, and still does after a save and a load. "No" sends him home, and there he asks "Have you reconsidered helping
  Acar?"; "Yes" starts the quest there too. An errand of his left half done (number 19) walked him off again: it is ended first.
- **The walk**: he leads, faster than the party. More than 12 squares ahead he comes back and asks once if it is still
  coming (SSI's 1Ch and 37h). At a wall's corner he is out of sight at once, so he doesn't stand by one.
- **The psurlons**: three come by the tapestry on Balanced (2 + the difficulty: Easy 2, Hard 4, Hideous 5; action 21 of command 22h answers the difficulty, not the party's size as `areaexplain.py` has it) as he, or the party, enters the house. He cries for help if he is within
  20 squares. He fights on the party's side with 21 hit points, and died in most of the fights.
- **Acar**: his thanks, then his menu, and a chest at 49,12 with four gems. Asked again he only greets the party.
- **Leaving by the west gate**: psurlons beaten, the step (number 78) stays 2 and the thanks wait; one alive, it is 3 and
  they are gone, as SSI has it.
- **The fight, fair** (Balanced, psurlons at their full 50, no healing in it, weapons alone by Tab and Return, no spell or power):

  | Party | Rounds | End |
  |---|---|---|
  | levels 9, 9, 11, 9/10 | 5 | won; one Disintegrated, one down at -8 |
  | the same | 4 | won; nobody fell |
  | the same | 5 | won; nobody fell |
  | levels 7, 6/6, 6/6, 6/6, rested | 9 | won; nobody fell |

  The earlier loss had street thugs in it and two members under Mass Domination. Hard and Hideous were not fought.
- **Against the book** (Terrors Beyond Tyr, the typical psurlon): 10 Hit Dice for 7, THAC0 11 for 13, AC 0 for 4, magic resistance 45%
  for 40%, 200 PSPs for 50, the same three attacks (3d4, 3d4, 2d8), 21,000 XP for 4,000, 1 to 4 met together. It is the game's one
  psurlon, used in its other places too.
- **Against Tyr's others**: the thugs at the mountains' gate are three with 80 hit points and a thief with 45.
- **Experience**: the psurlons' 21,000 each, shared, and 20,000 more for each member after the fight (SSI's, GPL 133 at E8h).
- **Not brought back**: Garzak and the end of the psurlons (flag 330 is never set, no way to Garzak was found). So Acar no longer offers
  a larger reward for it.
- To test a gate: `n 78`, and an object placed by command 25h, then walk; a jump by startat.py skips Tyr's leaving script (GPL 137).
