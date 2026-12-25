"""The world map, opened from the game menu: a page over the paused game, to look at only.

Shattered Lands has two sheets, the lands round Draj and the Tablelands; Wake of the Ravager has the second.
What the party has seen is worldmap.py's, the drawing worldmapart.py's; the stone board round it is drawn here.
"""
from . import calendarboard, pagescreen, worldmap, worldmapart

TITLE = "The World Map"
GOLD, BLACK, WELL, LIT, SHADE = calendarboard.GOLD, (19, 18, 34), (24, 24, 41), (166, 166, 190), (36, 36, 57)
LEFT, TOP = 8, (16, 18)  # the picture's corner on the board, 4:3 and wide
DRAJ, TABLELANDS, DONE = "DRAJ", "TABLELANDS", "DONE"
HEADS = {"draj": "THE LANDS OF DRAJ", "tablelands": "THE TABLELANDS", "wake": "THE TABLELANDS"}
SHEETS = {False: ("draj", "tablelands"), True: ("wake",)}


class WorldMap(pagescreen.Pages):
    def __init__(self, folder, wide, sequel, travels):
        self.folder, self.wide, self.travels = folder, wide, travels
        self.sheets = SHEETS[sequel]
        self.count = len(self.sheets)

    def _button_places(self):
        """The buttons' edges, left to right, and the ends of the bar between them."""
        width, height = pagescreen.SIZES[self.wide]
        y = height - 20
        places, left = {}, LEFT + 2
        if self.count > 1:
            for name, size in ((DRAJ, 48), (TABLELANDS, 78)):
                places[name] = (left, y, left + size - 1, y + 15)
                left += size + 6
        places[DONE] = (width - LEFT - 50, y, width - LEFT - 3, y + 15)
        return places, (left, width - LEFT - 57)

    def buttons(self, index):
        places, _ = self._button_places()
        targets = {DRAJ: (0, "Left"), TABLELANDS: (1, "Right"), DONE: (pagescreen.CLOSE, None)}
        return [pagescreen.Button(*rect, *targets[name]) for name, rect in places.items()]

    def page(self, index):
        name, trip = self.sheets[index], self.travels
        rows, font = calendarboard.stone(self.folder, self.wide)
        sheet = calendarboard.Sheet(rows, font)
        visited, here = trip.visited, trip.here
        if name == "tablelands":  # (the party's own lands lie round Draj there, the Grey Isles off the shore)
            here = "isles" if here in worldmap.ISLES else here and "Draj"
            visited = {"Draj"} | ({"isles"} if visited & set(worldmap.ISLES) else set())
        picture = worldmapart.picture(name, self.wide, visited, here, font)
        width, height, top = len(picture[0]), len(picture), TOP[self.wide]
        for y, row in enumerate(picture):
            sheet.rows[top + y][LEFT:LEFT + width] = row
        self._frame(sheet, LEFT - 1, top - 1, LEFT + width, top + height)
        middle, head = len(sheet.rows[0]) // 2, HEADS[name]
        half = len(font.render(head, GOLD, BLACK)[0]) // 2 + 14
        self._well(sheet, middle - half, 2, middle + half, top - 4)
        sheet.text(middle, (top - 8) // 2, head, GOLD, BLACK)
        places, (left, right) = self._button_places()
        for label, rect in places.items():
            sheet.button(*rect, label, *([GOLD] if label != DONE and list(places).index(label) == index else []))
        y = places[DONE][1]
        self._well(sheet, left, y, right, y + 15)
        if trip.words:
            self._place(sheet, (left + right) // 2, y + 5, trip.words)
        return sheet.data()

    @staticmethod
    def _frame(sheet, l, t, r, b):
        for x in range(l, r + 1):
            sheet.rows[t][x] = sheet.rows[b][x] = BLACK
        for y in range(t, b + 1):
            sheet.rows[y][l] = sheet.rows[y][r] = BLACK

    @staticmethod
    def _well(sheet, l, t, r, b):
        """A hollow in the stone, for words."""
        for y in range(t, b + 1):
            sheet.span(l, r, y, WELL)
            sheet.rows[y][l], sheet.rows[y][r] = SHADE, LIT
        sheet.span(l, r, t, SHADE)
        sheet.span(l, r, b, LIT)

    @staticmethod
    def _place(sheet, x, y, words):
        """The party's place, a gem of the marker's colour before it."""
        points, width, _ = worldmapart.block(sheet.font, [words], 10)
        half = width // 2
        for shade, colour in ((1, BLACK), (0, worldmapart.HERE)):
            for u, v in points:
                sheet.rows[y + v + shade][x + 6 - half + u + shade] = colour
        for i in range(-3, 4):
            reach = 3 - abs(i)
            sheet.span(x - half - 5 - reach, x - half - 5 + reach, y + 2 + i, worldmapart.HERE if i <= 0 else worldmapart.MARKER["d"])


def show(log):
    def make(folder, wide):
        sequel = log.game.sequel
        return WorldMap(folder, wide, sequel, worldmap.of_game(folder, log.area(), sequel, log.quicksave.overlay))
    return pagescreen.show(log, TITLE, make)
