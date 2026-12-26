# autoplay.py SECONDS: the game's Computer Control for all four members, set again every half second for SECONDS
# (a load or Space clears it): a whole fight played by the game for a balance test (PLAYTESTING-FIGHTS.md). Run it in
# the background, start the fight, and read the dice log's "Fight over:" line. It writes memory: no save after it.
import os, sys, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
end = time.time() + float(sys.argv[1])
while time.time() < end:
    creatures = game.far_pointer(g, ds, game.CREATURES_PTR)
    for member in range(game.PARTY_SIZE):
        at = creatures + member * game.CREATURE_SIZE + 0x21
        flags = g.read(at, 1)[0]
        if not flags & 0x20:
            g.write(at, bytes([flags | 0x20]))
    time.sleep(0.5)
