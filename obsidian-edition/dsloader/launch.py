"""Starting the GOG release of Shattered Lands with the dice log.

GOG runs DOSBox with two config files: dosbox_darksun.conf (settings) and
dosbox_darksun_single.conf (the [autoexec] that mounts the game and shows a
small menu). We keep the first and replace the second with our own
[autoexec], which also mounts the Loader's dos folder as D:, loads
DSCLOG.EXE into upper memory, and runs DSUNLOG.EXE: a patched copy of the
game (see gamepatch.py) that the Loader keeps in the dos folder. Nothing in
the game folder is changed but the roster's volumes (sfxvolume: the sound
effects' for the engine, and a music volume above the game's 100 set back to
it), set once the copies are made.

With DOSBox-X chosen as the engine (the Options tab; dosboxx.py) the Loader starts the player's
own DOSBox-X instead, with a configuration of its own written whole (nothing of GOG's is read),
and follows the game through DOSBox-X's memory file.
"""

import contextlib
import copy
import errno
import glob
import json
import os
import re
import stat
import string
import struct
import subprocess
from . import widesheet

import threading
import time
from typing import Callable, Dict, Iterable, Iterator, List, Optional, Tuple

from . import (arenafoes, champions, dosboxx, elvenevenings, enemyspells, folderlock, gamepatch, gff, gpl, icons, look,
               itemtables, kalzith, messengers, midiout, ownfiles, ownsaves, scenepointer, sfxvolume, tome, worldgear)
from .files import find_file, temporary_beside, unread

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOS_DIR = os.path.join(HERE, "dos")
SETTINGS = os.path.join(HERE, "settings.json")
CONF = os.path.join(HERE, "dosbox_dicelog.conf")
# DOSBox-X's own folder in the Loader's: its configuration, what it prints (DBX_LOG, for the crash
# report), and whatever it writes beside itself (it runs here, never in the game's folder)
DBX_DIR = os.path.join(HERE, "dosbox-x")
DBX_CONF = os.path.join(DBX_DIR, "obsidian.conf")
DBX_LOG = os.path.join(DBX_DIR, "dosbox-x.log")
PATCHED_EXE = "DSUNLOG.EXE"

GOG_SUBDIRS = (
    r"GOG Games\Dark Sun Shattered Lands",
    r"Program Files (x86)\GOG Galaxy\Games\Dark Sun Shattered Lands",
    r"Program Files\GOG Galaxy\Games\Dark Sun Shattered Lands",
    r"GOG Galaxy\Games\Dark Sun Shattered Lands",
    r"Games\Dark Sun Shattered Lands",
    r"Program Files (x86)\GOG Galaxy\Games\Dark Sun",  # (GOG Galaxy's own name for it)
    r"Program Files\GOG Galaxy\Games\Dark Sun",
    r"GOG Galaxy\Games\Dark Sun",
)
# Steam's: both games in one product's folder, each three folders down (Dark Sun Recompiled's recomplauncher.json
# has the same places), under Steam's own library or another drive's
STEAM_LIBRARIES = (r"Program Files (x86)\Steam\steamapps\common", r"SteamLibrary\steamapps\common")
STEAM_SERIES = r"Dungeons & Dragons Dark Sun Series\games"
STEAM_SL, STEAM_WOTR = r"Dark Sun-ENG\GAME\DARKSUN", r"Dark Sun 2\GAME\RAVAGER"


def steam_subdirs(game: str) -> Tuple[str, ...]:
    """Where Steam's libraries have GAME (STEAM_SL or STEAM_WOTR) on a drive."""
    return tuple("\\".join((library, STEAM_SERIES, game)) for library in STEAM_LIBRARIES)


class LaunchError(Exception):
    pass


class Cancelled(Exception):
    """The start given up before the game's program ran (launch's GO_ON): nothing started, nothing to tell."""


def is_game_dir(folder: str, recompiled_running: bool = False) -> bool:
    """The GOG install: DSUN.EXE and its DOSBox (just DSUN.EXE and the data files, when the game
    is to run as Dark Sun Recompiled instead of in DOSBox, or in the player's own DOSBox-X: the
    Options tab's engine; or RECOMPILED_RUNNING, a game already running as Dark Sun Recompiled
    from it, whatever the next start is set to, #955)."""
    dosbox = find_file(folder, "DOSBOX")
    if not find_file(folder, "DSUN.EXE"):
        return False
    if recompiled_running:
        return True
    if dosbox and find_file(dosbox, "DOSBox.exe"):
        return True
    settings = load_settings()
    return recompiled_program(settings) is not None or dosboxx.engine(settings) == dosboxx.DOSBOX_X


def is_sl_dir(folder: str) -> bool:
    """A folder to play Shattered Lands from: is_game_dir, and not Wake of the Ravager's, whose DSUN.EXE and
    DOSBOX folder have the same names (chosen for Shattered Lands, it started the sequel ever after, #1474)."""
    from . import ravager
    return is_game_dir(folder) and not ravager.is_wotr_dir(folder)


def why_not_sl(folder: str) -> str:
    """What to say of a FOLDER that is_sl_dir refuses."""
    from . import ravager
    if ravager.is_wotr_dir(folder):
        return f"{folder} holds Wake of the Ravager. Pick the folder of Shattered Lands"
    return f"{folder} has no {game_dir_wanted()}"


def game_dir_wanted() -> str:
    """What a folder must hold to be the game's, for the message when it doesn't."""
    if dosboxx.engine(load_settings()) == dosboxx.DOSBOX_X:
        return "DSUN.EXE: pick the game's folder (with DOSBox-X as the engine, GOG's DOSBOX folder isn't needed)"
    return "DSUN.EXE and DOSBOX folder; pick the GOG install folder of Shattered Lands"


# Dark Sun Recompiled (github.com/daaki85/darksun-recompiled): the game translated into a program
# of its own, with the mod's patched game and DSCLOG built in. The Loader starts that program
# instead of DOSBox when it finds it: unzipped into this folder (a "recompiled" subfolder, or its
# files here), or in its own "darksun-recompiled..." folder beside this one (a bare dsun.exe beside
# this folder, in Downloads say, is never taken: it could be anything), or named in SETTINGS
# ("recompiled"; `dsloader launch --recompiled <path>` remembers a path, `--dosbox` turns the
# program off until `--recompiled` again). It is started with the game's folder (its data files;
# the game is recognised by its DSUN.EXE) and the mod's dos folder as drive D (DSUNLOG.EXE and
# the data files DSCLOG replaces); it keeps its memory images (build/ds1o) beside itself. A release
# of it carries none of the game: the first time it starts a game it builds that game's code from
# the player's own copy (and the mod's build from this folder's dos files, again after each new
# release of the helper) with the builder in its "builder" folder, a few minutes in a window of
# its own, before the game appears (the Loader attaches once it does, as after any slow start).
RECOMPILED_EXE = "dsun.exe" if os.name == "nt" else "dsun"


def native_program(path: str) -> bool:
    """Whether PATH is a program of the computer's own (a Windows PE, or an ELF): not the game's DOS
    DSUN.EXE, which Windows, with no case in its file names, also finds as dsun.exe (a mod unzipped
    in the game's folder has it beside it)."""
    try:
        with open(path, "rb") as f:
            head = f.read(64)
            if head[:4] == b"\x7fELF":
                return True
            if head[:2] != b"MZ" or len(head) < 64:
                return False
            f.seek(int.from_bytes(head[0x3C:0x40], "little"))
            return f.read(4) == b"PE\0\0"
    except (OSError, ValueError):
        return False


def found_recompiled_program(here: str = HERE) -> Optional[str]:
    """Dark Sun Recompiled's program where a player would put it: in this folder (or its
    "recompiled" subfolder), or in a folder named after it ("darksun-recompiled...") in this folder
    or beside it; None when there is none. Only those: a program merely named dsun.exe in the
    folder that holds this one (Downloads, say) isn't taken, and a file of its name that is no
    program of the computer's own, the game's DOS DSUN.EXE above all, isn't it either
    (native_program)."""
    import glob as _glob
    # (the folders escaped, #1647: only our own * is a pattern; "Dark Sun [GOG]" is a folder, not a character class)
    inside, beside = _glob.escape(here), _glob.escape(os.path.dirname(here))
    candidates = [os.path.join(here, "recompiled", RECOMPILED_EXE), os.path.join(here, RECOMPILED_EXE)]
    candidates += sorted(_glob.glob(os.path.join(inside, "darksun-recompiled*", RECOMPILED_EXE)))
    candidates += sorted(_glob.glob(os.path.join(beside, "darksun-recompiled*", RECOMPILED_EXE)))
    candidates += sorted(_glob.glob(os.path.join(beside, "darksun-recompiled*", "windows", RECOMPILED_EXE)))
    for c in candidates:
        if os.path.isfile(c) and native_program(c):
            return c
    return None


def recompiled_program(settings: Optional[dict] = None) -> Optional[str]:
    """The path of the recompiled program to start instead of DOSBox: the one named in the
    settings when it is there, else the one found beside the mod; None when the settings say
    DOSBox (--dosbox) or there is none."""
    path = (load_settings() if settings is None else settings).get("recompiled")
    if path is False:
        return None
    if isinstance(path, str) and path and os.path.isfile(path) and native_program(path):
        return path
    return found_recompiled_program()


# the recompiled program the command line named for this start (--recompiled): started whatever
# engine the Options tab chose (which otherwise comes before a program found), as Dark Sun Recompiled's picker asks when it hands the mod to the Loader
RECOMPILED_NOW: Optional[str] = None


def recompiled_now(settings: dict) -> Optional[str]:
    """The recompiled program this start uses: the one the command line named, else the one found
    or remembered unless an engine is chosen outright on the Options tab (DOSBox-X or GOG's DOSBox:
    an emulator the player picked wins over a program found); None for DOSBox."""
    if RECOMPILED_NOW is not None:
        return RECOMPILED_NOW
    return None if dosboxx.chosen(settings) is not None else recompiled_program(settings)


def overlay_mounted(settings: dict) -> bool:
    """Whether Shattered Lands' engine mounts GOG's cloud_saves over the game folder (write_conf, dosboxx's
    conf_lines: DOSBox and DOSBox-X do; Dark Sun Recompiled's C: is the game folder alone): where its saves
    are put back and looked for (namedsaves.saves_dir)."""
    return recompiled_now(settings) is None


def saves_overlay(settings: Optional[dict] = None) -> bool:
    """Where Shattered Lands' saves are now (namedsaves.saves_dir's OVERLAY): while a game a Loader started
    from this folder, or that this Loader follows, runs, by the engine it runs in (DOSBox or DOSBox-X mount cloud_saves,
    Dark Sun Recompiled doesn't), whatever the Options tab has chosen for the next start since (#530); else by
    that choice (overlay_mounted)."""
    plays = folderlock.joined()[1] or game_there(GAME_LOCK)[2]
    if plays:
        return plays.startswith(DOSBOX)
    return overlay_mounted(load_settings() if settings is None else settings)


def recompiled_has_sequel(program: str) -> bool:
    """Whether the recompiled PROGRAM has Wake of the Ravager with the mod built in (its memory
    image build/ds2o beside it, as its zip has it; darksun-recompiled's tools/build_mod.sh ... ravager),
    or can build it (a release: its builder folder beside it, which makes build/ds2o from the
    player's own game the first time). One with neither would start the sequel without the mod, so
    the Loader starts DOSBox instead."""
    here = os.path.dirname(os.path.abspath(program))
    return (os.path.isfile(os.path.join(here, "build", "ds2o", "image.bin"))
            or os.path.isfile(os.path.join(here, "builder", "tools", "build_game.py")))


def recompiled_command(program: str, game_dir: str, build_only: bool = False) -> List[str]:
    """The command line that starts the recompiled program with the mod (BUILD_ONLY, a Build both's
    second build: only built, with no question, recompiled's --build-only --build-yes)."""
    return [program, "--game", game_dir, "--cd", DOS_DIR] + (["--build-only", "--build-yes"] if build_only else [])


# Build both (Daaki, 2026-12-07): Dark Sun Recompiled's build question has a third button that
# builds both games and starts neither. Only the Loader makes a game's files for the mod, so the
# program builds the game it was started with and ends with BUILD_OTHER_EXIT; the Loader then
# makes the other game's files and starts the program on it to build only (build_other). The
# program offers the button only when the Loader says it can (BUILD_BOTH_ENV, set when the other
# game is found and the program has it).
BUILD_OTHER_EXIT = 75
BUILD_BOTH_ENV = "DS_LOADER_BUILD_BOTH"


def other_game_dir(game_dir: str) -> Optional[str]:
    """The other game's folder: Shattered Lands' for Wake of the Ravager's GAME_DIR, else Wake of
    the Ravager's; None when it isn't found."""
    from . import ravager
    if ravager.is_wotr_dir(game_dir):
        return find_game_dir()
    return ravager.find_dir(find_game_dir())


def build_both_env(env: Dict[str, str], program: str, game_dir: str, build_only: bool = False) -> Dict[str, str]:
    """ENV with BUILD_BOTH_ENV when Build both can be offered: the other game found, and (for Wake
    of the Ravager as the other) the program has its mod built in. Not for a BUILD_ONLY start."""
    from . import ravager
    env = {key: value for key, value in env.items() if key != BUILD_BOTH_ENV}  # (never one handed down: Codex #704)
    other = None if build_only else other_game_dir(game_dir)
    if other and (ravager.is_wotr_dir(game_dir) or recompiled_has_sequel(program)):
        return dict(env, **{BUILD_BOTH_ENV: "1"})
    return env


def built_line(game_dir: str) -> str:
    """The log's line when a Build both's second build, of the game in GAME_DIR, is done."""
    from . import ravager
    second = "Wake of the Ravager" if ravager.is_wotr_dir(game_dir) else "Shattered Lands"
    return (f"Both games are built ({second} just now). Press Play Shattered Lands or Play Wake of the "
            "Ravager to start one.")



# Dark Sun Recompiled's Gravis UltraSound music: the player's GUS patches, a folder (Gravis's
# ULTRASND\MIDI, read by the game's own UltraMID map) or a TiMidity .cfg (eawpats, freepats). The
# program takes it as DS_GUS_PATCHES (its dsun.ini's guspatches= otherwise) and plays Shattered
# Lands' GUS music from them; nothing of Gravis's comes with either program.
GUS_SETTING = "gus_patches"


def gus_patches(settings: dict) -> Optional[str]:
    """The GUS patches the settings name (a folder or a .cfg file), if they are there; None
    otherwise."""
    path = settings.get(GUS_SETTING)
    return path if isinstance(path, str) and path and os.path.exists(path) else None


# The Options tab's "Dark Sun Recompiled" section: switches that only the recompiled program reads,
# for both games, passed as its environment variables (recompiled_env). Each left at its default
# passes nothing, so the program's own dsun.ini (or a variable set by hand) decides.
WIDE_VIEW_SETTING = "recompiled_wide"     # False: DS_WIDE=0, the game's own 4:3 picture
GLIDE_SETTING = "recompiled_glide"        # False: DS_WIDE_GLIDE=0, each scroll step at once
ZOOM_SETTING = "recompiled_zoom"          # "2".."5": DS_WIDE_ZOOM, the map's zoom at the start
ZOOMS = ("2", "3", "4", "5")              # ("": the last one used, which the program remembers)
RIM_SETTING = "recompiled_rim_hz"         # "20" or "15": DS_RAV_RIM_HZ, Ravager's wide rim redrawn less
RIM_RATES = ("20", "15")                  # ("": every frame)
MT32_SETTING = "mt32_roms"                # a folder: DS_MT32_ROMS, the MT-32's ROMs
FULL_LOG_SETTING = "recompiled_full_log"  # True: DS_LOG=full, every line in dsun.log


def mt32_roms(settings: dict) -> Optional[str]:
    """The MT-32 ROMs' folder the settings name, if it is there; None otherwise."""
    path = settings.get(MT32_SETTING)
    return path if isinstance(path, str) and path and os.path.isdir(path) else None


def recompiled_switches_env(settings: dict, env: Dict[str, str]) -> Dict[str, str]:
    """ENV with the Options tab's Dark Sun Recompiled switches: DS_WIDE, DS_WIDE_GLIDE, DS_WIDE_ZOOM,
    DS_RAV_RIM_HZ, DS_MT32_ROMS, DS_LOG and DS_GUS_PATCHES, each only when the settings ask it."""
    env = dict(env)
    if settings.get(WIDE_VIEW_SETTING) is False:
        env["DS_WIDE"] = "0"
    if settings.get(GLIDE_SETTING) is False:
        env["DS_WIDE_GLIDE"] = "0"
    if settings.get(ZOOM_SETTING) in ZOOMS:
        env["DS_WIDE_ZOOM"] = settings[ZOOM_SETTING]
    if settings.get(RIM_SETTING) in RIM_RATES:
        env["DS_RAV_RIM_HZ"] = settings[RIM_SETTING]
    if settings.get(FULL_LOG_SETTING) is True:
        env["DS_LOG"] = "full"
    for key, path in (("DS_MT32_ROMS", mt32_roms(settings)), ("DS_GUS_PATCHES", gus_patches(settings))):
        if path:
            env[key] = path
    return env


def recompiled_env(settings: dict) -> Dict[str, str]:
    """The recompiled program's environment, either game: the Loader's, with the Options tab's Dark
    Sun Recompiled switches (recompiled_switches_env: the wide view, the MT-32's ROMs, the GUS patches
    and the rest) and the Game window's size (recompiled_window_env, which needs the wide view's
    choice first)."""
    return recompiled_window_env(settings, recompiled_switches_env(settings, os.environ))


def gus_line(settings: dict) -> str:
    """What Dark Sun Recompiled plays Shattered Lands' music with, for the Options tab."""
    path = gus_patches(settings)
    if path:
        return (f"With Dark Sun Recompiled the music plays as on a Gravis UltraSound, from the patches in "
                f"{path}. In DOSBox this changes nothing.")
    named = settings.get(GUS_SETTING)
    if isinstance(named, str) and named:
        return f"The GUS patches aren't there any more ({named})."
    return ("No GUS patches chosen: Dark Sun Recompiled plays the FM music (or the MT-32's, with its ROMs "
            "chosen above). Gravis's own MIDI folder, or a patch set with a TiMidity .cfg such as freepats or "
            "eawpats, gives the UltraSound's music.")


def mt32_line(settings: dict) -> str:
    """What the MT-32's ROMs give Dark Sun Recompiled, for the Options tab."""
    path = mt32_roms(settings)
    if path:
        return f"With Dark Sun Recompiled the music plays as on a Roland MT-32, from the ROMs in {path}."
    named = settings.get(MT32_SETTING)
    if isinstance(named, str) and named:
        return f"The MT-32 ROMs' folder isn't there any more ({named})."
    return ("No MT-32 ROMs chosen: Dark Sun Recompiled takes them from its own dsun.ini's mt32roms= line, if it "
            "has one. The ROMs aren't part of either program: choose the folder you keep yours in.")


def drives() -> Iterator[str]:
    """Windows' drives from C: on, each looked at only when the one before has been searched: an
    empty floppy drive or a sleeping network drive can take seconds to answer (A: and B:, the
    floppies, never)."""
    if os.name != "nt":
        return
    for letter in string.ascii_uppercase[2:]:
        root = f"{letter}:\\"
        if os.path.exists(root):
            yield root


def candidate_dirs() -> Iterator[str]:
    for drive in drives():
        for sub in GOG_SUBDIRS + steam_subdirs(STEAM_SL):
            yield os.path.join(drive, sub)


# Settings saved before version 2 had the combat log off by default (and saved it so): version 2
# turns it on once, after which the player's own choice stands. Before version 3 the combat log's
# panel waited for L (#620 shows it at first): version 3 forgets a panel hidden then, once, so the
# panel is shown again after the upgrade (Daaki, 2026-12-07: Ravager started with it hidden).
SETTINGS_VERSION = 3


def settings_version(settings: dict) -> int:
    """The settings' version (1 if none, or not a number: a hand-edited file's "2" is 2)."""
    version = settings.get("settings_version", 1)
    if isinstance(version, bool):
        return 1
    try:
        return int(version)
    except (TypeError, ValueError):
        return 1


def upgrade_settings(settings: dict) -> bool:
    """Bring settings saved by an older Loader up to SETTINGS_VERSION; True if anything changed."""
    if not settings or settings_version(settings) >= SETTINGS_VERSION:
        return False
    if settings_version(settings) < 3:
        settings.pop("combat_log_open", None)  # (hidden while hidden was the default: shown now)
    settings["settings_version"] = SETTINGS_VERSION  # (version 1's combat log turned on: always on now)
    return True


# One read-modify-write of settings.json at a time (the window, and the thread reading the game,
# both change it: update_settings)
SETTINGS_LOCK = threading.RLock()


class SettingsUnreadable(OSError):
    """settings.json is there but couldn't be read (held by an antivirus or a backup for a moment):
    not the same as no settings, so nothing may be saved over it."""


# how long a read of settings.json held elsewhere is tried for (tries, each SETTINGS_WAIT apart)
SETTINGS_TRIES, SETTINGS_WAIT = 10, 0.05


def load_settings(strict: bool = False, tries: int = SETTINGS_TRIES) -> dict:
    """settings.json as a dict ({} if there is none). A file that is there but can't be read now
    (Windows: open elsewhere for a moment, an antivirus or a backup; a link to a drive that is off) is tried
    again for a while; then a plain read gives {}, and a STRICT one (for a read that is changed and saved
    again, or whose answer must be the player's settings) raises SettingsUnreadable rather than read as
    empty, so the save after it can't put just the change, or the defaults, in place of
    everything. A missing file is {} either way."""
    with SETTINGS_LOCK:
        settings, upgraded, _ = _read_settings(strict, tries)
        if upgraded:
            try:
                settings = _changed_settings(lambda settings: None, tries=1)  # (read again: another Loader may have saved since)
            except OSError:
                pass  # (upgraded again next time)
        return settings


def _settings_data(tries: int) -> Optional[bytes]:
    """What settings.json holds, once it is JSON or it has been tried for TRIES; None if there is no such file."""
    for attempt in range(max(1, tries)):
        last = attempt == max(1, tries) - 1
        try:
            with open(SETTINGS, "rb") as f:
                data = f.read()
            if last or _parsed(data) is not None:
                return data
        except OSError as e:
            try:
                if isinstance(e, FileNotFoundError) and look.itself(SETTINGS) is None:
                    return None
            except OSError:
                pass
            if last:
                raise
        time.sleep(SETTINGS_WAIT)  # (held for a moment, or another program is half way through writing it)
    raise AssertionError


def _parsed(data: bytes) -> Optional[dict]:
    """The settings DATA holds, or None where it is no Loader's settings (cut off, or JSON of another shape)."""
    try:
        settings = json.loads(data.decode("utf-8-sig"))  # (a BOM from Notepad too)
    except (ValueError, RecursionError):
        return None
    return settings if isinstance(settings, dict) else None


def _read_settings(strict: bool, tries: int) -> Tuple[dict, bool, Optional[bytes]]:
    """load_settings' answer, whether it is an older Loader's, to be saved again, and the file as it is now."""
    try:
        data = _settings_data(tries)
    except OSError as e:
        if not strict:
            return {}, False, None
        raise SettingsUnreadable(e.errno, f"settings.json can't be read just now ({e.strerror or e})", SETTINGS) from e
    if data is None:
        return {}, False, None
    settings = _parsed(data)
    if settings is None:  # (kept aside as settings.json.bad, so the next save can't lose what it held)
        data = _keep_aside(strict)
        settings = data and _parsed(data)
        if not settings:
            return {}, False, data
    _drop_misshapen(settings)
    plain_switches(settings)
    from . import game
    game.drop_always_on(settings)  # (a switch now always on: an older file's False passed over)
    return settings, bool(upgrade_settings(settings)), data


# the settings kept as lists and dicts (and what each holds), which every reader takes as such: a
# hand-edited file's other shape (a string, a number) is dropped as read, not raised at every start
SHAPES = {"speakers": dict, "speakers_learned": dict, "pickpocketed": list}


def _drop_misshapen(settings: dict) -> None:
    for key, kind in SHAPES.items():
        if key in settings and not isinstance(settings[key], kind):
            del settings[key]
    if "pickpocketed" in settings:
        settings["pickpocketed"] = [e for e in settings["pickpocketed"] if isinstance(e, str)]


def _keep_aside(strict: bool) -> Optional[bytes]:
    """settings.json, unreadable, renamed settings.json.bad (earlier ones kept: the first free of .bad-2, .bad-3
    ..., never one written over, #521). Looked at once more under the lock first: another Loader may have put it
    right meanwhile, and what it holds then is the answer. If it can't be renamed, a STRICT read raises
    SettingsUnreadable, so the save after it can't put the change alone over the file the player may still mend by hand."""
    def aside(bad):
        if not look.is_link(SETTINGS):
            gff.put_new(SETTINGS, bad)
            data = ownfiles.read(bad)
            if data is None or _parsed(data) is None:
                return None
            gff.put_new(bad, SETTINGS)  # (another Loader, without the lock, put it right in that instant)
            return data
        # (a link, to a file that a sync tool may be half way through: it stays, and what it leads to. A copy is kept,
        # one of each)
        data = ownfiles.read(SETTINGS)
        if ownfiles.read(bad) != data:
            gff.write_new(bad, data)
        return data

    with _settings_file_lock():
        bad, n = SETTINGS + ".bad", 1
        try:
            data = _settings_data(1)
            while data is not None and _parsed(data) is None:
                try:
                    return aside(bad)
                except FileExistsError:
                    n += 1
                    bad = f"{SETTINGS}.bad-{n}"
            return data
        except OSError as e:
            if strict:
                raise SettingsUnreadable(e.errno, f"settings.json can't be read, nor kept aside as {os.path.basename(bad)} "
                                         f"({e.strerror or e})", SETTINGS) from e
            return None


def _settings_bytes(settings: dict) -> bytes:
    from . import game
    game.drop_always_on(settings)  # (a switch now always on isn't kept: game.ALWAYS_ON)
    settings["settings_version"] = SETTINGS_VERSION
    return json.dumps(settings, indent=2).encode()


def save_settings(settings: dict) -> None:
    """Written whole or not at all: into a temporary file of this write's own (two Loaders, or the
    window and `play`, never share one), then put in settings.json's place. A link there stays, and what it
    leads to is written. Whatever is there goes: a change to what is there is change_settings'."""
    with SETTINGS_LOCK:
        gff.write_atomic(look.real(SETTINGS) if look.is_link(SETTINGS) else SETTINGS, _settings_bytes(settings))


SETTINGS_CHANGES = 20  # how often a change is made anew because another Loader saved meanwhile


def change_settings(change: Callable[[dict], None]) -> dict:
    """settings.json as CHANGE leaves the settings it is given, read and written as one step; the settings as saved.
    The lock keeps two Loaders from doing it at once where it can. Where it can't (a drive that has no locks, a write
    on a slow one that takes longer than SETTINGS_FILE_WAIT) the file is put only in the place of the one that was read:
    with another there by then, CHANGE is made to that one. An OSError, and nothing changed, where that never ends."""
    with SETTINGS_LOCK:
        return _changed_settings(change)


def _changed_settings(change: Callable[[dict], None], tries: int = SETTINGS_TRIES) -> dict:
    for attempt in range(SETTINGS_CHANGES):
        with _settings_file_lock():
            try:
                settings, upgraded, was = _read_settings(True, tries)
                before = copy.deepcopy(settings)
                change(settings)
                if upgraded or settings != before:
                    gff.write_save(SETTINGS, _settings_bytes(settings), was)
                return settings
            except gff.Changed as e:
                if e.kept or attempt == SETTINGS_CHANGES - 1:
                    raise
            except FileExistsError:
                if attempt == SETTINGS_CHANGES - 1:
                    raise
    raise AssertionError


SETTINGS_FILE_WAIT = 2.0  # seconds update_settings waits for another process's settings lock, at most
_settings_file_held = threading.local()


def _settings_file_lock():
    """A lock on settings.lock beside settings.json, across processes (the window and `play` both
    rewrite settings.json: a read and write of one, between the other's, lost the other's change).
    Waited for up to SETTINGS_FILE_WAIT, then gone on without (change_settings sees to that); none where the folder
    can't be written or the system can't lock. A context manager; again within it, nothing."""
    import contextlib

    @contextlib.contextmanager
    def held():
        if getattr(_settings_file_held, "depth", 0):
            _settings_file_held.depth += 1
            try:
                yield
            finally:
                _settings_file_held.depth -= 1
            return
        try:
            fd: Optional[int] = os.open(os.path.splitext(SETTINGS)[0] + ".lock", os.O_RDWR | os.O_CREAT, 0o644)
        except OSError:
            fd = None
        taken = False
        if fd is not None:
            end = time.monotonic() + SETTINGS_FILE_WAIT
            while True:
                got = _lock_file(fd)
                if got is not False or time.monotonic() >= end:
                    taken = bool(got)
                    break
                time.sleep(0.02)
        _settings_file_held.depth = 1
        try:
            yield
        finally:
            _settings_file_held.depth = 0
            if fd is not None:
                if taken:
                    _unlock_file(fd)
                os.close(fd)
    return held()


def _unlock_file(fd: int) -> None:
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, _LOCK_AT, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_UN)
    except OSError:
        pass


def update_settings(changes: dict) -> dict:
    """settings.json with CHANGES made, read and written as one step (in this process, and against
    another's: _settings_file_lock); the settings as saved."""
    return change_settings(lambda settings: settings.update(changes))


def _names(settings: dict, key: str) -> Dict[int, str]:
    """{portrait: name} from the settings' KEY (nothing if a hand-edited file has no dict there)."""
    names = settings.get(key, {})
    if not isinstance(names, dict):
        return {}
    return {int(k): v for k, v in names.items() if str(k).isdecimal() and isinstance(v, str) and v}


def _dict_in(settings: dict, key: str) -> dict:
    """settings[KEY], made a dict if it is missing or not one (a hand-edited file)."""
    if not isinstance(settings.get(key), dict):
        settings[key] = {}
    return settings[key]


def speaker_names() -> Dict[int, str]:
    """The names the player has given dialogue portraits: {portrait: name}."""
    return _names(load_settings(), "speakers")


def set_speaker_name(portrait: int, name: str) -> None:
    """Remember a name for a portrait (an empty name forgets it)."""
    def change(settings):
        names = _dict_in(settings, "speakers")
        if name:
            names[str(portrait)] = name
        else:
            names.pop(str(portrait), None)
    change_settings(change)  # (against another Loader's save too, as update_settings, #837)


def learned_speakers() -> Dict[int, str]:
    """Portrait names the Loader worked out from conversations: {portrait: name}."""
    return _names(load_settings(), "speakers_learned")


def pickpocketed(tries: int = SETTINGS_TRIES) -> List[str]:
    """The pockets tried already (pickpocket.py), "key@game time" each: each person gets one try.
    Read strictly: SettingsUnreadable if settings.json is held elsewhere, never [] in place of the
    list (which the next pick would then save over it)."""
    entries = load_settings(strict=True, tries=tries).get("pickpocketed", [])
    return [e for e in entries if isinstance(e, str)] if isinstance(entries, list) else []


def set_pickpocketed(entries: List[str], known: Iterable[str] = ()) -> None:
    """The pockets tried saved as ENTRIES, by a dice log that knew of KNOWN. Others there are of another game's, played
    with another Loader meanwhile, and stay."""
    def key(entry):
        return entry.rpartition("@")[0] or entry
    mine, known = {key(e) for e in entries}, set(known)

    def change(settings):
        others = [e for e in settings.get("pickpocketed", []) if e not in known and key(e) not in mine]
        settings["pickpocketed"] = sorted([*others, *entries])
    change_settings(change)


def add_learned_speakers(learned: Dict[int, str]) -> None:
    change_settings(lambda settings: _dict_in(settings, "speakers_learned").update(
        {str(k): v for k, v in learned.items()}))  # (#837, as set_speaker_name)


def find_game_dir(given: Optional[str] = None, recompiled_running: bool = False) -> Optional[str]:
    """The game folder, as a full path (DOSBox runs in its DOSBOX folder, so a relative one would
    point elsewhere): `given`, the one remembered from last time, or a usual GOG location (the
    drives searched once a run: _SEARCHED). RECOMPILED_RUNNING: for a game running as Dark Sun
    Recompiled, `given` or the remembered folder needs only DSUN.EXE (is_game_dir), so another
    install found on the drives never stands in for it (#955)."""
    from . import ravager
    for folder in (given, load_settings().get("game_dir")):
        if folder and is_game_dir(folder, recompiled_running):
            if folder is not given and ravager.is_wotr_dir(folder):
                continue  # (remembered for Shattered Lands by an earlier Loader: #1474)
            return os.path.abspath(folder)
    if "found" not in _SEARCHED:
        _SEARCHED["found"] = next((os.path.abspath(f) for f in candidate_dirs() if is_sl_dir(f)), None)
    return _SEARCHED["found"]


_SEARCHED: Dict[str, Optional[str]] = {}  # (find_game_dir's search of the drives, kept for the run)


def sl_files_dir() -> Optional[str]:
    """Shattered Lands' folder for its files, which Wake of the Ravager takes pictures from: any copy of it, one
    with no DOSBOX folder too (Steam's, the original disc's), so not only one that DOSBox can start here."""
    return find_game_dir(None, True)


SCALERS = {2: "normal2x", 3: "normal3x"}
DEFAULT_SCALE = 3
WINDOW_SCALES = (1, 2, 3, 4)

# Dark Sun Recompiled's window. Its wide view (on unless DS_WIDE=0) fills a 16:9 window, so with it
# as the engine the Game window list offers 16:9 sizes (WIDE_SETTING, "WxH"); with the wide view off,
# the 4:3 ones DOSBox has (320x240 times `window_scale`). The program takes the size as DS_WINDOW=WxH
# and full screen as DS_FULLSCREEN=0|1, over its own dsun.ini's window= and fullscreen= (an older
# program, without them, keeps its dsun.ini's). Both games alike.
WIDE_SETTING = "wide_window"
WIDE_SIZES = ((960, 540), (1280, 720), (1600, 900), (1920, 1080), (2560, 1440))
DEFAULT_WIDE = (1280, 720)


def recompiled_wide(env: Optional[Dict[str, str]] = None, settings: Optional[dict] = None) -> bool:
    """Whether Dark Sun Recompiled, started with ENV (the Loader's own by default) and SETTINGS, has its
    wide view: on unless DS_WIDE=0 or the Options tab's Wide view switch is off (WIDE_VIEW_SETTING)."""
    if settings is not None and settings.get(WIDE_VIEW_SETTING) is False:
        return False
    return (os.environ if env is None else env).get("DS_WIDE") != "0"


def wide_size(settings: dict) -> Tuple[int, int]:
    """The 16:9 window the settings ask of Dark Sun Recompiled (WIDE_SETTING), else DEFAULT_WIDE."""
    value = settings.get(WIDE_SETTING)
    try:
        size = tuple(int(n) for n in value.split("x")) if isinstance(value, str) else None
    except ValueError:
        size = None
    return size if size in WIDE_SIZES else DEFAULT_WIDE


def recompiled_window(settings: dict, env: Optional[Dict[str, str]] = None) -> Optional[Tuple[int, int]]:
    """Dark Sun Recompiled's window for the settings: None for full screen, a 16:9 size with the wide
    view, else 320x240 times the Game window's `window_scale` (as in DOSBox)."""
    if settings.get("fullscreen"):
        return None
    if recompiled_wide(env):
        return wide_size(settings)
    scale = settings.get("window_scale", DEFAULT_SCALE)
    scale = scale if scale in WINDOW_SCALES else DEFAULT_SCALE
    return 320 * scale, 240 * scale


def recompiled_window_env(settings: dict, env: Dict[str, str]) -> Dict[str, str]:
    """ENV with the Game window's choice for Dark Sun Recompiled: DS_WINDOW and DS_FULLSCREEN."""
    env = dict(env)
    size = recompiled_window(settings, env)
    env["DS_FULLSCREEN"] = "1" if size is None else "0"
    if size is not None:
        env["DS_WINDOW"] = f"{size[0]}x{size[1]}"
    else:
        env.pop("DS_WINDOW", None)
    return env

# The picture: how DOSBox 0.74 draws the game's 320x200 larger (its render.cpp and sdlmain.cpp).
# PLAIN is each pixel as a block (`normal2x`, `normal3x`). SCANLINES and TV are 0.74's `scan` and
# `tv` scalers, which leave the last line of each game row black (scan) or dimmed (tv); they come
# at 2x and 3x only. SHARP is 0.74's unfiltered OpenGL output (`openglnb`): whatever stretching is
# left to DOSBox's output (the aspect correction, the four-times window, full screen up to the
# desktop's size) is done without the smoothing GOG's DirectDraw output or `opengl` give it.
PLAIN, SCANLINES, TV, SHARP = "plain", "scanlines", "tv", "sharp"
PICTURES = (PLAIN, SCANLINES, TV, SHARP)
DEFAULT_PICTURE = PLAIN
LINE_SCALERS = {SCANLINES: "scan", TV: "tv"}  # (scan2x, scan3x; tv2x, tv3x: 0.74 has no 4x of any)
FULL_SCREEN_LINES = 3  # (full screen: the 3x one, its dark line a third of a row, not half)


def pictures(settings: dict) -> Tuple[str, ...]:
    """The pictures there are for the settings' window: every one in full screen and in a window
    of twice the game's size or more; in the single-size window (320x240, nothing scaled) only the
    plain one."""
    if settings.get("fullscreen"):
        return PICTURES
    return (PLAIN,) if settings.get("window_scale", DEFAULT_SCALE) == 1 else PICTURES


def picture(settings: dict) -> str:
    """The picture DOSBox is asked for: the settings' `picture` if the window has it, else the
    plain one (also for a `picture` the Loader doesn't know)."""
    chosen = settings.get("picture", DEFAULT_PICTURE)
    return chosen if isinstance(chosen, str) and chosen in pictures(settings) else DEFAULT_PICTURE


def display_lines(settings: dict) -> List[str]:
    """DOSBox's display, over GOG's settings (full screen): a window, by default three times the
    game's 320x200 (960x720 with the aspect correction GOG turns on); `window_scale` 2 makes it
    twice, 4 four times, 1 leaves it at 320x240; `fullscreen` true keeps GOG's full screen.
    Alt+Enter switches either way in DOSBox. DOSBox 0.74 has no 4x scaler, so four times is
    DOSBox scaling the window itself, which needs its OpenGL output.
    `picture` (picture()) changes how it is drawn larger. Scanlines and TV put 0.74's scan or tv
    scaler in the plain one's place: 2x or 3x as the window's, 2x in the four-times window (which
    OpenGL then doubles), 3x in full screen (GOG's output stretching it to the desktop). Sharp
    makes the output `openglnb`, with the window's size given so that OpenGL does the aspect
    correction (the plain scaler stays, so a driver without OpenGL, where DOSBox falls back to its
    plain surface, still opens the window at its size).
    With the pointer's start and speed (`mouse_start`, on unless switched off) the mouse's
    `sensitivity` is 100 over the scale: DOSBox moves the captured game's pointer a game pixel for
    each pixel the hand moves on the desktop, SCALE screen pixels in the window, so this makes it
    move as the desktop's pointer does (DSCLOG's MOUSE_RATIO allows for the taller pixels); the
    mouse is captured on a click (`autolock`, as GOG has it). The picture changes none of that:
    the window's size is the same for each."""
    look = picture(settings)
    if settings.get("fullscreen"):
        if look == SHARP:
            return ["[sdl]", "output=openglnb", ""]
        if look in LINE_SCALERS:
            return ["[render]", f"scaler={LINE_SCALERS[look]}{FULL_SCREEN_LINES}x", ""]
        return []
    scale = settings.get("window_scale", DEFAULT_SCALE)
    scale = scale if scale in WINDOW_SCALES else DEFAULT_SCALE
    sdl = ["[sdl]", "fullscreen=false"]
    sdl += ["autolock=true", f"sensitivity={round(100 / scale)}"]  # (the pointer where it starts, mouse_start:
    # captured, as uncaptured DOSBox reads the desktop pointer's place in the window, which the sensitivity would scale)
    if scale == 1:
        return sdl + ["[render]", "aspect=true", "scaler=none", ""]
    by = 2 if scale == 4 else scale  # (the scaler's share of it)
    scaler = f"{LINE_SCALERS[look]}{by}x" if look in LINE_SCALERS else SCALERS[by]
    if scale == 4 or look == SHARP:
        sdl += ["output=" + ("openglnb" if look == SHARP else "opengl"),
                f"windowresolution={320 * scale}x{240 * scale}"]
    return sdl + ["[render]", "aspect=true", "scaler=" + scaler, ""]


# The game's speed: DOSBox's emulated CPU (fixed cycles: instructions a millisecond). The game
# moves everything a step at each tick of its clock (96 a second), and a tick passed while a frame
# is drawn is a step lost. Measured in the slave pens, the whole party walking, everything on and
# steady pace on: at 35000, 18.9 frames a second (about all the game draws) and 141 map units a
# second walking; at 20000, 15.5 and 112; GOG's 7000 slower still. 35000 is the default. Both with the dynamic core
# (GOG's "auto" runs this game, a real-mode one, on the normal core): the same cycles do more and
# cost the computer about a third less. (30000, the fastest of before, is taken as the fastest now.)
GOG_SPEED, SPEEDS, DEFAULT_SPEED = "gog", (20000, 35000), 35000
FASTEST_BEFORE = 30000
CORE = "dynamic"


def cpu_lines(settings: dict) -> List[str]:
    """DOSBox's CPU speed, over GOG's settings: `cycles` 20000 or 35000 (the default), on the
    dynamic core; "gog" keeps GOG's own."""
    speed = settings.get("cycles", DEFAULT_SPEED)
    if speed == GOG_SPEED:
        return []
    speed = SPEEDS[-1] if speed == FASTEST_BEFORE else speed
    speed = speed if speed in SPEEDS else DEFAULT_SPEED
    return ["[cpu]", f"core={CORE}", f"cycles=fixed {speed}", ""]


# GOG's dosbox_darksun.conf has EMS on, and DOSBox 0.74 then keeps EMS's 64 KB page frame in the
# upper memory DSCLOG loads into, leaving it 1 KB to spare; with EMS off the block is the
# DSCLOG's (65 KB free). The game's memory layer takes XMS when there is no EMS.
DOS_LINES = ["[dos]", "ems=false", ""]


# {a game's folder: the cloud_saves that its last configuration written mounts, or ""}
MOUNTS: Dict[str, str] = {}


def cloud_to_mount(game_dir: str) -> str:
    """The cloud_saves for a configuration for the game in GAME_DIR to mount over its folder, "" if there is none: GOG keeps
    the saves there. Remembered for _noted, so that the lock file says what the running game was given: the folder may come
    or go while it plays (a program that syncs), and the mount doesn't (#1806)."""
    cloud = os.path.join(os.path.abspath(game_dir), ownsaves.CLOUD_SAVES)
    MOUNTS[os.path.abspath(game_dir)] = cloud = cloud if os.path.isdir(cloud) else ""
    return cloud


def write_conf(game_dir: str, path: Optional[str] = None, dice_log: bool = True, settings: Optional[dict] = None,
               memory_file: Optional[str] = None, options: Optional[dict] = None) -> str:
    """Our replacement for dosbox_darksun_single.conf (at CONF unless PATH says where). Without the
    dice log it just runs the game. SETTINGS: the saved ones if not given.
    With DOSBox-X as the settings' engine it is DOSBox-X's whole configuration instead (at
    DBX_CONF; dosboxx.conf_lines, with MEMORY_FILE the memory file: the Loader's own for this
    folder if not given; OPTIONS are dosboxx.conf_lines')."""
    settings = load_settings() if settings is None else settings
    if dosboxx.engine(settings) == dosboxx.DOSBOX_X:
        path = path or DBX_CONF
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        lines = dosboxx.conf_lines(
            game_dir, DOS_DIR, memory_file or dosboxx.memory_path(HERE, settings), settings, dice_log,
            picture(settings), (UMB_PLUS_COM, PATCHED_EXE, GAME_END_COM), options)
        return _write_conf_file(path, lines, "DOSBox-X")
    path = path or CONF
    lines = display_lines(settings) + cpu_lines(settings) + midiout.conf_lines(settings)
    if dice_log:  # (EMS's 64 KB page frame sits where DSCLOG loads; the game takes XMS without it)
        lines += DOS_LINES
    lines += ["[autoexec]", "@echo off", "cls", 'mount c ".."']
    if cloud_to_mount(game_dir):
        lines.append(r'mount C "..\cloud_saves" -t overlay')  # where GOG keeps the saves
    lines += [f'mount d "{DOS_DIR}"', "c:"]
    # the game runs from C: (the game folder), where the patched copy looks for its files
    # (UMBPLUS.COM first: DOSBox 0.74's upper memory from CA00h, not D000h, 24 KB more for DSCLOG)
    lines += ["d:\\" + UMB_PLUS_COM.lower(), r"lh d:\dsclog.exe", "cls",
              "d:\\" + PATCHED_EXE.lower()] if dice_log else ["darksun"]
    # a game that stops with an error ("Null pointer assignment", "Stack overflow!") leaves its
    # message on screen until a key is pressed, rather than DOSBox closing over it, and saved for
    # the crash report (GAMEEND.COM: the screen's text, or a return code other than 0)
    lines += ["d:\\" + GAME_END_COM.lower(), "exit", ""]
    return _write_conf_file(path, lines, "DOSBox")


def _write_conf_file(path: str, lines: List[str], name: str) -> str:
    """LINES written as the configuration file PATH, in the encoding NAME (DOSBox, DOSBox-X) reads."""
    for line in lines:  # (a folder's name would end its line, or its quotes, and add to the settings)
        mount = line.startswith(("mount ", "imgmount "))
        if any(c < " " and c != "\t" for c in line) or mount and line.count('"') > 2:
            raise LaunchError(f"{name} can't be given a folder or file whose name has a quote mark or a line break in it "
                              f"({line!r}). Rename that folder or file, then start the game again.")
    encoding = conf_encoding()
    try:
        data = "\n".join(lines).replace("\n", "\r\n").encode(encoding)
    except UnicodeEncodeError as e:
        line = e.object[e.object.rfind("\n", 0, e.start) + 1:].split("\r", 1)[0]  # (the mount naming it)
        raise LaunchError(f"{name} can't be given a folder whose path has {e.object[e.start:e.end]!r} in it "
                          f"({line}): its configuration is read in Windows' code page ({encoding}), which "
                          "hasn't those letters. Move the game, or the Obsidian Edition folder, to a folder "
                          "whose path has only letters of that code page.") from None
    with open(path, "wb") as f:
        f.write(data)
    return path


def write_conf_wotr(game_dir: str, path: str = CONF, settings: Optional[dict] = None) -> str:
    """The config that starts Wake of the Ravager with the mod (dsloader.ravager: its patched copy,
    its CD as F:, the mod's dos folder as D:), with the window and speed of the Options tab. Not
    the music device (midiout.conf_lines): the sequel's music is its CD's audio tracks (game.ins,
    the .ogg files DOSBox plays), not MIDI. Its sound setup (SOUND.INI) says MidiNotEnabled, GOG's
    SOUND.CFG picks the Sound Blaster Pro II's FM driver, not the MPU-401's, and its RESOURCE.GFF
    holds one empty XMIDI (a tempo and the end) where Shattered Lands' holds its score: a `[midi]`
    section would route nothing."""
    from . import ravager
    settings = load_settings() if settings is None else settings
    lines = display_lines(settings) + cpu_lines(settings) + ravager.conf_lines(
        game_dir, DOS_DIR, umb_plus=UMB_PLUS_COM, game_end=GAME_END_COM)
    return _write_conf_file(path, lines, "DOSBox")


def conf_encoding() -> str:
    """The encoding DOSBox reads its configuration in: Windows' ANSI code page there ("mbcs"), else
    UTF-8."""
    return "mbcs" if os.name == "nt" else "utf-8"


# The Options tab's new content and game changes (settings keys), each on unless switched off;
# the game's copies are written with them as they stand when it is started (the game changes with
# no switch, game.ALWAYS_ON, are always in: none of them here)
CONTENT = ("kalzith", "semyon", "vulture", "pens_gear", "magic_arms", "world_gear", "world_magic", "arena_ring",
           "steady_pace")
# the new items' parts (worldgear.data_chunks', and the arena's ring, ring.py), all switched by
# one box: NEW_ITEMS
ITEM_PARTS, NEW_ITEMS = ("pens_gear", "magic_arms", "world_gear", "world_magic", "arena_ring"), "new_items"


def content(settings: dict) -> dict:
    """{key: on} for each of CONTENT (on unless the settings say False; the new items' parts as
    NEW_ITEMS is)."""
    items = settings.get(NEW_ITEMS, True) is not False
    return {key: items if key in ITEM_PARTS else settings.get(key, True) is not False for key in CONTENT}


# what the last start has to say besides what it left out: of an area test's saves (areatest.recover), of numbers that
# couldn't be kept (areanumbers.leave)
RECOVERED: List[str] = []


def recover_saves() -> Optional[str]:
    """areatest.recover for the Loader's window as it opens, unless a game or another Loader is using the saves."""
    from . import areatest
    held = holds_game()
    try:
        hold_game("the Loader's window")
        return None if running_game(_HELD.get("path")) else areatest.recover()
    except GameBusy:
        return None
    finally:
        if not held:
            release_game()


# what the last prepare_patched_game couldn't make, each "PART (FILE: why)": the game then runs with the
# game's own file there, and a save that has the mod's objects or scripts in it may not load
LEFT_OUT: List[str] = []


def _leave_out_unread(missed: Dict[str, OSError]) -> None:
    """What the copies' makers went on without (files.unread) said too, unless it is already."""
    for path, e in missed.items():
        if not any(str(e) in part for part in LEFT_OUT):
            LEFT_OUT.append(f"what is made from {os.path.basename(path)} ({e})")


def left_out_line() -> Optional[str]:
    """A line for the player on what LEFT_OUT holds, or None if nothing was left out."""
    if not LEFT_OUT:
        return None
    # (one damaged file of the game's leaves out every map that needs it, 19 with a reason each: more than a box can show)
    maps = [m.groups() for m in (re.fullmatch(r"the area in (\S+)\.json \((.*)\)", part, re.S) for part in LEFT_OUT) if m]
    parts = LEFT_OUT
    if len(maps) > 2:
        parts = [part for part in LEFT_OUT if not part.startswith("the area in ")]
        parts.append(f"{len(maps)} of the new maps ({maps[0][0]}: {maps[0][1]}; also {', '.join(name for name, _ in maps[1:])})")
    return ("Started without " + "; ".join(parts) + ". The game runs on its own files there, and a save "
            "made with them may not load: start the game again once the cause is put right.")


def prepare_patched_game(game_dir: str, settings: Optional[dict] = None) -> Optional[str]:
    """Write DSUNLOG.EXE next to DSCLOG.EXE, and the copies of the game's files with the
    companion's additions: SEGOBJEX.GFF with its item icons (icons.py; without it the items keep
    the plain icons) and Kalzith's object, RESOURCE.GFF with Cat's Grace's icon, GPLDATA.GFF and
    RGN29.GFF with Kalzith (kalzith.py), each addition only if switched on in SETTINGS (CONTENT;
    the saved settings if none given). Returns why the EXE can't be patched, or None. LEFT_OUT
    lists any additions that were skipped. Raises LaunchError if an unusable override remains.
    The one thing written in the game's own folder is the roster's volumes (sfxvolume: the sound
    effects' for the engine, and a music volume or its bar's top above the game's 100 set back to it),
    last: a call that returns a reason or raises leaves that folder as it was."""
    del LEFT_OUT[:]
    from . import alagorn, ravlog
    # (Shattered Lands' layout back first: a sequel's game played from this Loader leaves game.py's
    # names rebound to the sequel's until a dice log is made for Shattered Lands, after these copies,
    # and the item records written by them took the sequel's offsets: the new items, people and icons
    # left out, 2026-11-27's code audit)
    ravlog.restore_layout()
    del alagorn.LEFT_OUT[:]  # (an earlier start's: its scripts written only with some switches on)
    chosen = load_settings(strict=True) if settings is None else settings
    from . import idle
    # (the figures move while they stand in the recompiled program alone: idle.held)
    on = {**content(chosen), idle.SKIP: not idle.held(chosen)}
    # (every patch group in, but Steady pace's when it is unticked: the others' switches went after
    # 2.18, game.ALWAYS_ON)
    skip = frozenset() if on["steady_pace"] else frozenset(gamepatch.STEADY_PACE)
    if not on[idle.SKIP]:
        skip |= idle.PATCH_NAMES
    # the sound effects' starting volume (sfxvolume): in DOSBox-X a notch up, as loud as GOG's DOSBox
    # plays the game's; a loaded game's from the roster, set to match once the copies are made (the
    # last step below). DOSBox-X's alone: the recompiled program, which this start runs when there is
    # one (recompiled_now), plays the Sound Blaster's mixer by the rule of GOG's DOSBox (its pull
    # request 195; before it the program applied no mixer and the notch changed no sound there), so
    # it keeps the game's own, as GOG's DOSBox does
    dosbox_x = recompiled_now(chosen) is None and dosboxx.engine(chosen) == dosboxx.DOSBOX_X
    if not dosbox_x:
        skip |= frozenset(gamepatch.SFX_VOLUME_DBX)
    source = find_file(game_dir, "DSUN.EXE")
    if source is None:  # (gone since the folder was picked: said, not a TypeError)
        return f"{game_dir} has no DSUN.EXE"
    # the objects' and resources' copies, the slow ones, kept from the last start when nothing they are made
    # from has changed (prepcache): the game's files, the mod's, the switches and Wake of the Ravager's
    # files, which give the walls and the 6th-level priest spells' icons (wotrart)
    from . import prepcache, wotrart
    from . import areanumbers
    areanumbers.fetch(game_dir, DOS_DIR, "sl")
    sequel = wotrart.find_resources(game_dir)
    made_from = (game_dir, os.path.dirname(sequel) if sequel else None)
    # ... and all the copies together, with the new areas built into them, when nothing has changed at all: the
    # areas take the greater part of a start's time (2026-12-24)
    from . import areas, areatest
    # (a folder that isn't there: None, as code_digest's key for one is never met again)
    drawn = [prepcache.code_digest(f) if os.path.isdir(f) else None for f in (str(areas.LAYOUTS), os.path.join(HERE, "art"))]
    start_key = prepcache.key(made_from, "start", on, chosen.get("night_tint", True) is not False, drawn)
    kept, lantern_slot = (False, None) if areatest.CURRENT else prepcache.all_kept(DOS_DIR, SL_START, start_key, _sl_copies())
    if kept:
        try:
            gamepatch.write_patched(source, os.path.join(DOS_DIR, PATCHED_EXE),
                                    _skip_unmade(skip, lantern_slot))
        except (gamepatch.PatchError, OSError) as e:
            return str(e)
        icons._palette(find_file(game_dir, icons.OBJECTS_FILE))  # (as below, for a kept copy)
    else:
        prepcache.forget(os.path.join(DOS_DIR, SL_START))
        with unread() as missed:
            problem, lantern_slot = _make_copies(game_dir, source, made_from, chosen, on, skip)
        if problem:
            return problem
        _leave_out_unread(missed)
        if not LEFT_OUT and not areatest.CURRENT:  # (something left out is tried again)
            prepcache.note_all(DOS_DIR, SL_START, start_key, _sl_copies(), bool(lantern_slot))
    # the game's own arrow for the scenes' pointer (DSCLOG's, without it)
    pointer = os.path.join(DOS_DIR, scenepointer.POINTER_FILE)
    if not scenepointer.write_pointer(find_file(game_dir, icons.RESOURCE_FILE),
                                      find_file(game_dir, kalzith.SCRIPTS_FILE), pointer):
        _remove_override(pointer)
    # the roster's sound effect volume for this engine, as the patched program starts a new game's,
    # and its music volume held to the game's 100: last (as the sequel's, _prepare_wotr), so a start
    # that fails (no program, one that can't be patched, a copy that can't be taken away) leaves the
    # game's folder as it was
    try:
        ownsaves.bring(game_dir)
    except OSError as e:
        return f"the saves couldn't be copied to {ownsaves.folder(game_dir)}: {e}"
    RECOVERED.extend(filter(None, [areanumbers.leave(game_dir, DOS_DIR, "sl")]))
    sfxvolume.set_roster(game_dir, *sfxvolume.sl_level(dosbox_x))
    return None


SL_START = "SL-START"  # (prepcache's record of all of Shattered Lands' copies)


def _sl_copies() -> List[str]:
    """The names of every file a start of Shattered Lands can make in the dos folder, but the program and the
    pointer, which each start writes again."""
    from . import areanumbers, areas
    regions = {areas.region_file("sl", n, True) for n in areas.SLOTS["sl"]}
    regions |= {worldgear.region_file(n) for n in worldgear.regions(worldgear.GIFTS + worldgear.MAGIC)}
    return sorted(regions | {icons.RESOURCE_FILE, icons.OBJECTS_FILE, kalzith.SCRIPTS_FILE, kalzith.REGION_FILE,
                             "sl-areas.json", "sl-area-items.json", areanumbers.own_file(DOS_DIR, "sl").name})


def _make_copies(game_dir: str, source: str, made_from: tuple, chosen: dict, on: dict,
                 skip: frozenset) -> Tuple[Optional[str], Optional[bool]]:
    """Shattered Lands' program (SOURCE patched, without SKIP's patches) and its copies made for
    prepare_patched_game, the new areas built into them. (Why the program can't be patched or None, whether
    the lantern's square is in)."""
    from . import alagorn, prepcache
    resources = find_file(game_dir, icons.RESOURCE_FILE)
    dest = os.path.join(DOS_DIR, icons.RESOURCE_FILE)
    resource_key = prepcache.key(made_from, icons.RESOURCE_FILE) if resources else None
    kept, saved_slot = prepcache.kept(dest, resource_key) if resources else (False, False)
    # Validate the EXE before building any copies. Enable the native sites only for a known-good window.
    native_slot = bool(kept and saved_slot)
    exe = os.path.join(DOS_DIR, PATCHED_EXE)
    first = _skip_unmade(skip, native_slot)
    try:
        gamepatch.write_patched(source, exe, first)
    except (gamepatch.PatchError, OSError) as e:
        return str(e), None
    lantern_slot = resources_ok = False
    try:
        if resources:
            lantern_slot = prepcache.built(dest, resource_key, lambda: icons.write_resources(resources, dest))
            resources_ok = True
    except (gff.GffError, OSError, KeyError, struct.error, ValueError, IndexError) as e:
        LEFT_OUT.append(f"the new spells' icons and texts ({icons.RESOURCE_FILE}: {e})")
    if not resources_ok:  # (as the objects' copy: no earlier start's in its place)
        _remove_override(os.path.join(DOS_DIR, icons.RESOURCE_FILE))
    made = _skip_unmade(skip, lantern_slot)
    if made != first:  # (the copy made now has what the last start's hadn't, or the other way round)
        try:
            gamepatch.write_patched(source, exe, made)
        except (gamepatch.PatchError, OSError) as e:
            return str(e), None
    from . import areas, isles, kraxis
    pair = None
    objects_ok, new_objects, kalzith_object = False, (), False
    try:
        objects = find_file(game_dir, icons.OBJECTS_FILE)
        if objects:
            dest = os.path.join(DOS_DIR, icons.OBJECTS_FILE)
            pair = kraxis.prepare(objects, find_file(game_dir, kalzith.SCRIPTS_FILE))
            objects_ok, new_objects, kalzith_object = prepcache.built(
                dest, prepcache.key(made_from, icons.OBJECTS_FILE, on, bool(pair),
                                    prepcache.code_digest(str(isles.ROOT))),
                lambda: icons.write_objects(objects, dest, on, commander=pair[0]) if pair else
                icons.write_objects(objects, dest, on))
            new_objects = tuple(new_objects)  # (a kept copy's, as its record has it: a list)
            icons._palette(objects)  # (the party's pictures' palette, which the build sets: a kept copy too)
            if not objects_ok:  # (not written, though nothing raised: said, not dropped unseen)
                LEFT_OUT.append(f"the new items, people and icons ({icons.OBJECTS_FILE}: not written)")
        else:
            LEFT_OUT.append(f"the new items, people and icons ({icons.OBJECTS_FILE}: not in the game's folder)")
    except (gff.GffError, OSError, KeyError, struct.error, ValueError, IndexError) as e:
        LEFT_OUT.append(f"the new items, people and icons ({icons.OBJECTS_FILE}: {e})")
    if not objects_ok:
        _remove_override(os.path.join(DOS_DIR, icons.OBJECTS_FILE))
    # the regions with a person given an object of their own for a new item (worldgear.py): only
    # with that object in the objects copy (a region naming an object that isn't there would stop
    # the game)
    # (the slave pens' clones go into Kalzith's copy of the pens, when he's in it: one copy)
    with_kalzith = on["kalzith"] and objects_ok and kalzith_object
    if on["kalzith"] and objects_ok and not kalzith_object:  # (the rest of the copy kept)
        LEFT_OUT.append(f"Celgor in the slave pens ({icons.OBJECTS_FILE}: his object couldn't be "
                        "made in this copy of the game)")
    gifts = (worldgear.GIFTS if on["world_gear"] else ()) + (worldgear.MAGIC if on["world_magic"] else ())
    pens_clones = [g for g in gifts if g.region == kalzith.REGION and g.clone and g.clone[1] in new_objects]
    for region in worldgear.regions(worldgear.GIFTS + worldgear.MAGIC):
        if region == kalzith.REGION and with_kalzith:
            continue
        name = worldgear.region_file(region)
        dest = os.path.join(DOS_DIR, name)
        mine = [g for g in gifts if g.region == region and g.clone and g.clone[1] in new_objects]
        source = find_file(game_dir, name)
        if mine and source:
            try:
                worldgear.write_region(source, dest, region, mine)
            except (gff.GffError, OSError, KeyError, struct.error, ValueError, IndexError, gpl.ScriptError) as e:
                LEFT_OUT.append(f"the gifts placed in {name} ({e})")
            else:
                continue
        _remove_override(dest)
    # Kalzith, the slave pens' defiler: in his pen and with his conversation only if the objects
    # copy has him too (the pens naming an object that isn't there would stop the game)
    # (Semyon, the vulture and the pens' questions are in the scripts' copy too: with Kalzith off,
    # or no objects copy with him, it is written without him, and the pens' region is the game's)
    area_items = areas.item_numbers("sl")  # (Alagorn knows the new areas' items by them)
    files = [(kalzith.SCRIPTS_FILE, lambda source, dest: kalzith.write_scripts(
        source, dest, with_kalzith, on["semyon"], on["vulture"], on["arena_ring"],
        on["magic_arms"] and objects_ok, on["world_magic"] and objects_ok,
        worldgear.ELVEN_CLOAK_OBJECT in new_objects, tome.TOME_OBJECT in new_objects,
        on["pens_gear"] and objects_ok, worldgear.HAYNEEDLE_OBJECT in new_objects,
        champions.TOHR_KREEN in new_objects, lantern_slot=lantern_slot, commander=pair[1] if objects_ok and pair else None,
        night=chosen.get("night_tint", True) is not False,
        spear=worldgear.ARANT_SPEARMAN in new_objects,
        elves=elvenevenings.FIRE in new_objects, arena_foes=arenafoes.FIRST in new_objects,
        messengers=messengers.FIELDS.obj in new_objects, area_items=area_items))]  # (Alagorn knows
    # the weapons by their own pictures; the Elven Leader gives the cloak, Father Garyn the tome and
    # Merzol's hay stash Hayneedle, of its own object)
    if with_kalzith:
        files.append((kalzith.REGION_FILE, lambda source, dest: kalzith.write_region(source, dest, pens_clones)))
    try:
        for name, write in files:
            source = find_file(game_dir, name)
            if not source:
                raise OSError(f"no {name}")
            write(source, os.path.join(DOS_DIR, name))
        LEFT_OUT.extend(alagorn.LEFT_OUT)  # (a story menu of Alagorn's too long for the game's scripts: told)
    except (gff.GffError, OSError, KeyError, struct.error, ValueError, IndexError, gpl.ScriptError) as e:
        # (RGN29's copy goes with them, and with it the pens' gifts it held, Kalzith's copy or, with
        # him off, the region's own: said too, not dropped unseen)
        gifts_too = f"; with it the gifts placed in {kalzith.REGION_FILE}" if pens_clones else ""
        for name in (kalzith.SCRIPTS_FILE, kalzith.REGION_FILE):  # (all or nothing: the game's own)
            _remove_override(os.path.join(DOS_DIR, name))
        # The fallback has the original ending. Rebuild without the sword
        # even if only the last region failed after GPLDATA was written.
        if objects_ok and pair:
            dest = os.path.join(DOS_DIR, icons.OBJECTS_FILE)
            prepcache.forget(dest)
            try:
                restored = icons.write_objects(objects, dest, on)[0]
            except (gff.GffError, OSError, KeyError, struct.error, ValueError, IndexError):
                restored = False
            if not restored:  # (a disk with no room left: and with the objects go the regions naming them)
                _remove_override(dest)
                for region in worldgear.regions(worldgear.GIFTS + worldgear.MAGIC):
                    _remove_override(os.path.join(DOS_DIR, worldgear.region_file(region)))
                LEFT_OUT.append("the new items, people and icons (could not restore the original commander)")
        # ... but the item types and names, which the Loader's items need (itemtables.py), in a copy
        # of their own if they can be
        items_too = ""
        source = find_file(game_dir, kalzith.SCRIPTS_FILE)
        try:
            if not source:
                raise OSError(f"no {kalzith.SCRIPTS_FILE}")
            itemtables.write(source, os.path.join(DOS_DIR, kalzith.SCRIPTS_FILE), lantern_slot)
        except (gff.GffError, OSError, KeyError, struct.error, ValueError, IndexError):
            items_too = "; with it the new items' types and names"
            _remove_override(os.path.join(DOS_DIR, kalzith.SCRIPTS_FILE))
        LEFT_OUT.append(f"the new scripts: Celgor, Semyon, the new people's talk ({kalzith.SCRIPTS_FILE}: {e})"
                        + gifts_too + items_too)
    areas.install(game_dir, DOS_DIR, "sl")  # (a layout that can't be built is left out, not a stopped start)
    LEFT_OUT.extend(areas.LEFT_OUT)
    return None, bool(lantern_slot)


def _skip_unmade(skip: frozenset, lantern_slot) -> frozenset:
    """SKIP with the patches whose windows the copy of RESOURCE.GFF hasn't: the lantern's square (LANTERN_SLOT) and
    the bigger game menu, whose patches alone would open the game's own menu with no frame."""
    from . import menuwindow
    if not lantern_slot:
        skip |= gamepatch.LANTERN_PATCHES
    return skip if menuwindow.made(os.path.join(DOS_DIR, icons.RESOURCE_FILE)) else skip | gamepatch.MENU_PATCHES


def _remove_override(path: str) -> None:
    """Remove an unusable copy. The game would prefer it to the original if it remained."""
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    except OSError as e:
        raise LaunchError(f'Could not remove the game data override "{path}" ({e.strerror or e}). '
                          "Check whether the file is in use and whether you can delete it, then try again.") from e


# One Loader at a time for this mod's game: the window, `play` and `dicelog` each take GAME_LOCK
# before starting the game or attaching to it, and keep it while the game runs or they follow it.
# Two at once would both make the game's changes (pickpockets, Kalzith's loot, gifts: twice) and one
# would rewrite the dos folder's copies under the other's running game. The lock is the operating
# system's on the file (Windows: msvcrt.locking; elsewhere fcntl.flock), so it goes with the process
# that held it, however that ended: a lock file left by a crash is no lock. The file holds the
# holder's pid and what it is, for the message; where the system can't lock the file (some network
# drives), that pid is checked instead, and a dead one's file taken over. It also names the game that
# runs, which outlives the Loader's lock: write_lock and unsure_lock keep that line true whatever fails.
# The file stays where it is, empty, once nobody has it: taken away by its name, it could be another's (#1758).
GAME_LOCK = os.path.join(HERE, "game.lock")
_LOCK_AT = 1 << 20  # (Windows locks bytes: one far past the pid's line, so the line can still be read)


class GameBusy(LaunchError):
    """Another Loader (or `play`, or `dicelog`) has the game."""


_HELD: Dict[str, object] = {}  # {"fd": the lock file's descriptor, "path": it, "what": the holder}


def _kernel32():
    """kernel32 with the process calls' types set (a HANDLE is pointer-sized: not cut to a C int)."""
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenProcess.restype = wintypes.HANDLE
    k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    k32.GetProcessTimes.restype = wintypes.BOOL
    k32.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
    k32.CloseHandle.restype = wintypes.BOOL
    k32.CloseHandle.argtypes = (wintypes.HANDLE,)
    k32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    k32.QueryFullProcessImageNameW.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                               ctypes.POINTER(wintypes.DWORD))
    return k32


def pid_alive(pid: int) -> bool:
    """Whether a process PID runs (for a lock file the system couldn't lock). One that has ended is not running even
    while nobody has collected it: such a game kept the player from starting another."""
    from .process import process_running
    return process_running(pid)


def process_name(pid: int) -> Optional[str]:
    """The file name of the program process PID runs (lower case, "dosbox.exe"), or None if it
    can't be told (gone, someone else's, or no way to ask on this system)."""
    if pid <= 0:
        return None
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        k32 = _kernel32()
        handle = k32.OpenProcess(0x1000, False, pid)
        if not handle:
            return None
        try:
            size = wintypes.DWORD(1024)
            buf = ctypes.create_unicode_buffer(size.value)
            if not k32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
                return None
            return os.path.basename(buf.value).lower() or None
        finally:
            k32.CloseHandle(handle)
    try:
        name = os.path.basename(os.readlink(f"/proc/{pid}/exe"))
        return re.sub(r" \(deleted\)$", "", name).lower() or None  # (Linux's word for a program updated while it runs)
    except OSError:
        return None


def process_began(pid: int) -> str:
    """When process PID began, as Windows counts it ("" if it can't be told)."""
    import ctypes
    from ctypes import wintypes
    k32 = _kernel32()
    handle = k32.OpenProcess(0x1000, False, pid)
    if not handle:
        return ""
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        if not k32.GetProcessTimes(handle, *map(ctypes.byref, times)):
            return ""
        return str(times[0].dwHighDateTime << 32 | times[0].dwLowDateTime)
    finally:
        k32.CloseHandle(handle)


def game_alive(pid: int, name: str, began: str = "") -> bool:
    """Whether the game a Loader started (GAME_LOCK's game line: its PID and program's NAME) still
    runs: the pid alive, and the process that BEGAN then. Without that (an older Loader's file), running that program where
    the system says which (a pid reused by another program since is not the game); a program started by a script has
    another name than the script's."""
    if began:
        return folderlock.same_process(pid, began)
    if not pid_alive(pid):
        return False
    now = process_name(pid)
    return now is None or not name or now == name.lower()


NO_LOCKS: set = set()  # {the drives, as os.stat numbers them, that can't lock files}


def _lock_file(fd: int) -> Optional[bool]:
    """The system's lock on FD: True taken, False held by another process, None if the system
    can't lock it."""
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, _LOCK_AT, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError as e:
        if e.errno in (errno.EACCES, errno.EAGAIN, errno.EWOULDBLOCK, getattr(errno, "EDEADLOCK", errno.EDEADLK)):
            return False
        return None


def _locked(fd: int) -> Optional[bool]:
    """_lock_file, None only for a drive that never locks a file: a failure of a moment's is none (another Loader then took
    the lock this one went on without)."""
    drive = os.fstat(fd).st_dev
    for left in range(0 if drive in NO_LOCKS else LOCK_TRIES, -1, -1):
        taken = _lock_file(fd)
        if taken is not None:
            NO_LOCKS.discard(drive)
            return taken
        if left:
            time.sleep(LOCK_WAIT)
    NO_LOCKS.add(drive)
    return None


RECORD = 4096  # (bytes a lock file has from the start: its lines change later without needing room on a full disk)
UNSURE = b"?"  # (its first byte from just before the game's program runs until it is named, and while its name changes)


def _put(fd: int, at: int, data: bytes) -> None:
    """DATA written whole at AT in FD: OSError otherwise."""
    os.lseek(fd, at, os.SEEK_SET)
    while data:
        done = os.write(fd, data)
        if done <= 0:
            raise OSError(errno.EIO, "nothing written")
        data = data[done:]


def unsure_lock(fd: int) -> None:
    """The held lock file FD marked: a game may be running that it doesn't name. Until write_lock is through, no
    Loader takes it (take_lock), whatever became of this one: a game started and not recorded was no lock (#1751)."""
    _put(fd, 0, UNSURE)


def write_lock(fd: int, text: str, game: bool = True) -> bytes:
    """TEXT put in the held lock file FD: what the file then says (still_ours). Where a GAME may run, an OSError on the way leaves it marked UNSURE, never half of
    each; where none does, in one piece with no mark: a Loader stopped there would keep the player out for nothing."""
    data = text.encode("utf-8", "surrogateescape")
    data += b"\n" * (-len(data) % RECORD)
    if game:
        unsure_lock(fd)
        _put(fd, 1, data[1:])
        os.ftruncate(fd, len(data))
        _put(fd, 0, data[:1])
    else:
        _put(fd, 0, data)
        os.ftruncate(fd, len(data))
    return data


LOCK_SEEN = 0.5  # (seconds two Loaders on a drive that can't lock files are given to see each other's words)


def still_first(fd: int, said: bytes) -> bool:
    """Whether the lock file FD still says what this process just put there, SAID. On a drive that can't lock files
    another Loader may have found it free in the same moment and written over it: whoever wrote last goes on."""
    if os.fstat(fd).st_dev not in NO_LOCKS:
        return True
    time.sleep(LOCK_SEEN)
    return _lock_said(fd) == said


def still_ours(path: str, held: dict, write: Callable[[dict], None]) -> None:
    """Just before the program runs: the file of the lock HELD at PATH says what this process put there last ("said"), or
    another Loader has written in it since, one that stood still between its look and its writing on a drive that can't lock
    files. LaunchError then. What couldn't be written in full the last time (no "said") is written again by WRITE."""
    try:
        if held["said"] is None:
            write(held)
        elif _lock_said(held["fd"]) != held["said"]:
            raise GameBusy(moved_line(path))
    except OSError as e:
        raise GameBusy(unwritten_lock_line(path, e)) from None


def written_over(held: dict) -> Optional[str]:
    """What the file of the lock HELD says where that isn't what this process put there last: another Loader's words on a
    drive that can't lock files, or another program's (one that syncs put an older file's bytes in it). None where it is,
    or can't be told."""
    try:
        said = _lock_said(held["fd"])
    except OSError:
        return "" if held["said"] is None else None
    return None if said == held["said"] else _lock_text_of(said)


def anothers(held: dict, ours: Callable[[str], bool]) -> bool:
    """Whether the file of the lock HELD, about to be let go, says what isn't this process's to empty or write over: another
    Loader's words, or none of a Loader's (OURS)."""
    words = written_over(held) if held["said"] is not None else ""
    return bool(words) and (_no_locks(held) or not ours(str(words)))


def _no_locks(held: dict) -> bool:
    """Whether the lock HELD is only its words: its drive can't lock files."""
    try:
        return os.fstat(held["fd"]).st_dev in NO_LOCKS
    except OSError:
        return False


def still_said(path: str, held: dict, write: Callable[[dict], None], ours: Callable[[str], bool],
               others: Callable[[dict, str, str], Optional[Exception]], runs: bool) -> List[str]:
    """While a game runs (RUNS): the file of the lock HELD at PATH written again by WRITE where it doesn't say what it
    should (written_over). What to tell the player where that can't be, where the words are none of a Loader's (OURS), or
    where OTHERS says that another Loader has it by now (its words are all there is on a drive that can't lock files)."""
    words = written_over(held)
    if words is None:
        return []
    if words and held["said"] is not None and not ours(words):
        return [scribbled_line(path)]
    other = others(held, path, words) if _no_locks(held) else None
    if other:
        return [str(other)]
    line = unrecorded_line(path)
    told = line in RECOVERED
    record(path, lambda: write(held))
    if line not in RECOVERED or told:
        return []
    RECOVERED.remove(line)
    return [line] if runs else []


def _lock_said(fd: int) -> bytes:
    """What the lock file FD says; nothing where it is blank (a power cut leaves noughts)."""
    os.lseek(fd, 0, os.SEEK_SET)
    said = b""
    while len(said) < 1 << 16 and (more := os.read(fd, 1 << 16)):
        said += more
    return said if said.strip(b"\0 \r\n\t") else b""


def _open_lock(path: str, flags: int) -> int:
    """PATH opened if it is a file, or made if there is none and FLAGS is for writing: never through a link (Windows'
    open knows no way not to follow one)."""
    if os.path.lexists(path):
        if not _plain_file(path):
            raise OSError(errno.EINVAL, "no plain file", path)
    elif flags & os.O_RDWR:
        flags |= os.O_CREAT | os.O_EXCL
    return os.open(path, flags | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0), 0o644)


def still_there(fd: int, path: str, doubt: bool = False) -> bool:
    """Whether PATH leads to the open file FD: not once the file was taken away, or its folder moved and another put
    in its place (a disk, a synced folder). DOUBT: the answer where it can't be told. One that can't be opened may be
    another's all the same: the system still says which file it is."""
    now = -1
    try:
        now = _open_lock(path, os.O_RDONLY)
        return os.path.sameopenfile(now, fd)
    except OSError:
        if not doubt:
            return False
        try:
            there = look.itself(path)
            return there is not None and (not there.st_ino or os.path.samestat(there, os.fstat(fd)))
        except OSError:
            return True
    finally:
        if now >= 0:
            with contextlib.suppress(OSError):
                os.close(now)


def _lock_text_of(said: bytes) -> str:
    return said.decode("utf-8", "surrogateescape").replace("\r\n", "\n")


def lock_text(fd: int, path: str) -> str:
    """What the held lock file FD says, read through FD: never at its PATH, where one failed read said that no game
    runs (Codex on #1702). GameBusy where it can't be read, FD let go with nothing in it changed."""
    try:
        return _lock_text_of(_lock_said(fd))
    except OSError:
        drop_lock(fd, keep=True)
        raise GameBusy(unreadable_lock_line(path)) from None


def take_lock(path: str, busy: Callable[[bool], Exception], holder_runs: Callable[[str, bool], bool],
              ours: Callable[[str], bool]) -> Optional[int]:
    """The lock file PATH held by this process: its descriptor, or None in a folder where nothing can be changed (no
    lock to be had, and nothing to guard). Raises BUSY(True) if another process holds it, BUSY(False) if its words name one
    that still runs, HOLDER_RUNS says: where the system can't lock the file, and (HOLDER_RUNS' LOCKED) where another Loader found
    that it couldn't. A file that is only read-only (another account's, or made so) is locked all the same (#1695), and
    made one that can be written, with what it said; so is one with a second name, for this folder alone (_new_lock).
    Where the saves can be changed there is a lock or no start: GameBusy too, with what to do, for one that can't be
    opened at all (it may be in use, #1704) or written, a link in its place (never followed) and a folder that takes no
    new file (#1728). So for one whose words aren't the Loader's own (OURS says; its first character alone let a player's own
    file be emptied, #1767): it may be a save, and nothing in it is touched (#1756)."""
    folder, read_only, parted = os.path.dirname(path) or ".", 0, False
    for left in range(LOCK_TRIES, -1, -1):
        only_read = False
        try:
            fd = _open_lock(path, os.O_RDWR)
        except OSError:
            try:
                fd, only_read = _open_lock(path, os.O_RDONLY), True
            except OSError:
                there = _plain_file(path)
                if not _can_change(folder):
                    return None
                if not left:  # (Windows: one being deleted as an older Loader ends opens for nobody a moment)
                    raise GameBusy(unreadable_lock_line(path) if there else no_lock_line(path)) from None
                time.sleep(LOCK_WAIT)
                continue
        try:
            found = os.fstat(fd)
            if found.st_size > MOST:
                raise GameBusy(strange_lock_line(path))
            taken = _locked(fd)
            said = b"" if taken is False else _lock_said(fd)
            words = _lock_text_of(said)
            if taken is False:
                with contextlib.suppress(OSError):
                    words = _lock_text_of(_lock_said(fd))
                raise busy(True) if holder_runs(words, False) else GameBusy(nobodys_lock_line(path))
            if not still_there(fd, path):  # (taken from a file another took away and made anew since: try again)
                gone, fd = fd, -1
                close_lock(gone)
                time.sleep(LOCK_WAIT)
                continue
            if said and not ours(words):
                raise GameBusy(strange_lock_line(path))
            if holder_runs(words, bool(taken)):
                raise busy(False)
            if found.st_nlink > 1 and not parted:  # (a copy of the folder made with hard links: another game's lock too)
                parted, there, fd = True, fd, -1  # (_new_lock lets it go)
                if not _new_lock(there, path, said):
                    raise GameBusy(strange_lock_line(path))
                continue
            if not only_read:
                if os.name != "nt":  # (another account's Loader must see it held, and take it where it may write in the folder)
                    with contextlib.suppress(OSError):
                        mode = found.st_mode & 0o777 | 0o644 | os.stat(folder).st_mode & 0o022
                        if mode != found.st_mode & 0o777:
                            os.fchmod(fd, mode)
                return fd
            if read_only == 2:  # (it can't be made one that can be written: a game in it would go unrecorded)
                if _can_change(folder):
                    raise GameBusy(unwritten_lock_line(path))
                os.close(fd)
                return None
        except BaseException as e:
            if fd >= 0:
                with contextlib.suppress(OSError):
                    os.close(fd)
            if isinstance(e, OSError):  # (it can't be looked into: it may name a game that runs)
                raise GameBusy(unreadable_lock_line(path)) from None
            raise
        read_only += 1
        _writable_lock(fd, path, said)  # (then as any other: whoever takes it first has it)
    raise GameBusy(unreadable_lock_line(path))


MOST = 1 << 16  # (bytes a lock file may have: a longer one is no Loader's)
LOCK_TRIES = 10
LOCK_WAIT = 0.05  # (seconds between tries at a lock file that can't be opened)


def unreadable_lock_line(path: str) -> str:
    """(Deleted, not moved: Windows deletes a file that this account has no rights to, and often doesn't move it.)"""
    return (f"Another Loader may be running: its lock file, {path}, can't be read. Two at once would write over each "
            "other's saves. If no other Loader and no game is open, delete that file, then start the game again.")


def nobodys_lock_line(path: str) -> str:
    """Why nothing starts where the system says that PATH is locked, and its words name nobody who runs here."""
    return (f"Another Loader has {path}, perhaps on another computer, or its drive lets no program lock a file. Two games at "
            "once would write over each other's saves. Close that Loader and its game. If there is none, move that folder to "
            "this computer's own disk. Then start the game again.")


def lost_line(path: str) -> str:
    """What the player is told when a lock file went missing while the game runs and can't be made anew (keep_locks)."""
    return (f"The Loader's lock file {path} is gone, and this account can't make it again in that folder now. Until it can, "
            "start no other game there: two at once would write over each other's saves.")


def unguarded_line() -> str:
    """What the player is told where a Loader follows a game and nothing says which folder it plays in (folderlock.follow)."""
    return ("The Loader can't tell which folder the running game was started from, so it can't keep a second game from "
            "writing over this one's saves. Start no other game until this one has closed.")


def scribbled_line(path: str) -> str:
    """What the player is told when another program wrote in a lock file while the game runs (still_said)."""
    return (f"Another program wrote in {path}, the Loader's lock file, so the Loader leaves it as it is. Move it to another "
            "place, and the Loader makes a new one. Until then start no other game there: two at once would write over each "
            "other's saves.")


def strange_lock_line(path: str) -> str:
    """Why nothing starts on a lock file marked UNSURE, or one that isn't the Loader's."""
    return (f"The Loader can't tell whether a game is still running in {os.path.dirname(path)}: {path} is unfinished, or "
            "isn't the Loader's own file. Two games at once would write over each other's saves. If no other Loader and "
            "no game is open, move that file to another place, then start the game again.")


def unwritten_lock_line(path: str, why: Optional[OSError] = None) -> str:
    """Why nothing starts where the game that runs couldn't be written down."""
    because = f" ({why.strerror or why})" if why else ""
    return (f"The Loader can't write in {path}{because}, so it couldn't keep a second game from writing over this one's "
            "saves. Make some room on that disk and let this account write that file, then start the game again.")


def unrecorded_line(path: str) -> str:
    """What the player is told when the game runs and couldn't be written down (its lock file stays UNSURE)."""
    return (f"The game has started, but the Loader couldn't write that down in {path}. Close the game before you close "
            "the Loader. Until then no other Loader starts a game there.")


def moved_line(path: str) -> str:
    """Why nothing starts where a lock's folder was replaced since it was taken (the start can take a minute)."""
    return (f"{os.path.dirname(path)} was moved or changed while the Loader made the game ready, so the game wasn't "
            "started. If that folder is on another drive or a network, make sure it is connected. Then start the game again.")


def doubt_line(path: str, began: str) -> str:
    """What a refusal adds where the lock file PATH names a process that BEGAN then, and whether it still runs can't be
    told: its number is another container's (folderlock.elsewhere), or when it began wasn't known."""
    if began == folderlock.UNKNOWN:
        return f" If that process is another program, move {path} to another place."
    if not folderlock.elsewhere(began):
        return ""
    return (" It was started from another container (such as Flatpak's), so the Loader can't see whether it has ended. If it "
            f"has, move {path} to another place.")


def no_lock_line(path: str) -> str:
    """Why nothing starts where the saves can be changed and no lock can be made."""
    why = (f"{path} isn't the Loader's own file. Move it away" if os.path.lexists(path) else
           "this account can change the saves there but can't make a new file. Let it write in that folder")
    return (f"The Loader can't keep a second one from {os.path.dirname(path)}, and two at once would write over each "
            f"other's saves: {why}, then start the game again.")


def _plain_file(path: str) -> bool:
    try:
        return stat.S_ISREG(os.lstat(path).st_mode)
    except OSError:
        return False


DENIED = (errno.EACCES, errno.EPERM, errno.EROFS)


def _can_change(folder: str) -> bool:
    """Whether this account can write in FOLDER, or over a save there. No only where that is sure: a folder that can't
    be listed may have saves that can be written (#1752)."""
    from . import ravager
    try:
        fd, name = temporary_beside(os.path.join(folder, "write"))
        os.close(fd)
        with contextlib.suppress(OSError):
            os.remove(name)
        return True
    except OSError as e:
        try:
            if look.found(folder) is None:
                return False
        except OSError:
            return True
        if e.errno not in DENIED:  # ("not there" too: Windows' guard on folders says that of a file it lets nobody make)
            return True
    try:
        names = [n for n in look.names(folder) or () if ownsaves.is_save(n) or n.upper() in ravager.SHEET_FILES]
    except OSError:
        return True
    for name in names:
        try:  # (for writing alone: that may be allowed where reading isn't)
            os.close(os.open(os.path.join(folder, name), os.O_WRONLY | getattr(os, "O_NONBLOCK", 0)))
            return True
        except OSError as e:
            if e.errno not in DENIED + look.NOWHERE:  # (a link that leads nowhere is no save here)
                return True
    return False


def _writable_lock(fd: int, path: str, said: bytes) -> None:
    """The read-only lock file PATH, held as FD, made one this process can write, if it can; FD let go. Another's
    file is replaced by one that says the same (SAID): it may name a game that still runs."""
    try:
        if os.name == "nt":
            os.chmod(path, 0o644)
        else:
            os.fchmod(fd, 0o644)
    except OSError:
        _new_lock(fd, path, said)
    else:
        close_lock(fd)


def _new_lock(fd: int, path: str, said: bytes) -> bool:
    """The held lock file PATH replaced by a new one that says the same, SAID; FD let go. Whoever takes that one first has
    it (still_there). False if it couldn't be."""
    new = None
    try:
        made, new = temporary_beside(path)
        with os.fdopen(made, "wb") as f:
            f.write(said)
        os.chmod(new, 0o644)
        if os.name == "nt":  # (it replaces no open file)
            os.close(fd)
            fd = -1
        os.replace(new, path)
        return True
    except OSError:
        if new:
            with contextlib.suppress(OSError):
                os.remove(new)
        return False
    finally:
        if fd >= 0:
            close_lock(fd)


def drop_lock(fd: int, keep: bool) -> None:
    """take_lock's FD let go, and its file emptied unless KEEP (a game it names, or may, still runs). Only through FD:
    at its path there may be another's by now (#1758)."""
    if not keep:
        try:
            os.ftruncate(fd, 0)
        except OSError:  # (blank then: words that name this Loader would keep others out while its window is open)
            with contextlib.suppress(OSError):
                _put(fd, 0, b"\n" * RECORD)
    close_lock(fd)


def close_lock(fd: int) -> None:
    """The lock on FD let go, its words as they are."""
    with contextlib.suppress(OSError):
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, _LOCK_AT, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    with contextlib.suppress(OSError):
        os.close(fd)


def _lock_words(path: Optional[str]) -> str:
    """What the lock file PATH says, for a message or to find a game by: nothing where it can't be read. Whether a game
    runs is asked of lock_text."""
    try:
        with open(path or GAME_LOCK, encoding="utf-8", errors="surrogateescape", newline="") as f:
            return f.read()
    except OSError:
        return ""


def _holder_in(said: str) -> Tuple[int, str]:
    pid, _, what = said.partition("\n")[0].strip().partition(" ")
    return (int(pid), what) if pid.isdecimal() else (0, "")


def lock_holder(path: Optional[str] = None) -> Tuple[int, str]:
    """(pid, what) the lock file names (0, "" if none)."""
    return _holder_in(_lock_words(path))


GAME_LINE = "game"  # (the lock file's second line: "game PID PROGRAM", the game the holder started)
MEMORY_LINE = "memory"  # (its next, for a game in DOSBox-X: "memory PATH", that game's memory file)
FOLDER_LINE = "folder"  # (its next: "folder PATH", the folder that game was started from)
# (its next: "engine ENGINE FOLDER": DOSBOX and the cloud_saves mounted over the game's folder, "" for none, or RECOMPILED and
# the base of the saves' own folders, if it has one; the folder in JSON)
ENGINE_LINE = "engine"
DOSBOX, RECOMPILED = "dosbox", "recompiled"
BEGAN_LINE = "began"  # (its next: "began WHEN", when that game's process did: folderlock.began)
HOLDER_LINE = "holder"  # (and the last, always there since 2.22.0: "holder WHEN", when the Loader on the first line did)
WHEN = r"(\?|\d+( pid:\[\d+\])?|\w{3}_\w{3}_\d+_[\d:]+_\d+)"  # (Windows' and Linux's, macOS')
OLD_HOLDERS = r"the Loader|the Loader's window|the dicelog command|Play .*"  # (who held it, before that line)


def _ours(said: str) -> bool:
    """Whether SAID is what a Loader, of any version, writes in GAME_LOCK: who holds it, then its game's lines. A later
    version's may have more of them, before the holder's: both may be on one computer, and each must leave the other's game be."""
    game = rf"(\n{GAME_LINE} \d+ [^\n]*(\n{MEMORY_LINE} [^\n]+)?(\n{FOLDER_LINE} [^\n]+)?(\n{BEGAN_LINE} {WHEN})?)?"
    known = "|".join((GAME_LINE, MEMORY_LINE, FOLDER_LINE, ENGINE_LINE, BEGAN_LINE, HOLDER_LINE))
    lines = rf"(\n{GAME_LINE} \d+ [^\n]*)?(\n(({MEMORY_LINE}|{FOLDER_LINE}|{ENGINE_LINE}) [^\n]+|{BEGAN_LINE} {WHEN}|(?!({known})\b)[a-z]+( [^\n]*)?))*"
    return bool(re.fullmatch(rf"\d+ ([^\n]+{lines}\n{HOLDER_LINE} ({WHEN})?|({OLD_HOLDERS}){game})", said.rstrip("\n"), re.ASCII))


def _word_in(said: str, wanted: str) -> str:
    """What follows WANTED in a lock file's lines about its game, or ""."""
    for line in said.split("\n")[1:]:  # (the rest whole: a folder's name may end in a space, Codex's #1659)
        word, _, rest = line.partition(" ")
        if word == wanted and rest:
            return rest
    return ""


def _game_in(said: str) -> Tuple[int, str]:
    lines = said.split("\n")
    if not said[:1].isdigit() or len(lines) < 2:  # (UNSURE: hold_game says so)
        return 0, ""
    word, _, rest = lines[1].strip().partition(" ")
    pid, _, name = rest.partition(" ")
    return (int(pid), name) if word == GAME_LINE and pid.isdecimal() else (0, "")


def lock_memory(path: Optional[str] = None) -> str:
    """The memory file the lock file says its game has (DOSBox-X's: dosboxx.py), or ""."""
    return _word_in(_lock_words(path), MEMORY_LINE)


def game_there(path: str, said: Optional[str] = None) -> Tuple[Optional[dict], str, str]:
    """The game that runs, as the lock file PATH of a mod folder names it (in folderlock's words), the folder it was
    started from and its ENGINE_LINE. (None, "", "") if none runs. SAID: the file's words, read already. A Loader before 2.22.0
    wrote no such line: its game has its saves in its own folder, and its engine is told by its program's name, or by the
    memory file that only DOSBox-X has (a script or a link may start that one: /snap/bin)."""
    if said is None and "fd" in _HELD and _HELD.get("path") == path:  # (known then: nothing to read that can fail)
        pid, name = _HELD.get("game", (0, ""))
        began, folder, plays, memory = (str(_HELD.get(word) or "") for word in ("began", "folder", "engine", "memory"))
    else:
        said = _lock_words(path) if said is None else said
        pid, name = _game_in(said)
        began, folder, plays, memory = (_word_in(said, line) for line in (BEGAN_LINE, FOLDER_LINE, ENGINE_LINE, MEMORY_LINE))
    if not pid or not game_alive(pid, name, began):
        return None, "", ""
    plays = plays or (DOSBOX if memory or "dosbox" in name.lower() else RECOMPILED)
    return {"pid": pid, "began": began or folderlock.game_began(pid), "program": name}, folder, plays


def game_started(pids: List[int], said: List[str], given: str) -> Tuple[Optional[dict], str, str]:
    """The running game whose processes are PIDS and whose command line SAID, as game_there: by this mod folder's lock
    file, or by that of the one that SAID leads to. Its configuration is there, and one mod folder runs one game, so that
    one's word is taken also where it names a script that is no parent of the emulator; not against GIVEN, a game folder
    in SAID, which is the folder where a Loader before 2.22.0 wrote none ("" if nothing says). GameBusy where that file can't be read, or its game is just being started."""
    game, folder, plays = game_there(GAME_LOCK)
    if game and game["pid"] in pids:
        return game, folder or given, plays
    for one in dict.fromkeys(up for arg in said if os.path.isabs(arg) for up in (os.path.dirname(arg), os.path.dirname(os.path.dirname(arg)))):
        path = os.path.join(one, os.path.basename(GAME_LOCK))
        game, folder, plays = game_there(path, _words_there(path))
        if game and (game["pid"] in pids or not given or look.real(folder) == look.real(given)):
            return game, folder or given, plays
    return None, "", ""


def _words_there(path: str) -> str:
    """_lock_words of another mod folder's lock file: nothing only where there is none. GameBusy where it can't be read, or is
    marked UNSURE: which folder that game plays in is known in a moment."""
    try:
        if look.found(path, denied=True) is None:
            return ""
        with open(path, encoding="utf-8", errors="surrogateescape", newline="") as f:
            said = f.read()
    except OSError:
        raise GameBusy(unreadable_lock_line(path)) from None
    if said.startswith(UNSURE.decode()):
        raise GameBusy(strange_lock_line(path))
    return said


@folderlock.alone
def running_dir(sequel: bool, path: Optional[str] = None) -> Optional[str]:
    """The folder the game now running was started from, by this Loader or one closed since: its saves are there,
    whatever folder the Options tab names (a player may have two copies of a game). None if no game runs, it is the
    other game (SEQUEL: Wake of the Ravager's folder is wanted), or its lock is an older Loader's, without the folder."""
    from . import ravager
    folder = folderlock.joined()[0] if path is None else ""  # (another mod folder's Loader started it)
    if not folder:
        folder = game_there(path or GAME_LOCK)[1]
    if not folder or not find_file(folder, "DSUN.EXE"):
        return None
    return folder if ravager.is_wotr_dir(folder) == bool(sequel) else None


@folderlock.alone
def memory_game(path: Optional[str] = None) -> Tuple[int, str]:
    """(pid, memory file) of the DOSBox-X game started from this folder if it still runs and has a
    memory file; (0, "") otherwise."""
    pid = running_game(path)
    memory = lock_memory(path) if pid else ""
    return (pid, memory) if pid and memory else (0, "")


def game_memory_file(pid: int) -> str:
    """The memory file of the game running as process PID, if it is a DOSBox-X this Loader (or one
    before it, from this folder) started with one, or one whose own configuration names one
    (dosboxx.process_memory_file: a DOSBox-X started by the playtest kit); "" for a DOSBox 0.74
    or anything else, whose memory is read from its process."""
    if isinstance(_HELD.get("game"), tuple) and _HELD["game"][0] == pid and _HELD.get("memory"):
        return str(_HELD["memory"])
    known, memory = memory_game()
    if known == pid and memory:
        return memory
    from .process import is_dosbox_x
    if is_dosbox_x(process_name(pid) or ""):
        return dosboxx.process_memory_file(pid) or ""
    return ""


def lock_game(path: Optional[str] = None) -> Tuple[int, str]:
    """(pid, program) of the game the lock file says was started (0, "" if none)."""
    return _game_in(_lock_words(path))


@folderlock.alone
def running_game(path: Optional[str] = None) -> int:
    """The pid of the game a Loader started from this folder if it still runs (the Loader that
    started it closed since, or this one), else 0."""
    game = game_there(path or GAME_LOCK)[0]
    return game["pid"] if game else 0


def game_running_line(pid: int) -> str:
    return (f"The game started from this Obsidian Edition folder earlier is still running (process {pid}), "
            "though the Loader that started it has closed. Close that game first: starting it again now "
            "would write the mod's files under it.")


def busy_line(pid: int, what: str) -> str:
    """Why the game can't be started or followed here: another holds it."""
    who = f"{what} (process {pid})" if what and pid else (f"process {pid}" if pid else "another Loader")
    return (f"The game is already started or followed by {who}, from this Obsidian Edition folder. Only one may "
            "start it or follow it at a time: close that one (or the game it started) first.")


def _other_holder(said: str, locked: bool) -> bool:
    """Whether the lock file's words SAID name another Loader that still runs (take_lock's HOLDER_RUNS). LOCKED: only where
    they say when it began: its number may be another program's since."""
    pid, began = _holder_in(said)[0], _word_in(said, HOLDER_LINE)
    if not pid or locked and (not began or folderlock.elsewhere(began)):
        return False
    if pid == os.getpid() and not folderlock.elsewhere(began):
        return False
    return folderlock.same_process(pid, began) if began else pid_alive(pid)


@folderlock.alone
def hold_game(what: str, path: Optional[str] = None) -> None:
    """Take the game's lock for this process (WHAT: who holds it, for another's message); nothing if
    this process holds it already. Raises GameBusy, naming the holder, if another process does, or where the file
    can't be the lock (take_lock) or be written. Where the mod's folder was moved and another is there now, or the file was
    taken away, the lock held is let go and that one's taken (#1766), with the game of this Loader's that still runs."""
    path = path or GAME_LOCK
    old: Dict[str, object] = {}
    if "fd" in _HELD and _HELD.get("path") == path:
        if still_there(_HELD["fd"], path):
            return
        if running_game(path):  # (let go last, and held on where the new one can't be had: keep_locks tries again)
            old = dict(_HELD)
            _HELD.clear()
        else:
            _let_go()
    try:
        _take_game(what, path, old)
    finally:
        if old and "fd" not in _HELD:
            _HELD.update(old)
            old = {}
    if old:
        _give_up(old, True)


def _take_game(what: str, path: str, old: Dict[str, object]) -> None:
    """hold_game's lock file PATH taken, with the game of OLD, the lock held before it, that still runs."""
    fd = take_lock(path, lambda locked: _busy_game(path, locked), _other_holder, _ours)
    if fd is None:
        return
    said = lock_text(fd, path)
    game, began = _game_in(said), _word_in(said, BEGAN_LINE)  # (a game a closed Loader started, still running: its line kept)
    alive = bool(game[0]) and game_alive(*game, began)
    memory = _word_in(said, MEMORY_LINE)
    if memory and not alive:  # (a DOSBox-X game that ended with no Loader watching: its file left behind)
        dosboxx.remove_memory_file(memory)
    _HELD.update(fd=fd, path=path, what=what, game=game if alive else (0, ""), memory=memory if alive else "",
                 folder=_word_in(said, FOLDER_LINE) if alive else "", engine=_word_in(said, ENGINE_LINE) if alive else "", began=began if alive else "", unsure=False, said=None)
    if old and alive and game[0] != old["game"][0]:
        _HELD.clear()
        close_lock(fd)
        raise GameBusy(game_running_line(game[0]) + doubt_line(path, began))
    _HELD.update({word: old.get(word, "") for word in ("game", "memory", "folder", "engine", "began") if old})
    try:
        _write_lock()
        first = still_first(fd, _HELD["said"])
    except OSError as e:
        if old:  # (held all the same: keep_locks writes it as soon as it can)
            return
        _let_go()
        raise GameBusy(unwritten_lock_line(path, e)) from None
    if not first:
        _HELD.clear()
        close_lock(fd)
        raise _busy_game(path, False)


def _busy_game(path: str, locked: bool) -> Exception:
    """The refusal where another Loader holds the lock file PATH (LOCKED: the system says so, not only its words)."""
    words = _lock_words(path)
    return GameBusy(busy_line(*_holder_in(words)) + ("" if locked else doubt_line(path, _word_in(words, HOLDER_LINE))))


def _others_there(held: dict, path: str, words: str) -> Optional[Exception]:
    """The refusal where WORDS, what the file of HELD at PATH says, name another Loader that runs, or another game than
    this one's."""
    game, began = _game_in(words), _word_in(words, BEGAN_LINE)
    if _other_holder(words, False):
        return _busy_game(path, False)
    if game[0] and game[0] != held.get("game", (0, ""))[0] and game_alive(*game, began):
        return GameBusy(game_running_line(game[0]) + doubt_line(path, began))
    return None


KEEP_SECONDS = 2.0  # (between two looks at the held locks while a game runs)
_kept = 0.0
_slower = 1  # (times KEEP_SECONDS after a look that failed: each try takes up to half a second)
_told: List[str] = []  # (what the last look told)


def look_anew() -> None:
    """Another game from now on: keep_locks looks at once, and what it told of the last one says nothing of this one."""
    global _kept, _slower, _told
    _kept, _slower, _told = float("-inf"), 1, []


def keep_locks() -> Optional[str]:
    """Called all the time while a game runs that this Loader started or follows: a lock file that was taken away, or whose
    folder was replaced, is taken anew, so no other Loader finds none. Where that can't be, it is tried again at each look.
    What to tell the player then, once."""
    global _kept, _slower, _told
    if not (_HELD or folderlock._HELD) or time.monotonic() - _kept < KEEP_SECONDS * _slower \
            or not folderlock.BUSY.acquire(blocking=False):  # (a save is being changed: at the next look)
        return None
    try:
        lost = _keep_game() + folderlock.keep()
        _slower = min(2 * _slower, 8) if lost else 1
        _told, said = lost, [line for line in lost if line not in _told]
        _kept = time.monotonic()
        return "\n".join(said) or None
    finally:
        folderlock.BUSY.release()


def say(text: str) -> None:
    """TEXT printed, if it can be: the output may be closed, on a full disk, or lack a letter of a folder's name."""
    try:
        print(text, flush=True)
    except UnicodeError:
        say(text.encode("ascii", "backslashreplace").decode())
    except (OSError, ValueError):
        pass


@contextlib.contextmanager
def locks_kept(tell: Callable[[str], None]) -> Iterator[None]:
    """keep_locks called all the time by a thread of its own, whatever the caller waits for (the game's memory, a box that
    waits for a click), and what it says told by TELL, which must not wait either."""
    done = threading.Event()

    def look_after() -> None:
        while not done.wait(KEEP_SECONDS / 2):
            try:
                lost = keep_locks()
                if lost:
                    tell(lost)
            except Exception as e:  # (never the end of it)
                say(f"The Loader's look at its lock files failed: {type(e).__name__}: {e}")
    looking = threading.Thread(target=look_after, name="locks", daemon=True)
    looking.start()
    try:
        yield
    finally:
        done.set()
        looking.join()


def _keep_game() -> List[str]:
    """keep_locks' look at the game's own lock (folderlock.keep looks at the others). What to tell the player."""
    lost: List[str] = []
    path = str(_HELD.get("path"))
    try:
        if "fd" not in _HELD:
            return []
        there = still_there(_HELD["fd"], path, doubt=True)
        if not there and look.is_folder(os.path.dirname(path)):
            hold_game(str(_HELD["what"]), path)
            there = "fd" in _HELD and still_there(_HELD["fd"], path, doubt=True)
            if not there:
                lost.append(lost_line(path))
        if there:
            lost += still_said(path, _HELD, _write_lock, _ours, _others_there, bool(running_game(path)))
    except LaunchError as e:
        if not still_there(_HELD.get("fd", -1), path):  # (else only the look had failed)
            lost.append(str(e))
    except OSError:
        pass
    return lost


def _write_lock(held: Optional[dict] = None, holder: bool = True) -> None:
    """The lines of the lock file HELD (_HELD): this process and what it is (HOLDER, else nobody: it lets go); the game it (or
    a Loader before it) started, if any. OSError if they can't be written."""
    held = _HELD if held is None else held
    pid, name = held.get("game", (0, ""))
    text = f"{os.getpid() if holder else 0} {held['what']}\n" + (f"{GAME_LINE} {pid} {name}\n" if pid else "")
    for word, line in (("memory", MEMORY_LINE), ("folder", FOLDER_LINE), ("engine", ENGINE_LINE), ("began", BEGAN_LINE)):
        said = str(held.get(word) or "")
        if pid and said and "\n" not in said:  # (a folder's name may hold one on Linux: not known then)
            text += f"{line} {said}\n"
    held["said"] = None
    held["said"] = write_lock(held["fd"], text + f"{HOLDER_LINE} {folderlock.began(os.getpid()) if holder else ''}\n", bool(pid))


def record(path: str, write: Callable[[], None]) -> None:
    """The game that runs put in the held lock file PATH by WRITE. Where that fails its mark stays, and the player is
    told once the start is through (unless a later try goes well)."""
    line = unrecorded_line(path)
    try:
        write()
        RECOVERED[:] = [said for said in RECOVERED if said != line]
    except OSError:
        if line not in RECOVERED:
            RECOVERED.append(line)


@folderlock.alone
def note_game(pid: int, program: str, memory: str = "", folder: str = "", engine: str = "") -> None:
    """The game this process started (its pid and program; MEMORY its memory file, for one in
    DOSBox-X; FOLDER the one it was started from: running_dir; ENGINE what ENGINE_LINE says of it, "" for what is known) written in the held lock file: while it runs, no Loader starts the game again from
    this folder (running_game), even once this one has let the lock go (the window closed with the
    game still running), and a Loader opened later finds its memory (memory_game). _may_run marks the file before the
    program runs: without that mark, a disk that takes nothing more leaves the game unrecorded."""
    if "fd" in _HELD:
        same = _HELD.get("game", (0, ""))[0] == pid
        before = str(_HELD.get("began") or "") if same else ""
        _HELD["engine"] = engine or (_HELD.get("engine") if same else "")
        _HELD["game"] = (pid, os.path.basename(os.path.realpath(program)).lower() if program else "")
        _HELD["began"] = folderlock.game_began(pid, before)
        _HELD["memory"] = memory
        _HELD["folder"] = os.path.abspath(folder) if folder else ""
        _HELD["unsure"] = False  # (this Loader knows the game now, whatever its file says)
        record(str(_HELD["path"]), _write_lock)


@folderlock.alone
def release_game() -> None:
    """Let the game's lock and its folder's go (nothing if this process doesn't hold them); their files emptied."""
    folderlock.release()
    _let_go()


def _let_go() -> None:
    """The game's lock alone let go. Its words stay while the game runs, or may; they name no holder then (and the game,
    where it couldn't be written down before: the disk may have room now)."""
    if "fd" not in _HELD:
        _HELD.clear()
        return
    runs = bool(running_game(str(_HELD["path"])))
    held = dict(_HELD)
    _HELD.clear()
    if held.get("memory") and not runs:  # (the game in DOSBox-X has ended: its memory file goes)
        dosboxx.remove_memory_file(str(held["memory"]))
    _give_up(held, runs)


def _give_up(held: dict, runs: bool) -> None:
    """The file of HELD let go, with its game if that RUNS and no holder; as it is where it is another Loader's by now."""
    if anothers(held, _ours):
        close_lock(held["fd"])
        return
    if runs:
        with contextlib.suppress(OSError):
            _write_lock(held, holder=False)
    drop_lock(held["fd"], runs or bool(held.get("unsure")))


def holds_game() -> bool:
    """Whether this process holds the game's lock."""
    return "fd" in _HELD


# Windows' codes for a program that crashes (DOSBox itself, not the game in it)
CRASH_CODES = {0xC0000005: "an access violation", 0xC00000FD: "a stack overflow", 0xC0000409: "a stack buffer overrun"}
# ... and the code Windows gives a program it closes after it stopped responding (the player chose
# to close it, or Windows did): a freeze, not a crash (Daaki's game on Dark Sun Recompiled, 2026-12-05)
HUNG_CODE = 0xCFFFFFFF


# what launch() last started: the recompiled program's path, or None for DOSBox (closed_line,
# started_line: by what was started, not by what the settings say now)
STARTED: Optional[str] = None
# ... and, when it was DOSBox, which: GOG's 0.74 (dosboxx.GOG) or the player's DOSBox-X, and that
# one's program
STARTED_ENGINE: str = dosboxx.GOG
STARTED_DOSBOX_X: Optional[str] = None
# ... and the game's folder it started (the freeze report's saves: freeze.bundle_files)
STARTED_DIR: Optional[str] = None


def engine_name() -> str:
    """What launch() last started, as the log names it."""
    if STARTED:
        return "Dark Sun Recompiled"
    return dosboxx.NAME if STARTED_ENGINE == dosboxx.DOSBOX_X else "DOSBox"


def started_line(game_dir: str) -> str:
    """The log's line for the game started from GAME_DIR: in DOSBox, in DOSBox-X (which program),
    or as Dark Sun Recompiled (which program), so a player sees which one runs."""
    from . import ravager
    name = "Wake of the Ravager" if ravager.is_wotr_dir(game_dir) else "Shattered Lands"
    if STARTED:
        return f"Starting {name} from {game_dir} as Dark Sun Recompiled ({STARTED})."
    if STARTED_ENGINE == dosboxx.DOSBOX_X:
        return f"Starting {name} from {game_dir} in DOSBox-X ({STARTED_DOSBOX_X})."
    return f"Starting {name} from {game_dir} in DOSBox."


def closed_line(code: int) -> str:
    """The log's line for DOSBox (or DOSBox-X, or the recompiled program, if that was started)
    closing with exit code CODE."""
    name = engine_name()
    if code == 0:
        return f"{name} closed."
    if code < 0 and code & 0xFFFFFFFF not in CRASH_CODES and code & 0xFFFFFFFF != HUNG_CODE:  # (not Windows: ended by a signal)
        return f"{name} closed: it was ended by signal {-code}" + (
            " (killed)." if code in (-9, -15) else f". That is {name} itself failing, not the game stopping "
            "with an error.")
    if code & 0xFFFFFFFF == HUNG_CODE:
        return (f"{name} closed: it stopped responding and Windows closed it (code {HUNG_CODE:08X}h). "
                f"That is {name} itself freezing, not the game stopping with an error.")
    known = CRASH_CODES.get(code & 0xFFFFFFFF)
    if known:
        return (f"{name} closed: it crashed ({known}, code {code & 0xFFFFFFFF:08X}h). That is {name} "
                "itself failing, not the game stopping with an error.")
    return f"{name} closed with exit code {code}."


# GAMEEND.COM, run after the game, notes in GAMEEND.TXT (in DOS_DIR) how the game stopped with an
# error; the Loader's crash reports go in CRASH_DIR
GAME_END_COM = "GAMEEND.COM"
UMB_PLUS_COM = "UMBPLUS.COM"  # (dos/umbplus.asm)
GAME_END = os.path.join(DOS_DIR, "GAMEEND.TXT")
# and in GAMEOK.TXT that it ended as usual: without either, DOSBox closed while the game still ran
GAME_OK = os.path.join(DOS_DIR, "GAMEOK.TXT")
CUT_OFF = ("The game didn't end on its own: DOSBox closed while it was still running (closed with its "
           "window's button, or after the game froze, or DOSBox stopped with an error of its own).")
CRASH_DIR = os.path.join(HERE, "crash-logs")
DOSBOX_OUTPUT = ("stdout.txt", "stderr.txt")  # DOSBox's own messages with -noconsole (its folder)


# DSCLOG's GAMEMSG.BIN (DOS_QUIT): the game's last text to the screen and its stack as it quit
# with an error code ("GMSG", the code, the load segment, SS, SP, MSG_STACK bytes, the text's
# length, the text)
GAME_MESSAGE = os.path.join(DOS_DIR, "GAMEMSG.BIN")
MSG_STACK = 256
DGROUP_SEG = 0x4356  # (the game's code segments lie below its data, from its load segment)
EXE_HEADER = 0x5400


def game_message(data: bytes) -> Optional[str]:
    """GAMEMSG.BIN as lines for the crash report: what the game printed (its fatal error's text,
    which the game clears from the screen as it quits), and the far calls' ways back on its stack
    as places in DSUN.EXE (each a guess: any word pair that looks like one), or None."""
    head = 4 + 1 + 2 + 2 + 2
    if len(data) < head + MSG_STACK + 2 or data[:4] != b"GMSG":
        return None
    code, load, ss, sp = struct.unpack_from("<BHHH", data, 4)
    stack = data[head:head + MSG_STACK]
    size, = struct.unpack_from("<H", data, head + MSG_STACK)
    text = data[head + MSG_STACK + 2:head + MSG_STACK + 2 + size].decode("cp437", "replace")
    text = "\n".join(line.rstrip() for line in text.replace("\r", "").splitlines()).strip()
    lines = [f"The game quit with code {code}. What it last wrote to the screen:",
             text or "(nothing)"]
    places = []
    for at in range(0, MSG_STACK - 3, 2):
        ip, cs = struct.unpack_from("<HH", stack, at)
        if load <= cs < load + DGROUP_SEG and ip >= 5 and not any(f"{cs - load:04X}:{ip:04X})" in p for p in places):
            places.append(f"DSUN {(cs - load) * 16 + ip + EXE_HEADER:X}h (+{at:02X}: {cs - load:04X}:{ip:04X})")
    lines += ["", f"Its stack (SS:SP {ss:04X}:{sp:04X}, load segment {load:04X}), the ways back it seems to hold:"]
    lines += ["  " + p for p in places] or ["  (none)"]
    lines += ["  " + stack[i:i + 32].hex(" ") for i in range(0, MSG_STACK, 32)]
    return "\n".join(lines)


def game_end_note() -> Optional[str]:
    """What GAMEEND.COM saved of the game stopping with an error (its return code, video mode,
    and the screen's text), and DSCLOG's GAMEMSG.BIN (game_message); CUT_OFF if neither and
    GAMEEND.COM didn't note it ending as usual either (GAME_OK); None if it ended as usual."""
    notes = []
    try:
        with open(GAME_END, encoding="cp437", errors="replace") as f:
            notes.append(f.read().rstrip())
    except OSError:
        pass
    try:
        with open(GAME_MESSAGE, "rb") as f:
            message = game_message(f.read())
        if message:
            notes.append(message)
    except OSError:
        pass
    if not notes and STARTED is None and not os.path.exists(GAME_OK):  # (DOSBox's GAMEEND.COM writes it;
        notes.append(CUT_OFF)                                           #   the recompiled program has none)
    return "\n\n".join(notes) or None


# Dark Sun Recompiled's log beside the program, and its lines that come by the thousand (each guest
# return, port and sound block): left out of a crash report, which keeps the rest's last lines
RECOMPILED_LOG = "dsun.log"
RECOMPILED_LOG_NOISE = ("[resume]", "[port]", "[sb]", "(more lines like the last")
RECOMPILED_LOG_LINES = 150


def recompiled_data(program: str) -> str:
    """The folder the recompiled PROGRAM keeps its log and its builds in: the data folder it was started with, which
    it passes on to the Loader (RecompLauncher's, or --data), else its own."""
    return os.environ.get("RECOMPLAUNCHER_DATA") or os.path.dirname(os.path.abspath(program))


def recompiled_log_tail(program: str, since: float) -> Optional[str]:
    """The last lines of PROGRAM's dsun.log, if it was written since SINCE (the run that just
    ended: the next start renames it dsun-previous.log, and two more starts lose it), without its
    noise; None if there is none."""
    path = os.path.join(recompiled_data(program), RECOMPILED_LOG)
    try:
        if os.path.getmtime(path) < since - 1:
            return None
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            start = max(0, f.tell() - 4_000_000)  # (its end is enough: it can grow to tens of MB)
            f.seek(max(0, start - 1))
            before = f.read(1) if start else b""
            data = f.read()
        if before not in (b"", b"\n"):  # (cut inside a line: from its first whole line, so a path's front isn't
            data = data[data.find(b"\n") + 1:] if b"\n" in data else b""  # lost and its rest kept unredacted, #873)
        text = data.decode("utf-8", errors="replace")
    except OSError:
        return None
    kept = [line for line in text.splitlines() if not any(word in line for word in RECOMPILED_LOG_NOISE)]
    return "\n".join(kept[-RECOMPILED_LOG_LINES:]).rstrip() or None


def _text_end(text: str, most: int = 20000) -> str:
    """TEXT's last MOST characters, from its first whole line when that cuts one: a home folder's path cut at its
    front would keep the rest of it where the freeze report's redaction no longer knows it (#873)."""
    if len(text) > most:
        cut = text[-most:]
        text = cut if text[-most - 1] == "\n" else cut[cut.find("\n") + 1:] if "\n" in cut else ""
    return text.rstrip()


# how long a build's progress.json may go unwritten and still be taken as a build running (the builder
# writes it every two seconds; a builder that was closed leaves "running" in it)
BUILD_PROGRESS_FRESH = 20.0


def recompiled_build_line(program: Optional[str], since: float = 0.0, now: Optional[float] = None) -> Optional[str]:
    """What Dark Sun Recompiled's first-start build is doing, for the Loader's status line while the
    game can't be connected to yet (Daaki 2026-12-15: a red "can't find DOSBox guest RAM" all through a
    build looked like a fault); None when no build is running. The builder (darksun-recompiled's
    tools/build_game.py) writes build/<tag>/progress.json in the program's data folder every two seconds."""
    if not program:
        return None
    now = time.time() if now is None else now
    # (the folder escaped: only the tag is a pattern; "Dark Sun [GOG]" is a folder, not a character class)
    root = glob.escape(os.path.join(recompiled_data(program), "build"))
    newest = None
    for path in (os.path.join(root, "*", "progress.json"), os.path.join(root, "previous", "*", "progress.json")):
        for name in glob.glob(path):
            try:
                with open(name, encoding="utf-8") as f:
                    info = json.load(f)
                updated = float(info.get("updated", 0))
            except (OSError, ValueError, TypeError, AttributeError):
                continue  # (being written just then: the next look reads it)
            if updated >= since - 1 and (newest is None or updated > newest[0]):
                newest = (updated, info)
    if newest is None:
        return None
    updated, info = newest
    game = str(info.get("game") or "the game")
    state = info.get("state")
    if state == "failed":
        if now - updated > 600:
            return None
        return f"Dark Sun Recompiled's build of {game} stopped: its window says why."
    if state == "done":
        return f"Dark Sun Recompiled has built {game}; the game is starting." if now - updated < 60 else None
    if now - updated > BUILD_PROGRESS_FRESH:
        return None

    def clock(seconds) -> str:
        seconds = int(max(0, seconds or 0))
        return f"{seconds // 3600}:{seconds // 60 % 60:02}:{seconds % 60:02}" if seconds >= 3600 else f"{seconds // 60}:{seconds % 60:02}"
    bits = [f"{int(info.get('percent', 0))}%"]
    if info.get("step") and info.get("steps"):
        bits.append(f"step {info['step']} of {info['steps']}" + (f" ({info['step_name']})" if info.get("step_name") else ""))
    if info.get("detail"):
        bits.append(str(info["detail"]))
    bits.append(f"{clock(info.get('elapsed'))} so far")
    left = info.get("left")
    if isinstance(left, (int, float)):
        bits.append("under a minute left" if left < 50 else f"about {max(1, round(left / 60))} min left")
    return f"Building {game} for Dark Sun Recompiled (first start only): " + ", ".join(bits) + "."


def dosbox_output(game_dir: str, since: float) -> Dict[str, str]:
    """DOSBox's stdout.txt and stderr.txt (in its folder; only read) written since SINCE; for a
    game in DOSBox-X, what it printed (DBX_LOG, which the Loader keeps); for Dark Sun Recompiled,
    the end of its dsun.log."""
    out: Dict[str, str] = {}
    if STARTED:
        tail = recompiled_log_tail(STARTED, since)
        if tail:
            out[f"log ({RECOMPILED_LOG}), its last lines"] = tail
        return out
    if STARTED_ENGINE == dosboxx.DOSBOX_X and not STARTED:
        try:
            if os.path.getmtime(DBX_LOG) >= since - 1:
                with open(DBX_LOG, encoding="utf-8", errors="replace") as f:
                    out["output (dosbox-x.log)"] = _text_end(f.read())
        except OSError:
            pass
        return out
    folder = find_file(game_dir, "DOSBOX") if game_dir else None
    for name in DOSBOX_OUTPUT if folder else ():
        path = find_file(folder, name)
        try:
            if path and os.path.getmtime(path) >= since:
                with open(path, encoding="utf-8", errors="replace") as f:
                    out[name] = _text_end(f.read())
        except OSError:
            pass
    return out


# the Options tab's box for the attacks of opportunity a walk draws (aoo.Count; until 2026-12-19 under hit_hover)
AOO_COUNT = "aoo_count"
# The Options tab's switches and their defaults (what a key missing from settings.json means)
SWITCH_DEFAULTS = {"monster_info": True, "floating_names": True, "starting_gear": True, "rings": "chosen",
                   "hit_chance": True, "hit_hover": True, AOO_COUNT: True, "night_tint": True, "move_back": True, "quick_save": True, "autosave": True,
                   "cycles": DEFAULT_SPEED, "picture": DEFAULT_PICTURE, midiout.SETTING: midiout.DEFAULT,
                   dosboxx.SETTING: None,  # (none chosen: Dark Sun Recompiled where it is set up, else DOSBox-X when one is found, else GOG's)
                   "combat_log_level": "short", "defiler_scrolls": True, NEW_ITEMS: True,  # (combat_log_level: combatlog.SHORT, the panel's level unless chosen)
                   enemyspells.SETTING: True,  # (the games' own enemies' strongest spells)
                   "sl_interface": True,  # (the sequel drawn with Shattered Lands' screens and icons, ravui)
                   # (Dark Sun Recompiled's section: recompiled_switches_env)
                   WIDE_VIEW_SETTING: True, GLIDE_SETTING: True, ZOOM_SETTING: "", RIM_SETTING: "",
                   FULL_LOG_SETTING: False}


def _switch_keys() -> frozenset:
    from . import game
    return frozenset([key for key, default in SWITCH_DEFAULTS.items() if isinstance(default, bool)]
                     + list(CONTENT) + [NEW_ITEMS, "journal"] + [key for key, _ in game.RULE_SETTINGS]
                     + list(game.OLD_SETTING_NAMES.values()))


# every on-or-off switch with a box (the Options tab's, the new content's, the rule changes' and the Journal
# tab's) and an older name of one: what plain_switches reads alike for all of them
SWITCH_KEYS = _switch_keys()


def plain_switches(settings: dict) -> None:
    """SETTINGS' switches as the Loader writes them, for a file edited by hand: a null is dropped (the
    switch's default, as a missing key), a 0 or 1 is false or true. Each switch had readers that took a
    null or 0 as off (bool) and others as on (on unless false); each switch's own readers agreed, but a 0
    typed to switch off What hurts a monster worked and one for the chance to hit did not."""
    for key in SWITCH_KEYS:
        if key not in settings:
            continue
        value = settings[key]
        if value is None:
            del settings[key]
        elif isinstance(value, int) and not isinstance(value, bool):
            settings[key] = value != 0


def effective_switches(settings: dict) -> Dict[str, object]:
    """Every switch as the Loader uses it: as set, else its default (rule changes and content: on)."""
    from . import game
    out: Dict[str, object] = {key: settings.get(key, default) for key, default in SWITCH_DEFAULTS.items()}
    out.update({key: on for key, on in content(settings).items() if key not in game.ALWAYS_ON})
    out.update({key: game.setting_on(settings, key)
                for key, _ in game.RULE_SETTINGS})  # (as game.rules_from_settings reads them)
    from . import dicelog, rings
    out["rings"] = rings.mode(settings)  # (an older "all" is the chosen enemy's now)
    out["combat_log_level"] = dicelog.combat_log_level(settings)
    out["picture"] = picture(settings)  # (as DOSBox is asked for it: plain where the window has no other)
    out[midiout.SETTING] = midiout.setting(settings)
    out[dosboxx.SETTING] = dosboxx.engine(settings)
    return out


def crash_report(code: int, note: Optional[str], settings: dict, dice: str, dialogue: str,
                 refused: List[str], output: Dict[str, str], started: float, now: float) -> str:
    """The text of a crash report: how DOSBox closed, what the game left on screen, the switches,
    and the end of the dice log and the dialogue."""
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
    lines = [f"Obsidian Edition crash report, {stamp}", "", closed_line(code)]
    if started:
        lines.append(f"The game ran for {round((now - started) / 60)} minutes.")
    if note == CUT_OFF:
        lines += ["", note]
    elif note:
        lines += ["", "The game stopped with an error. On the screen:", note]
    from . import heapcheck
    memory = heapcheck.WATCH.lines()
    if memory:
        lines += [""] + memory
    lines += ["", "Switches (as set on the Options tab, else the default):"]
    lines += [f"  {key}: {value!r}" for key, value in sorted(effective_switches(settings).items())]
    if refused:
        lines += ["", "Writes the Loader refused (a pointer read while the game had it empty):"]
        lines += ["  " + r for r in refused[-50:]]
    for name, text in output.items():
        lines += ["", f"{engine_name()}'s {name}:", text]
    lines += ["", "The dice log's last lines:", _last_lines(dice, 300),
              "", "The dialogue's last lines:", _last_lines(dialogue, 80), ""]
    return "\n".join(lines)


def _last_lines(text: str, count: int) -> str:
    return "\n".join(text.rstrip().splitlines()[-count:]) or "(empty)"


def write_crash_report(text: str, now: float, folder: str = CRASH_DIR, kind: str = "crash") -> str:
    """Save a report as crash-logs/crash-YYYY-MM-DD-HHMMSS.txt (a number after it if there is one
    already; KIND names it: "item" for a lost item's, itemwatch.py); returns its path."""
    os.makedirs(folder, exist_ok=True)
    stem = os.path.join(folder, time.strftime(f"{kind}-%Y-%m-%d-%H%M%S", time.localtime(now)))
    path, n = stem + ".txt", 1
    while os.path.exists(path):  # (two in the same second)
        n += 1
        path = f"{stem}-{n}.txt"
    with open(path, "w", encoding="utf-8", errors="backslashreplace") as f:  # (a folder's name may be no text)
        f.write(text)
    return path


_go_on: Callable[[], bool] = lambda: True  # (the last launch's GO_ON)
_starting = ""  # (... and its game's folder)


def _run(command: List[str], recompiled: bool = False, **how) -> subprocess.Popen:
    """The game's program run, either game, every engine: the only place that does. Cancelled if the start isn't wanted
    any more, asked last of all, with the files, the configuration and COMMAND made: each step before it can take
    seconds (a slow disk, an antivirus), and a window closed in one of them got its game all the same (#1737).
    RECOMPILED: Dark Sun Recompiled, which plays from the folder of the saves' own if there is one."""
    if not _go_on():
        raise Cancelled()
    _may_run(not recompiled)
    kind = subprocess.Popen
    proc = kind.__new__(kind) if isinstance(kind, type) else None
    try:
        if proc is None:
            proc = kind(command, **how)
        else:
            proc.__init__(command, **how)
    except BaseException:
        pid = getattr(proc, "pid", None)
        if pid and proc.returncode is None:  # (begun all the same: the fault was in this process)
            _noted(pid, command[0], recompiled)
        else:
            _not_run()
        raise
    _noted(proc.pid, command[0], recompiled)  # (at once, before anything else can fail; launch() adds what is known later)
    return proc


def _noted(pid: int, program: str, recompiled: bool) -> None:
    base = os.environ.get(ownsaves.SAVES_ENV)
    if recompiled:
        engine = f"{RECOMPILED} {json.dumps(os.path.abspath(base))}" if base else RECOMPILED
    else:
        engine = f"{DOSBOX} {json.dumps(MOUNTS.get(os.path.abspath(_starting), '') if _starting else '')}"
    note_game(pid, program, folder=_starting, engine=engine)
    folderlock.note(pid, program)


def _may_run(game_folder_too: bool) -> None:
    """Every lock this start needs looked at once more (folderlock.ready), then the held ones' files marked just before the
    game's program runs (unsure_lock): from here until they name it, this Loader may be killed or its disk fill up, and
    they still keep others out. LaunchError where one is missing, no longer the folder's (still_there) or can't be marked."""
    look_anew()
    try:
        if _starting:
            folderlock.ready(_starting, game_folder_too)
            if "fd" not in _HELD and _can_change(os.path.dirname(GAME_LOCK)):
                raise LaunchError(moved_line(GAME_LOCK))
        if "fd" in _HELD:
            if not still_there(_HELD["fd"], str(_HELD["path"])):
                raise LaunchError(moved_line(str(_HELD["path"])))
            still_ours(str(_HELD["path"]), _HELD, _write_lock)
            _HELD["unsure"], _HELD["said"] = True, None
            try:
                unsure_lock(_HELD["fd"])
            except OSError as e:
                raise LaunchError(unwritten_lock_line(str(_HELD["path"]), e)) from None
        folderlock.may_run()
    except BaseException:
        _not_run()
        raise


def _not_run() -> None:
    """_may_run's mark taken off again: nothing was started."""
    if _HELD.get("unsure"):
        _HELD["unsure"] = False
        with contextlib.suppress(OSError):  # (left marked: let go, it is emptied)
            _write_lock()
    folderlock.not_run()


def _clear_end_files() -> None:
    """The last game's end files taken away (GAME_END, GAME_MESSAGE, GAME_OK) before a start, either game,
    either engine."""
    for old in (GAME_END, GAME_MESSAGE, GAME_OK):
        try:
            os.remove(old)
        except OSError:
            pass


def _starts_recompiled(game_dir: str, settings: dict) -> bool:
    """Whether this start is Dark Sun Recompiled's: not the sequel's where the program there is has none (_launch_wotr)."""
    from . import ravager
    program = recompiled_now(settings)
    return program is not None and (not ravager.is_wotr_dir(game_dir) or recompiled_has_sequel(program))


def launch(game_dir: str, what: str = "the Loader", build_only: bool = False,
           go_on: Callable[[], bool] = lambda: True) -> Tuple[subprocess.Popen, Optional[str]]:
    """Start the game. Returns DOSBox's process (or the recompiled program's) and, if the dice log
    can't run, why. BUILD_ONLY: the recompiled program only builds the game (a Build both's second
    build), with no question, and doesn't start it. Takes the game's lock first (hold_game, WHAT naming this Loader): GameBusy if
    another has the game; the caller lets it go (release_game) once the game has closed. Raises
    LaunchError if the saved settings can't be read or an unusable game data override can't be
    removed. GO_ON is asked just before the program runs (_run), up to a minute after the start was wanted: False,
    and Cancelled is raised with no game started and the locks let go."""
    global _go_on, _starting
    _go_on = go_on
    game_dir = _starting = os.path.abspath(game_dir)  # (DOSBox runs in its own folder: a relative path would miss)
    try:
        settings = load_settings(strict=True, tries=40)  # (two seconds: held a moment, then read)
    except SettingsUnreadable as e:
        raise LaunchError(f"{e.strerror}, so the game isn't started with the wrong options: start it "
                          "again in a moment.") from None
    global LAST_SETTINGS
    held = holds_game()
    hold_game(what)
    try:
        running = running_game(_HELD.get("path"))  # (one a closed Loader started: its files in use)
        if running:
            raise GameBusy(game_running_line(running) + doubt_line(GAME_LOCK, str(_HELD.get("began") or "")))
        # (DOSBox plays from the game's folder even where the saves have one of their own)
        folderlock.hold(game_dir, what, not _starts_recompiled(game_dir, settings))
        from . import areatest
        RECOVERED[:] = filter(None, [areatest.recover()])  # (before the start reads the saves)
        with contextlib.suppress(OSError):
            if line := areatest.told_of_others(folderlock.PLAYED.get(game_dir, ())):
                RECOVERED.append(f"{line}.")
        if areatest.CURRENT and areatest.pending():  # (another test would keep its saves in the place of those)
            raise LaunchError(f"{' '.join(RECOVERED)} No area test starts until they are back. To go on without them, "
                              f"move {areatest.KEPT} to another place.")
        if areatest.all_back():
            raise LaunchError(" ".join(RECOVERED))
        if areatest.unfinished(folderlock.PLAYED.get(game_dir, ())):  # (what is saved now would go with the test's)
            raise LaunchError(f"{' '.join(RECOVERED)} The game doesn't start until your saves are back. To go on without "
                              f"them, move {areatest.KEPT} to another place.")
        proc, problem = _launch(game_dir, settings, build_only)
        if left_out := ownsaves.not_brought():
            RECOVERED[:] = [*(line for line in RECOVERED if line not in left_out), left_out]
    except BaseException:
        folderlock.release(idle=True)  # (nothing started; a game this Loader started before keeps its own)
        if not held:
            release_game()
        raise
    finally:
        _starting = ""
    args = proc.args if isinstance(proc.args, (list, tuple)) else [proc.args]
    note_game(proc.pid, str(args[0]) if args else "", MEMORY_FILE or "", game_dir)
    folderlock.note(proc.pid, str(args[0]) if args else "")
    LAST_SETTINGS = settings
    global STARTED_DIR
    STARTED_DIR = game_dir
    return proc, problem


# the settings launch() last started the game with, read strictly (the dice log's switches and rules
# for `play`, as the copies were built: never a second read that could find the file held)
LAST_SETTINGS: Optional[dict] = None


RAVAGER_NO_LOG = ("Wake of the Ravager runs with the mod's fixes, rules and in-game additions ported to it "
                  "(the manual's Wake of the Ravager page, RAVAGER.md)")


def _prepare_wotr(game_dir: str, settings: dict) -> None:
    """What every start of Wake of the Ravager does first, whatever runs it (GOG's DOSBox, DOSBox-X or
    Dark Sun Recompiled): the Loader's copies of its program and data in the dos folder (ravager.prepare,
    with Shattered Lands' folder for the new items' pictures), the roster's and the saves' sheets the
    copy's 48h (ravager.widen_files), and a loaded game's sound effect volume full (sfxvolume).
    Raises LaunchError for a copy or a file that can't be made."""
    from . import ravager, ravtransfer
    from . import areanumbers, areas
    areanumbers.fetch(game_dir, DOS_DIR, "wotr")
    with unread() as missed:
        problem = ravager.prepare(game_dir, DOS_DIR, settings, sl_files_dir())
    if problem:
        raise LaunchError(f"Wake of the Ravager's copy couldn't be made: {problem}")
    _leave_out_unread(missed)
    LEFT_OUT.extend(areas.LEFT_OUT)  # (the new areas' layouts that couldn't be built: told, the game starts)
    try:
        saves = ownsaves.bring(game_dir)
        ownsaves.bring_cloud(game_dir, saves)
        ravager.widen_files(saves)
    except OSError as e:
        raise LaunchError(f"Wake of the Ravager's roster or saves couldn't be made the Loader's: {e}")
    bags = ravtransfer.money_bags(game_dir, DOS_DIR, settings.get(NEW_ITEMS, True) is not False)
    RECOVERED.extend(filter(None, [areanumbers.leave(game_dir, DOS_DIR, "wotr"), bags]))
    sfxvolume.set_roster(game_dir, *sfxvolume.ravager_level())


def _start_gog_dosbox(exe: str, settings_conf: str, conf: str, dosbox_dir: str) -> subprocess.Popen:
    """GOG's own DOSBox (either game) started with its settings and then ours. It is a Windows program:
    where it can't run (Linux, macOS), a LaunchError that says what to do instead."""
    try:
        return _run([exe, "-conf", settings_conf, "-conf", conf, "-noconsole"], cwd=dosbox_dir)
    except OSError as e:
        if os.name == "nt":
            raise LaunchError(f"The game's DOSBox couldn't be started ({exe}: {e.strerror or e}).") from None
        raise LaunchError("The DOSBox that comes with the game is a Windows program and can't run here "
                          f"({exe}: {e.strerror or e}). Install DOSBox-X (2025.01.01 or later) and choose its "
                          "program on the Options tab, under DOSBox, or play with Dark Sun Recompiled.") from None


def _launch_wotr(game_dir: str, settings: dict, build_only: bool = False) -> Tuple[subprocess.Popen, Optional[str]]:
    """Wake of the Ravager with the mod: its patched copy and data in the dos folder (dsloader.ravager),
    its helper DSCLOG2 loaded high; in DOSBox-X when it is the engine (dosboxx.engine: chosen, or
    found), else in its own GOG DOSBox with its own GOG config and ours after it.
    What isn't ported yet the caller tells (RAVAGER_NO_LOG); a copy that can't be made raises."""
    global STARTED
    STARTED = None
    del LEFT_OUT[:]  # (Shattered Lands' last start's: not this game's, so not said again after it, 2026-11-26)
    # (the recompiled program as for Shattered Lands: after DOSBox-X chosen, before DOSBox-X found;
    # only one with the sequel's mod built in)
    program = recompiled_now(settings)
    if program is not None and recompiled_has_sequel(program):
        return _launch_wotr_recompiled(game_dir, settings, program, build_only)
    own = ownsaves.folder(game_dir)
    if own:  # (DOSBox would play from the game folder's saves, and the Loader look after these)
        raise LaunchError(f"This Dark Sun Recompiled can't play Wake of the Ravager with the mod, and DOSBox can't use the "
                          f"saves in {own}. Get the newest Dark Sun Recompiled, or start the Loader by itself to play in DOSBox.")
    if dosboxx.engine(settings) == dosboxx.DOSBOX_X:
        return _launch_wotr_dosbox_x(game_dir, settings)
    dosbox_dir = find_file(game_dir, "DOSBOX")
    settings_conf = find_file(game_dir, "dosbox_darksun2.conf") or find_file(
        os.path.join(game_dir, "__support", "app"), "dosbox_darksun2.conf")
    exe = dosbox_dir and find_file(dosbox_dir, "DOSBox.exe")
    if not exe or not settings_conf:
        raise LaunchError(f"{game_dir} does not look like the GOG install of Wake of the Ravager")
    _prepare_wotr(game_dir, settings)
    _clear_end_files()
    conf = write_conf_wotr(game_dir, settings=settings)
    return _start_gog_dosbox(exe, settings_conf, conf, dosbox_dir), None


def _launch_wotr_recompiled(game_dir: str, settings: dict, program: str,
                            build_only: bool = False) -> Tuple[subprocess.Popen, Optional[str]]:
    """Wake of the Ravager with the mod as Dark Sun Recompiled: its copies made and the roster's and
    saves' sheets widened as for DOSBox, then the program started (_start_recompiled)."""
    if not find_file(game_dir, "DSUN.EXE"):
        raise LaunchError(f"{game_dir} does not look like the GOG install of Wake of the Ravager")
    _prepare_wotr(game_dir, settings)
    return _start_recompiled(program, game_dir, settings, build_only)


def _start_recompiled(program: str, game_dir: str, settings: dict, build_only: bool) -> Tuple[subprocess.Popen, None]:
    """Dark Sun Recompiled started on either game, its files made: with the game's folder and the mod's
    dos folder as D: (recompiled_command; the program puts the CD on F:, as the DOSBox autoexec does,
    from game.gog), the Options tab's switches and Build both's offer in its environment."""
    global STARTED
    _clear_end_files()
    from . import bothgames, pagescreen
    env = build_both_env(recompiled_env(settings), program, game_dir, build_only)
    env.update(bothgames.environment(game_dir))
    proc = _run(recompiled_command(program, game_dir, build_only), recompiled=True, cwd=os.path.dirname(os.path.abspath(program)),
                env=pagescreen.environment(widesheet.environment(env)))
    pagescreen.started(proc.pid)
    widesheet.started(proc.pid)
    STARTED = program
    return proc, None


# the memory file of the DOSBox-X game launch() last started (None: not DOSBox-X)
MEMORY_FILE: Optional[str] = None


def _launch_wotr_dosbox_x(game_dir: str, settings: dict) -> Tuple[subprocess.Popen, Optional[str]]:
    """Wake of the Ravager in DOSBox-X: its copies made as for GOG's DOSBox, then DOSBox-X's whole
    configuration (dosboxx.conf_lines with the sequel's autoexec: its CD, game.ins, as F:) and the
    start as for Shattered Lands (_start_dosbox_x). GOG's DOSBOX folder isn't needed."""
    from . import ravager
    wrong = dosboxx.problem(settings)
    if wrong:
        raise LaunchError(wrong)
    if not find_file(game_dir, "DSUN.EXE"):
        raise LaunchError(f"{game_dir} does not look like the GOG install of Wake of the Ravager")
    _prepare_wotr(game_dir, settings)
    os.makedirs(DBX_DIR, exist_ok=True)
    cd = ravager.cd_sheet(game_dir, os.path.join(DBX_DIR, "ravager-cd.cue"))  # (else game.ins as it is)
    sequel = ravager.conf_lines(game_dir, DOS_DIR, cd, umb_plus=UMB_PLUS_COM, game_end=GAME_END_COM)
    sequel = sequel[sequel.index("[autoexec]"):]

    def conf(memory: str) -> str:
        os.makedirs(DBX_DIR, exist_ok=True)
        lines = dosboxx.conf_lines(game_dir, DOS_DIR, memory, settings, True, picture(settings),
                                   sequel=sequel)
        return _write_conf_file(DBX_CONF, lines, "DOSBox-X")
    proc, _ = _start_dosbox_x(settings, conf)
    return proc, None


def _launch_dosbox_x(game_dir: str, settings: dict) -> Tuple[subprocess.Popen, Optional[str]]:
    """The game started in the player's DOSBox-X (dosboxx.py): its configuration written whole,
    its memory file named (an earlier game's taken away first), what it prints kept in DBX_LOG."""
    wrong = dosboxx.problem(settings)
    if wrong:
        raise LaunchError(wrong)
    if not find_file(game_dir, "DSUN.EXE"):
        raise LaunchError(f"{game_dir} has no DSUN.EXE; pick the game's folder")
    problem = prepare_patched_game(game_dir, settings)
    proc, _ = _start_dosbox_x(settings, lambda memory: write_conf(
        game_dir, dice_log=problem is None, settings=settings, memory_file=memory))
    return proc, problem


def _start_dosbox_x(settings: dict, write: Callable[[str], str]) -> Tuple[subprocess.Popen, str]:
    """DOSBox-X started (either game): the last game's end files and memory file taken away, the
    configuration written (WRITE, given the memory file's path, returns the file's), DOSBox-X run in
    DBX_DIR, what it prints kept in DBX_LOG; returns the process and its memory file."""
    global STARTED, STARTED_ENGINE, STARTED_DOSBOX_X, MEMORY_FILE
    program = os.path.abspath(dosboxx.program(settings))  # (problem() said None: it is there)
    _clear_end_files()
    memory = dosboxx.memory_path(HERE, settings)
    if not dosboxx.remove_memory_file(memory):  # (Windows: still open somewhere; DOSBox-X couldn't cut it)
        raise LaunchError(f"The memory file of an earlier game is still in use ({memory}): close the "
                          "DOSBox-X or the Loader that holds it, then start the game again.")
    conf = write(memory)
    try:
        log = open(DBX_LOG, "wb")
    except OSError:
        log = None
    try:
        proc = _run([program] + dosboxx.arguments(conf), cwd=DBX_DIR, stdin=subprocess.DEVNULL,
                    stdout=log or subprocess.DEVNULL, stderr=subprocess.STDOUT)
    except OSError as e:
        raise LaunchError(f"DOSBox-X couldn't be started ({program}: {e.strerror or e}).") from None
    finally:
        if log is not None:
            log.close()  # (DOSBox-X has its own handle on it)
    STARTED, STARTED_ENGINE, STARTED_DOSBOX_X, MEMORY_FILE = None, dosboxx.DOSBOX_X, program, memory
    return proc, memory


def _launch(game_dir: str, settings: dict, build_only: bool = False) -> Tuple[subprocess.Popen, Optional[str]]:
    global STARTED, STARTED_ENGINE, STARTED_DOSBOX_X, MEMORY_FILE
    from . import ravager
    STARTED_ENGINE, STARTED_DOSBOX_X, MEMORY_FILE = dosboxx.GOG, None, None
    if ravager.is_wotr_dir(game_dir):
        return _launch_wotr(game_dir, settings, build_only)
    program = recompiled_now(settings)  # (an engine chosen on the Options tab: before the recompiled program
    if program is None and dosboxx.chosen(settings) == dosboxx.DOSBOX_X:  # found beside the mod, not one named)
        return _launch_dosbox_x(game_dir, settings)
    if program is None and dosboxx.engine(settings) == dosboxx.DOSBOX_X:  # (the default, with one found)
        return _launch_dosbox_x(game_dir, settings)
    if program is not None:
        if not find_file(game_dir, "DSUN.EXE"):
            raise LaunchError(f"{game_dir} has no DSUN.EXE; pick the GOG install folder")
        problem = prepare_patched_game(game_dir, settings)
        if problem:
            raise LaunchError(f"The recompiled program runs the game with the helper, which needs the patched game ({problem}).")
        return _start_recompiled(program, game_dir, settings, build_only)
    STARTED = None
    dosbox_dir = find_file(game_dir, "DOSBOX")
    settings_conf = find_file(game_dir, "dosbox_darksun.conf") or find_file(
        os.path.join(game_dir, "__support", "app"), "dosbox_darksun.conf")
    if not dosbox_dir or not settings_conf:
        raise LaunchError(f"{game_dir} does not look like the GOG install of Shattered Lands")
    if not find_file(game_dir, "DSUN.EXE"):
        raise LaunchError(f"{game_dir} has no DSUN.EXE; pick the GOG install folder")
    problem = prepare_patched_game(game_dir, settings)
    _clear_end_files()
    exe = find_file(dosbox_dir, "DOSBox.exe")
    if exe is None:
        raise LaunchError(f"No DOSBox.exe in {dosbox_dir}")
    conf = write_conf(game_dir, dice_log=problem is None, settings=settings)
    return _start_gog_dosbox(exe, settings_conf, conf, dosbox_dir), problem
