# Area editor follow-up

Private DOSBox copies with the saved trigger replaced as in the Round 7 route.
Wake, ravager-after-ambush, 50 to 53. Tyr fountain 2951 at 1048,808 on
the market and maze floor (56 palette), 08:04 and 23:00 via ravclock.py with
RAV_NO_SAVES=1. I moved the clock back before quitting. The door test with a
20002 private ID changed the record without a swing. Heal took 5 from 5000,
Terrannus 1/64 to 64/64 and Gerakis 143/165 to 165/165. Thy'rokh sold
one wooden Bone Harpoon at the new shop with S, Take It. 5030 to 5060.
The second S said NOTHING TO SELL with just the Fear Device. The normal
Sell button offered 0 for the device in this first build. Declined, then
changed the quest price to the game's refusal value.

SL, pens-after-arena, Right from 41 to 1. The lever opened the door at
1000,760 with the private ID 2055. The healer refused the empty purse.

SL I disabled quick saves and autosaves before a temporary effect test.
A 35 Poisoned test on Gerakis killed him with the ordinary low-level
party. I restored him to status 1 and 21 HP. With 13 Diseased the
next purchase took 30 to 25 and healed him to 54 but did not cure.
With K'ratchek's druid level temporarily 7 instead of 2, the third
purchase took 25 to 20 and removed effect 13. I restored level 2.
The engine checks party casters even for this stock service.

The key closed, opened and closed 2055. With the door open square
62,47 stayed blocked at the hinge, 63,47 and 64,47 were clear. Gerakis
walked north via 1016,760 to 1016,728. The mercenary walked west from
920,808 to 856,808. S sold the test harpoon for 30 (20 to 50), Sell
on the device said I COULDN'T SELL THAT and S said NOTHING TO SELL.
The bandit moved south in round 1. I did not see him land a blow.

## Wake retests

Used palette 58 on the second floor. The water object at 1048,808 is
the large roofed fountain with an animal head on its front. The lever
is the dark round object to the left of the healer. Compared both floors
during the morning and at 23:00. No solid pink fountain. Back to daytime
after each check. Neither test map has a loose waterskin or jug.

The 9999 offer refused 5000. After adding disease 27 to Gerakis in
the private session, the 5 offer took 5000 to 4995 and Terrannus 1/64
to 64/64. The dice log printed "Diseased ends on Gerakis". Gerakis
already had full HP after the time change in this run. No save.
The guard supplied a separate Spare Spear and 35 ceramics. Thy'rokh
sold the spear for 30 with S (5030 to 5060). Both S and ordinary Sell
refused the remaining Fear Device. The lever swung 2401 open.

In the next run the key also swung 2401. From 984,808, two Right and
four Up took the leader to 1000,760. Continued north to 1016,728 and
used the door again from behind. Open frame 2 returned to closed frame
0. The lever and the key use the same leaf.

## Repeating movement and combat with independent sheets

The earlier diagnostic runs still had shared donor sheets. Use the
[book profiles](../../reports/grey-isles-stats/README.md) and the
[layouts and DOSBox captures](../../reports/round-7/follow-up/) for
reproduction. Put the matching JSON under the Loader's areas/sl or
areas/wotr folder. Use a fresh doorway or redirect the copied save's
entry as in the [items route](2026-12-18-area-items.md).

One Wavir guard (Dune Trader p. 95), one ssurran (Terrors Beyond Tyr
p. 103) and two services using Ibl (City-State of Tyr p. 26). These
are individual equipment checks. The test harpoon replaces the usual
weapon. SL rolled for a 1d6 weapon attack in place of the claw. The
ledger explains average HP, XP, missing powers and encounter sizes.

* Both games showed the Guard with 30/30 HP, AC 6 and THAC0 16.
  Look, mouth, Thank you. Walk west from 920,808 to 856,808 with the
  harpoon and scale. The dialogue gives a separate item, not the costume.
* In SL, east past the market, Tab selected the 13 HP Raider. Ended
  Cilla and K'ratchek. Raider attacked Gerakis with Wooden Bone Harpoon,
  THAC0 17, rolled 5 needing 8. Miss.
* In Wake, chose Rest instead with chance 0. At 5035 coins the clock
  went from 301 to 29112 including input time. The log recorded eight
  hours. Terrannus 1 to 64, Gerakis 143 to 165, purse still 5035.
  Walked east below the chest. Ended Thy'rokh and Terrannus. Raider
  attacked Thy'rokh, THAC0 17, rolled 9 needing 19. Miss. The attack
  log did not name a weapon in Wake.
* After this check I cleared inherited spell and psi selectors on the
  book templates. The SL merchant donor had spell set 1 and Wake's
  warrior donor had psionic set 6 despite having no PSP in this layout.

## Interrupted rest

For this variation change the Raider at 1176,808 to peaceful, move it
to 1080,808, name its group Raiders and set the chance to 100 with that
group. Leave the fire ring at 872,808. Talk to the healer at 968,760
immediately after arrival. Choose Rest instead.

SL went straight to round 1, K'ratchek 33, Raider 21. Tab selected
Raider with 13 HP. No sleep or healing message.

Wake went from 306 to 307 seconds. Terrannus stayed at 1/64, Gerakis
at 143/165 and coins at 5000. Round 1 began with Thy'rokh 27 and
Raider 23.
