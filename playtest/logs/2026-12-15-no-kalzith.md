# 2026-12-15: no Kalzith anywhere (pictures with Celgor, an old game's pens)

**Under test:** branch `claude/remove-kalzith-mentions`: Celgor's Options label, Dinos's and the Trustee's
questions without Kalzith, an old game's defiler taken off the pens' map (RESULT 0 -> 7), and the docs'
pictures retaken with Celgor. DOSBox 0.74-3, window 320x240.

- **Celgor's shop** (docs/celgor-shop.png): selling-junk-user, gameflags.py n138=5 760=0 761=0 762=0 (memory only); the creature read 'Celgor' after a pass (was Kalzith); eye on him, Talk: his greeting 'So you survived the arena as well...'; 1 (respect), four box clicks to the menu with 'Show us what you have' and 'How did you beat a rampager?'; 1 and a box: the shop with his face and his scrolls (9,000 x2, 6,000 x2) and the junk this save sold him.
- **Dinos's questions** (docs/pens-asks.png, pens-asks-dead.png): the Trustee kept walking off behind walls (NO LINE OF
  SIGHT, then NO PATH with the party round him), so Dinos: `route.py 1672 1480` (stopped short twice; leader 1656,1512),
  the eye on him from memory (his feet less 16 at the camera then: 160,128 / 168,128; from (1592,1496) it said NO LINE OF
  SIGHT), Talk at the box's left + 19, y 158, then 5 "Who else is in here?". His list: Gilal, Mirlon, Scar, the Trustee,
  **What do you know about Celgor?**, Let's change the subject, Goodbye; no Kalzith. Answer: "The defiler who killed the
  rampager? The whole arena's still talking about it...". After the menu's down arrow (313,190) the keys count the
  visible lines (5 then picked Goodbye).
- With `gameflags.py 772=1 764=1 771=1` (the defiler dead, Semyon placed and dead; memory only) and a new talk: Celgor's
  and Semyon's questions both listed; Celgor's answer "You know what happened to him better than I do. He beat a
  rampager, and it still came to that...".

**An old game's pens** (`arena-celgor-user`: Daaki's save of 2026-12-05, before #834, number 138 at 0, Celgor's
body in the arena): `loadsave.sh`, 138 read 0. Clicks south from the gate stopped at (488, 216-232) with NO PATH;
two `scroll.py 0 -100`, a click on the bone wall's gap (176, 98), then `viewto.py 488 400` and clicks at (160, 120)
until `fight_on 1`. `arenawaves.sh && leavearena.sh` in the background: "IN THE PENS" at (1816, 440). There 138
read **7** (`OLD_GONE`: the pens' master script ran as the party came in), and the region's creatures were Arena
Guard, Dinos, Gilal, Gladiator, Guard, Kurzak, Legcrusher, Merzol, Mirlon, Scar, Scar's henchman, Templar,
Trustee, Zombie and the party: **no Kalzith, no Celgor**; the dice log had no line naming Kalzith. Flag 763
(stocked) read 1: the dice log had handed him his scrolls before the script took him off. Fixed after this play:
`kalzith.stock` now waits for 138 at 5 (Celgor's win), so nobody else is stocked.

**A save loaded inside the pens** (`selling-junk-user`, 138 at 0): Kalzith was still there after the load (the
master script doesn't run on a load); he goes the next time the party comes into the pens. With 138 set to 5
the pass renamed him Celgor within seconds, as before.

**Water**: no new area.
