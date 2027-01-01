"""The world map, opened from the game menu: a page over the paused game. A click on a place the party has been to
shows how far it is, and TRAVEL goes there (travel.py).

Shattered Lands has two sheets, the lands round Draj and the Tablelands; Wake of the Ravager has the second.
What the party has seen is worldmap.py's, the drawing worldmapart.py's; the stone board round it is drawn here.
"""
import copy
from typing import NamedTuple, Optional

from . import buttonlook, calendarboard, camp, game, pagescreen, travel, worldmap, worldmapart

TITLE = "The World Map"
GOLD, BLACK, WELL, LIT, SHADE = calendarboard.GOLD, (19, 18, 34), (24, 24, 41), (166, 166, 190), (36, 36, 57)
LEFT, TOP = 8, (16, 18)  # the picture's corner on the board, 4:3 and wide
DRAJ, TABLELANDS, DONE, TRAVEL = "DRAJ", "TABLELANDS", "DONE", "TRAVEL"
TUNNEL = ("Far Sands", "Cliff")  # (open ground too, with only a tunnel to it)
GO = 0x1000  # (the number TRAVEL asks; a place asks its own, in PLACES)
HEADS = {"draj": "THE LANDS OF DRAJ", "tablelands": "THE TABLELANDS", "wake": "THE TABLELANDS"}
SHEETS = {False: ("draj", "tablelands"), True: ("wake",)}
OPEN_GROUND, FIGHT, NO_ROAD = travel.OPEN_GROUND, "Finish the fight first.", "No road you know leads there."
NO_TIME = "less than an hour"
TAPESTRY, SILT = "Only the Alliance's tapestries lead there.", "No road crosses the silt."


class Choice(NamedTuple):
    """The place clicked: the areas on the way there (None: no way), and what the bar says of it."""
    areas: Optional[list]
    words: str
    place: str = ""


class WorldMap(pagescreen.Pages):
    def __init__(self, folder, wide, sequel, travels, go=None, fighting=False, timed=True):
        """GO(areas): start a trip; None for a map to look at only. TIMED: trips take time (the travel_time rule)."""
        self.folder, self.wide, self.sequel, self.travels, self.go = folder, wide, sequel, travels, go
        self.fighting, self.timed, self.choice = fighting, timed, None
        self.sheets = SHEETS[sequel]
        self.count = len(self.sheets)

    def _button_places(self):
        """The buttons' edges, left to right, and the ends of the bar between them."""
        width, height = pagescreen.SIZES[self.wide]
        y = height - 20
        places, left = {}, LEFT + 2
        if self.choice and self.choice.areas:
            places[TRAVEL] = (left, y, left + 55, y + 15)
            left += 62
        if self.count > 1 and (self.wide or not self.choice):  # (no room beside a choice's words in 4:3)
            for name, size in ((DRAJ, 48), (TABLELANDS, 78)):
                places[name] = (left, y, left + size - 1, y + 15)
                left += size + 6
        places[DONE] = (width - LEFT - 50, y, width - LEFT - 3, y + 15)
        return places, (left, width - LEFT - 57)

    def buttons(self, index):
        places, _ = self._button_places()
        targets = {DRAJ: (0, "Left"), TABLELANDS: (1, "Right"), DONE: (pagescreen.CLOSE, None), TRAVEL: (pagescreen.ASK + GO, None)}
        out = [pagescreen.Button(*rect, *targets[name]) for name, rect in places.items()]
        if self.go and self.sheets[index] != "tablelands":
            font, top = calendarboard.stone(self.folder, self.wide)[1], TOP[self.wide]
            for name, (l, t, r, b) in worldmapart.grips(self.sheets[index], self.wide, self.travels.visited, font):
                out.append(pagescreen.Button(l + LEFT, t + top, r + LEFT, b + top, pagescreen.ASK + self._names().index(name), None))
        return out

    def looks(self, button, pixels):
        """A place's name lights up as a button's letters do."""
        number = button.target - pagescreen.ASK
        if not 0 <= number < GO:
            return super().looks(button, pixels)
        chosen = self.choice and self._names()[number] == self.choice.place
        names = pixels.replace(bytes(worldmapart.CHOSEN if chosen else worldmapart.INK), bytes(buttonlook.YELLOW))
        return names, names

    def _names(self):
        return list(worldmap.RAVAGER if self.sequel else worldmap.SL)

    def ask(self, number):
        if number == GO:
            self.go(self.choice.areas)
            return None
        after = copy.copy(self)
        place = self._names()[number]
        choice = None if self.choice and place == self.choice.place else self._way(place)  # (a second click puts it away)
        after.choice = choice and choice._replace(place=place)
        return after

    def _way(self, place):
        """What a click on PLACE brings: the way there, or why there is none; None for where the party is."""
        trip = self.travels
        if place == trip.here:
            return None
        if self.fighting:
            return Choice(None, FIGHT)
        if {place, trip.here} & set(travel.TAPESTRY[self.sequel]):
            return Choice(None, TAPESTRY)
        if not self.sequel and {place, trip.here} & set(worldmap.ISLES):
            return Choice(None, SILT)
        if not any(start == trip.area for start, _ in travel.ROADS[self.sequel]):
            return Choice(None, NO_ROAD if trip.here in TUNNEL else OPEN_GROUND)
        way = travel.route(trip.area, travel.GOALS[self.sequel].get(place, ()), trip.areas, self.sequel, trip.shut)
        if not way:
            return Choice(None, NO_ROAD)
        areas, hours = way
        return Choice(areas, f"{place}: {camp.span(hours * camp.HOUR) if hours else NO_TIME}" if self.timed else place)

    def page(self, index):
        name, trip = self.sheets[index], self.travels
        rows, font = calendarboard.stone(self.folder, self.wide)
        sheet = calendarboard.Sheet(rows, font)
        visited, here = trip.visited, trip.here
        if name == "tablelands":  # (the party's own lands lie round Draj there, the Grey Isles off the shore)
            here = "isles" if here in worldmap.ISLES else here and "Draj"
            visited = {"Draj"} | ({"isles"} if visited & set(worldmap.ISLES) else set())
        picture = worldmapart.picture(name, self.wide, visited, here, font, self.choice and self.choice.place)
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
            sheet.button(*rect, label, *([GOLD] if label in (TRAVEL, (DRAJ, TABLELANDS)[index]) else []))
        y = places[DONE][1]
        self._well(sheet, left, y, right, y + 15)
        if self.choice:
            sheet.text((left + right) // 2, y + 4, self.choice.words, GOLD if self.choice.areas else (206, 206, 231), BLACK)
        elif trip.words:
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
        seen = worldmap.of_game(folder, log.area(), sequel, log.quicksave.overlay, log.game)
        return WorldMap(folder, wide, sequel, seen, log.start_trip, log.game.fight_on(),
                        bool(log.game.rules & game.RULE_TRAVEL))
    return pagescreen.show(log, TITLE, make, key="o")
