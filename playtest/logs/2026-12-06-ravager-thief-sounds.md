# 2026-12-06: the thief's sounds in Wake of the Ravager

**Under test:** branch `claude/ravager-thief-sounds`. Daaki: "ravager doesn't have the audio for when a thief hides in
shadows, or pickpockets". The sequel gets Shattered Lands' two sounds (the breath of a hide, the purse's jingle for a
pick, T's looting and S's selling) through DSCLOG2's new `SOUND_REQ`/`PICK_SOUND` (+1822, +1824), `SOUND_TICK`,
`PLAY_SOUND`, and BVOC chunks in the Loader's RESOURC2.GFF.

**Set-up:** a throwaway copy `$WORK/ravPP` of `$WORK/rav`, `PT_AUDIO=$WORK/audio.raw` (ravstart.sh records DOSBox's
sound with SDL's disk driver, as start.sh), nothing saved (`RAV_NO_SAVES=1`).

## Steps

1. **First build, the sounds at BVOC 240 and 241.** `ravload.sh ravager-after-ambush`, `ravsound.py 140 141 53 141 140`:
   140 played (BVOC 240), then **141 stopped the game**: "Mel Fatal Error #: 31 Trap #: 18" (`RAV_NOEXIT=1
   RAV_STDOUT=1`). The cause: the sequel does have a table of sounds (40C3:0D2Eh, 6 bytes each), of 241 entries, every
   one digital with a descriptor naming BVOC N; its routine (3654:04FEh) reads past it for 241. Moved to 239 and 240,
   the table's last two (no chunks of the game's under them; none of its scripts or spell records name them).
2. **On request, after the fix.** The same order: each played (MOD_SOUNDS 1-5), no error. soundmatch.py: hide r 0.996,
   purse r 0.994 (twice each), the game's 53 unchanged (peak 2,148, matching neither clip).
3. **A real pick** (`RAV_PICK_ROLL=1`): Ar'Anda made leader (USE showed Thy'rokh after ravroute.py's walk), U, the purse,
   a click on the Caravan Master in the tavern: "Ar'Anda lifts 19 ceramic pieces from Caravan Master's purse, all
   there was to take." ([the window](img/2026-12-06-rav-pick-sound.png)); the purse sound with it, r 0.994.
4. **A real hide** (a new game, `ravstart.sh` to Tyr, "Lead on!", the Draxans' ambush, `ravfight.py tabfight` with
   `RAV_STEALTH_ROLL=1`): "Ar'Anda hides in shadows: d100 = 1, needs 73 or less ... -> hidden", then her backstab. Two
   hides in the fight; the first played in the fight (MOD_SOUNDS 1), masked in the recording by the fight's own sounds
   (r 0.11 over the whole fight), the second, on the fight's last turn, waited under the closing message box ("Each
   party member receives 10000 experience points!") and played once it was clicked away: r 0.996.

**Not played:** T's and S's purse sound in the sequel (the same `SOUND_REQ` word and path as the hide; covered by the
emulated `ModSoundTests` and the Loader's writes made writable in `_loot_pass`/`_sell_pass`).

**Kit lessons:** `ravsound.py`; `PT_AUDIO` with ravstart.sh/ravload.sh; after a new game the first click only captures
the mouse (`xdotool mousemove --window W 600 300` and a click, then ravclick.py); USE acts for the leader, and a walk
can change who is on show, so check the name on the USE screen before clicking the purse.

## Water

No new area.
