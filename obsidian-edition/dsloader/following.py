"""Following a game that runs, the steps every way of it takes: the Loader's window (viewer.py), the start with no
window (`play`) and the `dicelog` command (__main__.py). Each keeps its own loop, and says things its own way; what
has to be the same in all three is here, once.

The dice log's life: made for the game whose helper is loaded (log_for), given the saved settings (prepare),
attached (try_attach), let go when the game starts again (restarted). Beside it, the saves copied under their names
(NamedSaves), and how the game ended (ending, save_crash_report)."""

import os
import time
from typing import Callable, Iterable, List, Optional, Tuple

from . import gamereports, launch, namedsaves, ownsaves, ravager, ravlog
from .dicelog import DiceLogError

SAVES_EVERY = 3.0  # seconds between looks at the game's saves

BUILD_OTHER, BUILT, CLOSED, CRASHED = "build other", "built", "closed", "crashed"  # (ending)


def other_games(guest, log) -> bool:
    """LOG was made for the other game than the one whose helper GUEST has loaded (no helper there yet: False)."""
    loaded = ravlog.running(guest)
    return loaded is not None and loaded != isinstance(log, ravlog.RavDiceLog)


def log_for(guest, log, make: Callable[[], object]):
    """The dice log to attach: LOG, or one from MAKE if there is none or it is the other game's (closed first)."""
    if log is not None and other_games(guest, log):
        log.close()
        log = None
    return make() if log is None else log


def prepare(log, settings: dict, picked_known: bool = True) -> None:
    """A new dice log given the saved SETTINGS (PICKED_KNOWN: DiceLog.use_settings) and the speakers' names, and its
    thread for the character screen started."""
    log.use_settings(settings, picked_known=picked_known)
    log.speaker_names = launch.speaker_names()
    log.learned_speakers = launch.learned_speakers()
    log.answer_stats_in_background()


def try_attach(log) -> Tuple[bool, str]:
    """One try at attaching LOG: whether it is, and what it says (why not, if it isn't)."""
    try:
        return True, log.attach()
    except DiceLogError as e:
        return False, str(e)


def restarted(log, before: Callable[[], None] = lambda: None) -> bool:
    """The game LOG follows has started again: it lets go of it, to be attached afresh. BEFORE runs while it still
    has its last readings (detach forgets them)."""
    if log.still_patched():
        return False
    before()
    log.detach()
    return True


class NamedSaves:
    """The game's saves copied under their names (namedsaves.sync) every SAVES_EVERY seconds."""

    def __init__(self) -> None:
        self.due = 0.0
        self.failed: List[str] = []  # (the last look's)
        self.told: List[str] = []

    def look(self, sl_dir: Callable[[], Optional[str]], wotr_dir: Callable[[], Optional[str]],
             now: Optional[float] = None) -> Tuple[List[str], str]:
        """If a look is due, the new saves of the games in the folders SL_DIR and WOTR_DIR give copied (either may
        give None). The copies made, and a line to tell when one fails at two looks in a row (not one that another
        program held for a moment), said once."""
        now = time.monotonic() if now is None else now
        if now < self.due:
            return [], ""
        self.due = now + SAVES_EVERY
        made, failed = self.copy(sl_dir(), wotr_dir())
        lasting = [line for line in failed if line in self.failed]
        new = bool(lasting) and lasting != self.told
        self.failed, self.told = failed, lasting
        return made, not_copied(lasting) if new else ""

    @staticmethod
    def copy(sl_dir: Optional[str], wotr_dir: Optional[str],
             overlay: Optional[bool] = None) -> Tuple[List[str], List[str]]:
        """One look: the copies made, and each save that couldn't be copied, with why. OVERLAY: launch.saves_overlay's
        answer, asked now if it isn't given."""
        made: List[str] = []
        failed: List[str] = []
        if sl_dir and os.path.isdir(sl_dir) and not ravager.is_wotr_dir(sl_dir):
            try:
                made += namedsaves.sync(sl_dir, namedsaves.NAMED, failed=failed,
                                        overlay=launch.saves_overlay() if overlay is None else overlay)
            except OSError as e:  # (which program plays can't be told)
                failed.append(str(e))
        if wotr_dir:
            made += namedsaves.sync(wotr_dir, namedsaves.NAMED_WOTR, True, failed=failed)
        return made, failed


def last_look(sl_dir: Optional[str], wotr_dir: Optional[str], release: Callable[[], None]) -> Tuple[List[str], List[str]]:
    """NamedSaves.copy for a game that has closed, with a save made just before it copied too: ownsaves.finished takes
    one only at a second look, SETTLED seconds after the first. The game's lock is let go (RELEASE) before that wait,
    so one started again at once isn't refused; where its saves are is asked first, as the lock tells it."""
    made, failed = NamedSaves.copy(sl_dir, wotr_dir)
    try:
        overlay = launch.saves_overlay()
    except OSError:
        return made, failed  # (which program played can't be told: FAILED says so)
    release()
    time.sleep(ownsaves.SETTLED)
    more, failed = NamedSaves.copy(sl_dir, wotr_dir, overlay)
    return made + more, failed


def not_copied(failed: List[str]) -> str:
    """The line for the saves that couldn't be copied to Named saves (FAILED: each, and why)."""
    return "Not copied to Named saves: " + "; ".join(failed)


def ending(code: int, note: Optional[str], building: bool = False) -> str:
    """How a game this Loader started ended, by its exit CODE and the game's own NOTE of an error
    (gamereports.game_end_note). BUILDING: it was started only to be built."""
    if code == launch.BUILD_OTHER_EXIT and launch.STARTED and not building:
        return BUILD_OTHER  # (Build both, in Dark Sun Recompiled's build question)
    if building and code == 0:
        return BUILT
    return CRASHED if code != 0 or note else CLOSED


def save_crash_report(code: int, note: Optional[str], settings: dict, lines: Iterable[str], dialogue: str,
                      refused: list, game_dir: str, started: float) -> str:
    """What is known of a crash saved in crash-logs: the report's path. OSError if it can't be."""
    now = time.time()
    return gamereports.write_crash_report(gamereports.crash_report(
        code, note, settings, "\n".join(lines) + "\n", dialogue, refused, gamereports.dosbox_output(game_dir, started),
        started, now), now)
