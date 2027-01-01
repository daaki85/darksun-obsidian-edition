# Reading the game text for the writing review of 3.0.8

`read_text.py` prints the text that Dark Sun Obsidian Edition adds to the games, so that whole talks can be read in order.
It changes nothing and needs only Python. Run it from `obsidian-edition/` on branch `claude/release-3-0-8`:

    python3 /path/to/read_text.py map far-sands cliff
    python3 /path/to/read_text.py module alagorn camp
    python3 /path/to/read_text.py module all keysscreen

- `map` prints every talk, box, question and note of a map in `areas/sl/`, each line with its conditions, each reply with
  the line it leads to, and what happens with it. The top of the script explains the signs.
- `module` prints every string of four words or more in a file of `dsloader/`, with its line number. With `all` it prints
  the shorter ones too. Among them are error messages for developers and a few lines of the original games that the mod
  only looks for. Those aren't part of the review.

The maps' quests in the Journal are in `dsloader/quests.py`. A map's `drafted` part is left out: no player sees it.
