# House Gazit's psurlons (Wake of the Ravager), 2026-12-29

A quest SSI wrote and switched off, brought back (`ravscripts._house_gazit`, `_gazit_calls`; Daaki's choice: the first half).
Played on Recompiled with 3.0.2's build and a party of four back in Tyr.

- **The call**: Bohumir (-121) stands at 73,78 when Tyr loads, asks at three squares, and still does after a save and a load.
  "No" sends him home, and there he asks "Have you reconsidered helping Acar?"; "Yes" starts the quest there too.
- **The walk**: he leads, faster than the party. More than 12 squares ahead he comes back and asks once if it is still
  coming (SSI's 1Ch and 37h). At a wall's corner he is out of sight at once, so he doesn't stand by one.
- **The psurlons**: three or four come by the tapestry as he, or the party, enters the house. He cries for help if he is within
  20 squares. He fights on the party's side with 21 hit points, and was dead at its end.
- **Acar**: his thanks, then his menu, and a chest at 49,12 with four gems. Asked again he only greets the party.
- **Leaving by the west gate**: psurlons beaten, the step (number 78) stays 2 and the thanks wait; one alive, it is 3 and
  they are gone, as SSI has it.
- The fight was helped (the psurlons brought down to 5 hit points, the party healed), so its difficulty was not tried. The day
  before, street thugs joined in, the psurlons charmed two of the four, and the party lost although they were weakened too.
- **Not brought back**: Garzak and the end of the psurlons (flag 330 is never set, no way to Garzak was found). So Acar no longer offers
  a larger reward for it.
- To test a gate: `n 78`, and an object placed by command 25h, then walk; a jump by startat.py skips Tyr's leaving script (GPL 137).
