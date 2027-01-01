"""The Merchants' Calendar from a press on the combat log's date."""
import struct

from . import calendarboard as board, pagescreen

PREV, TODAY, NEXT, DONE = range(4)


class Calendar(pagescreen.Pages):
    """The year's twelve months, today's first."""
    count = len(board.MONTHS)

    def __init__(self, months):
        self.wide, self.first, self.page = months.wide, months.today, months.page

    def buttons(self, index):
        targets = {PREV: ((index - 1) % self.count, "Left"), TODAY: (self.first, "Home"),
                   NEXT: ((index + 1) % self.count, "Right"), DONE: (pagescreen.CLOSE, None)}
        return [pagescreen.Button(*rect, *targets[i]) for i, rect in enumerate(board.buttons(self.wide))]


def older_packet(pages):
    """TYR1, wide, current month, four button rectangles and twelve RGB pages: for a Recompiled before PAG1."""
    return (b"TYR1" + bytes((pages.wide, pages.first))
            + b"".join(struct.pack("<4H", *r) for r in board.buttons(pages.wide))
            + b"".join(pages.page(i) for i in range(pages.count)))


def show(log):
    def make(folder, wide):
        clock = log.game.game_time()
        return None if clock is None else Calendar(board.Board(folder, wide, clock, log.game.sequel))
    return pagescreen.show(log, "The Merchants' Calendar", make, older_packet, key="c")
