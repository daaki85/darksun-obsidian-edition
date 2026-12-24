# 2026-12-24: the Druid and the patriarch, after issues 1525 to 1528

Shattered Lands, DOSBox 0.74 with the Loader's patched game, save `selling-junk-celgor`, branch `claude/six-reshaped-talks` at 40c22c0e.
Jumps with `startat.py`, the story's numbers with `gameflags.py` (the step names them); every reply picked with the mouse. Nothing saved.
A look at the talks only: `buildcheck.py` and the watchdog weren't run.

| Step (numbers set) | Seen |
| --- | --- |
| The ring and nothing else (n178=5128, n164, n165 and n189=0, n180=259): The matriarch sent us. | "Her? Then this is about my son...."; no reply about an illness: She sent us about something else. Are you sure he's yours? She had no right to take him. Goodbye. |
| She sent us about something else. | "Then go and ask her how he is! I've had no news since she took him."; We'll ask her. ends the talk; n180 +2048 (Sent to ask) |
| Back without asking | "Did you ask my son's mother? Is he alive?"; We haven't asked her yet.: the same answer again |
| The matriarch, by hand: What is it? then Goodbye | "The thing that wore my husband's face used to sit by my son's bed...."; "My son is sick. Gray scales grow on his arm...."; n180 +4096 (Heard he is sick), n164 still 0 |
| Back at the Druid | the same greeting, now with He's alive, but he's very sick. Yes, but scales are growing on his arm. What's the news worth to you?; the scales: "He's alive! But if he's got scales, a shapechanger bit him...." |
| The matriarch dead (n165=2048): the cure, where it grows, What do we get for it? | "My thanks! If you want ceramic, ask the boy's mother...."; His mother is dead. comes first among the replies |
| His mother is dead. | "Then I'll never get to shout at her. Now the boy's only got me."; Then we'll go to the giants. Why haven't you gone to the giants? What's a shapechanger? Goodbye.; the giants: the pyre |
| The patriarch, the cages open, the dare on (n162=1024, n164=641), the Druid dead (n180=267) | "Thieves!..."; You kept children in your cellar! Goodbye. |
| The same with the Druid alive (n180=259) | Your son is the Druid's, not yours. is offered |

The quest list's change (#1528) was tested by `tests/test_quests.py`, not on the Loader's screen.
