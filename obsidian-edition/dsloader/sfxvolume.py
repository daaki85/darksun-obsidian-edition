"""The game menu's SOUND EFFECT VOLUME where both games start it: their speech and sound effects
loud enough under the Loader's emulators. And Shattered Lands' music volume beside it, kept where the
game's own music bar can work.

Both games keep three bytes of their data segment together (Shattered Lands' DS:232Eh, the sequel's
DS:26B4h): the music volume, the sound effect volume (0-127) and the top of the menu's music bar (a
bar the sequel's menu no longer has). They start at 100, 63 and 100: the effects at half. The sound
driver turns the card's mixer down by the effects' volume, and the emulated Sound Blaster mixer takes
far more off at half than a card did: Wake of the Ravager's narration came out 16 dB under its
recording in GOG's DOSBox and 24 dB under in DOSBox-X, while its CD music, which never passes the
card's mixer there, played at full
(playtest/logs/2026-11-28-ravager-voice-volume.md). So:

- Wake of the Ravager starts the effects at full in every engine (ravager's `sfx_volume_full` patch):
  its speech and effects as recorded, as loud as its music.
- Shattered Lands, whose music is MIDI, keeps GOG's DOSBox's level: in DOSBox-X it starts at 79
  (gamepatch's `sfx_volume_dosbox_x`), which plays the effects as loud as GOG's DOSBox at 63.
- Dark Sun Recompiled plays the card's mixer by the rule of GOG's DOSBox 0.74 (its pull request
  195; measured against a DOSBox 0.74-3 in both games,
  playtest/logs/2026-12-13-recompiled-sound-levels.md), so it takes what GOG's DOSBox takes: the
  sequel's at full, Shattered Lands' own 63. Before that pull request the program applied no mixer
  at all: every sound played 12 dB under full whatever these bytes held.

The patches set the start of a new game. A loaded game takes the bytes from the roster
(CHARSAVE.GFF's PREF 100, written at every save: the music at +2, the effects at +3, the bar's top at
+4; the game's load at 7D97Eh in the sequel, 74821h in Shattered Lands), so `set_roster` writes the
Loader's values there too, but only over the ones the game or the Loader start with: a volume the
player set stays. In Shattered Lands that is the effects' volume alone, 63 or the notch's 79 (which
the game's arrows, moving in sevens from 63, 127 or 1, never reach): the music volume is a bar of
the player's and keeps no roster from the notch.

**The music volume is not the notch's to move.** Shattered Lands' music driver takes a volume of 0 to
100 and cuts a higher one down (its routine at 3B11Ah), and the game, after each time it hands the
driver the volume (a load, 74892h; the music switched on, 7F9B5h; the bar's arrows, 7F5E2h), makes
the bar's top whatever volume the driver would not take: "if the driver took less than asked, the top
is what was asked". The Loader's notch was (159, 79) until December 2026, written when the first byte
was taken for the effects' slider: 159 played as 100, so nothing was louder, but a load made the
music bar's top 159. Played in DOSBox-X (playtest/logs/2026-12-14-music-volume-notch.md): with the
music playing, the bar stood at 100 of 159, under two thirds, at full volume, and its up arrow took
the number to 106 with nothing louder; with the music switched on in the menu, the bar was full at
159 and its down arrow counted 153, 147 and on to 105 with the bar full and the music unchanged,
nine presses, before the tenth lowered it. The notch is (100, 79) now, and a start puts a roster
right that holds what the 159 left: a music volume above MUSIC_TOP is written as MUSIC_TOP, which is
what it plays as, and so is a bar's top above it (`music_mended`). The same is done with a 255
there, which the game's menu writes, by its code, when it opens while the driver cannot say its
volume (not met in play). The sequel's roster holds 255 in both places as GOG installs it, and its
menu has no music volume bar (the bar beside its music note is MESSAGE DELAY, the word at DS:26B7h;
played, the same log), so the sequel's rule is as it was: its two bytes are matched and written
together. GOG's 255 and 63 become 255 and 127; the program's own 100 and 63 become 255 and 127 as
well, the music byte as GOG's roster has it; any other pair is left, and its bar's top is never
written.

**The difficulty Wake of the Ravager starts at.** The same chunk's first byte is GAME DIFFICULTY (0 Easy,
1 Balanced, 2 Hard, 3 Hideous). START GAME begins at Balanced (DS:143Ah), but GOG's roster holds Easy, a
load takes the difficulty from there, and only the game's SAVE window writes it: F5 and the autosaves
didn't until 3.0.4 (quicksave's `_preferences_kept`). So the first load of a new game made every foe weaker without a word (played 2026-12-28: the same
thugs with 80 hit points before a load and 40 after it). `start_balanced` writes Balanced while there is
no save at all: with one, Easy may be the player's own choice, or the game they are in the middle of.
Shattered Lands' roster holds Balanced as GOG installs it.
"""
import os
from typing import Callable, Iterable, List, Optional, Tuple

from . import gff, ownsaves
from .files import find_file

ROSTER = "CHARSAVE.GFF"
PREF_ID = 100
DIFFICULTY_AT = 0  # (in the PREF chunk: GAME DIFFICULTY)
EASY, BALANCED = 0, 1
MUSIC_AT, VOLUME_AT, TOP_AT = 2, 3, 4  # (in the PREF chunk: the music, the effects, the music bar's top)

Level = Tuple[int, int]  # (the music volume, the sound effect volume)
MUSIC_TOP = 100  # the most Shattered Lands' music driver takes, and the top of its bar as the game starts it
GAME = (MUSIC_TOP, 63)  # what both games start with
RAVAGER_STOCK = (255, 63)  # (the sequel's own CHARSAVE.GFF as GOG installs it)
FULL = (255, 127)  # the sequel's, every engine (its music byte as GOG's roster has it)
SL_DOSBOX_X = (MUSIC_TOP, 79)  # Shattered Lands' in DOSBox-X: the effects a notch up, the music the game's
CLOUD_SAVES = "cloud_saves"  # (GOG's DOSBox overlays this folder on C:, so the roster may be there)


def ravager_level() -> Tuple[Level, Tuple[Level, ...]]:
    """The sequel's: (the level to write, the levels it replaces)."""
    return FULL, (GAME, RAVAGER_STOCK)


def sl_level(dosbox_x: bool) -> Tuple[Level, Tuple[Level, ...], int]:
    """Shattered Lands': in DOSBox-X SL_DOSBOX_X over the game's; in GOG's DOSBox the game's back
    over SL_DOSBOX_X (a roster saved under DOSBox-X). And the music's top, MUSIC_TOP, with which
    set_roster holds the roster's music volume and its bar's top to it (music_mended: what the notch's
    old 159 left) and takes the levels' sound effect volumes alone: 79 for 63 or 63 for 79, whatever
    music volume the player set."""
    return (SL_DOSBOX_X, (GAME,), MUSIC_TOP) if dosbox_x else (GAME, (SL_DOSBOX_X,), MUSIC_TOP)


def rosters(game_dir: str) -> list:
    """GAME_DIR's roster files: its own and, when GOG's cloud_saves folder has one, that one; the one in
    the saves' own folder alone when they have one (ownsaves)."""
    own = ownsaves.folder(game_dir)
    if own:
        path = find_file(own, ROSTER) if os.path.isdir(own) else None
        return [path] if path else []
    found = [find_file(game_dir, ROSTER)]
    cloud = find_file(game_dir, CLOUD_SAVES)
    if cloud and os.path.isdir(cloud):
        found.append(find_file(cloud, ROSTER))
    return [path for path in found if path]


def _pref(data: bytes, last: int) -> Optional[int]:
    """Where the roster DATA's PREF chunk is, None without one that reaches its byte LAST."""
    if data[:4] != b"GFFI":  # (index_places reads no signature: an unreadable roster is left alone, #1120)
        return None
    places = gff.index_places(data, "PREF")
    if PREF_ID not in places:
        return None
    _, offset, length = places[PREF_ID]
    if length <= last or offset + length > len(data):
        return None
    return offset


def level(data: bytes) -> Optional[Level]:
    """The roster DATA's (music volume, sound effect volume), None without a PREF chunk long enough."""
    offset = _pref(data, VOLUME_AT)
    return None if offset is None else (data[offset + MUSIC_AT], data[offset + VOLUME_AT])


def with_level(data: bytes, wanted: Level, replaces: Iterable[Level]) -> Optional[bytes]:
    """DATA with its PREF's level WANTED if it is one of REPLACES, else None (nothing to change)."""
    now = level(data)
    if now is None or now == tuple(wanted) or now not in {tuple(r) for r in replaces}:
        return None
    offset = _pref(data, VOLUME_AT)
    out = bytearray(data)
    out[offset + MUSIC_AT], out[offset + VOLUME_AT] = wanted
    return bytes(out)


def with_effects(data: bytes, wanted: int, replaces: Iterable[int]) -> Optional[bytes]:
    """DATA with its PREF's sound effect volume WANTED if it is one of REPLACES, else None (nothing to
    change). The music volume beside it is left as it is."""
    offset = _pref(data, VOLUME_AT)
    if offset is None or data[offset + VOLUME_AT] == wanted or data[offset + VOLUME_AT] not in set(replaces):
        return None
    out = bytearray(data)
    out[offset + VOLUME_AT] = wanted
    return bytes(out)


def music_mended(data: bytes, top: int = MUSIC_TOP) -> Optional[bytes]:
    """DATA with its PREF's music volume and its music bar's top brought down to TOP where either is
    above it, else None (nothing to change, or no PREF chunk long enough). Shattered Lands' music
    driver plays a volume above 100 as 100, so nothing sounds different; what changes is the game
    menu's bar, whose top the game raises to any volume the driver cut and whose down arrow then
    counts down from there with nothing heard (the module's note). A volume under TOP is the player's
    and stays."""
    offset = _pref(data, TOP_AT)
    if offset is None:
        return None
    out = bytearray(data)
    for at in (MUSIC_AT, TOP_AT):
        out[offset + at] = min(out[offset + at], top)
    return bytes(out) if out != data else None


def set_roster(game_dir: str, wanted: Level, replaces: Iterable[Level], music_top: Optional[int] = None) -> list:
    """Each of GAME_DIR's rosters with the level WANTED where it had one of REPLACES; the paths
    changed. Without MUSIC_TOP (the sequel's, whose menu has no music bar) the level is the two
    bytes together. With it (Shattered Lands': sl_level gives it) the music volume is a bar of the
    player's: it and its bar's top are held to MUSIC_TOP (music_mended) and otherwise left, and the
    level is the sound effect volume alone, WANTED's written where the roster has that of one of
    REPLACES, whatever its music volume. A roster that can't be read or written, or that another program is writing, is
    left as it is. (No copy of it is kept: nothing in it goes but those bytes.)"""
    replaces = tuple(replaces)

    def leveled(data: bytes) -> bytes:
        if music_top is None:
            return with_level(data, wanted, replaces) or data
        new = music_mended(data, music_top) or data
        return with_effects(new, wanted[1], (pair[1] for pair in replaces)) or new
    return _rewrite(rosters(game_dir), leveled)


def _rewrite(paths: Iterable[str], made: Callable[[bytes], bytes]) -> List[str]:
    """Each roster of PATHS as MADE makes it; the paths changed. One that can't be read or written, or
    that another program is writing, is left as it is."""
    changed = []
    for path in paths:
        try:
            with open(path, "rb") as f:
                data, when = f.read(), os.fstat(f.fileno()).st_mtime_ns
            new = made(data)
            if new != data and (ownsaves.waited(path) or (None,))[0] == data:
                ownsaves.rewritten(path, data, new)
                gff.write_save(path, new, data, when=when)  # (else it would seem the newer of two: ownsaves.bring)
                changed.append(path)
        except (OSError, gff.GffError):
            continue
    return changed


def keep_preferences(path: Optional[str], now: bytes) -> bool:
    """The roster PATH's PREF chunk made NOW, the running game's own bytes, after a save the Loader asked for; whether it
    was written. One of another length, or a file that can't be read or written, is left as it is."""
    if not path:
        return False
    try:
        with open(path, "rb") as f:
            data = f.read()
        offset = _pref(data, len(now) - 1)
        if offset is None or gff.index_places(data, "PREF")[PREF_ID][2] != len(now) or data[offset:offset + len(now)] == now:
            return False
        new = data[:offset] + now + data[offset + len(now):]
        ownsaves.rewritten(path, data, new)
        gff.write_save(path, new, data)
        return True
    except (OSError, gff.GffError):
        return False


def _has_saves(game_dir: str) -> bool:
    """Whether GAME_DIR's game has a save anywhere: its own folder, GOG's cloud_saves or the saves' own
    folder. True too for a folder that can't be listed: it can't be told that there is none."""
    folders = [game_dir, find_file(game_dir, CLOUD_SAVES), ownsaves.folder(game_dir)]
    try:
        return any(name.upper().endswith(".SAV") for folder in folders if folder and os.path.isdir(folder)
                   for name in os.listdir(folder))
    except OSError:
        return True


def start_balanced(game_dir: str) -> List[str]:
    """Wake of the Ravager's rosters in GAME_DIR made Balanced where they hold Easy, as long as the game
    has no save (the module's note); the paths changed."""
    def balanced(data: bytes) -> bytes:
        offset = _pref(data, DIFFICULTY_AT)
        if offset is None or data[offset + DIFFICULTY_AT] != EASY:
            return data
        out = bytearray(data)
        out[offset + DIFFICULTY_AT] = BALANCED
        return bytes(out)
    return [] if _has_saves(game_dir) else _rewrite(rosters(game_dir), balanced)
