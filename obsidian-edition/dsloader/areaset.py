"""Check every map of a game together, the shipped ones and those staged for later: what one map's own
check can't see. The whole set is built as a start builds it, in a temporary folder.

From obsidian-edition/: python -m dsloader.areaset "C:/Games/Shattered Lands" [--game wotr]
"""
import argparse
import contextlib
import json
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from . import areaart, areacheck, areaquests, areas, areastory

# Flags an encounter keeps for itself: it sets and tests each of them.
ENCOUNTER = ("visit", "appeared", "ready", "repeat_after")


@dataclass(frozen=True)
class Row:
    file: str
    finding: areacheck.Finding

    @property
    def text(self):
        return f"{self.file}  {self.finding.text}" if self.file else self.finding.text


def files(game):
    """{file name: its path}. A staged copy of a shipped map takes its place, as it will when it ships."""
    found = {}
    for folder in (areas.LAYOUTS, *areastory.STAGED):
        found.update({path.name: path for path in areas.layout_files(folder / game)})
    return found


def read(paths):
    """({file name: its layout}, {file name: why it can't be read}) of PATHS, {file name: its path}."""
    layouts, damaged = {}, {}
    for name, path in paths.items():
        try:
            layout = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(layout, dict) or type(layout.get("area")) is not int:
                raise ValueError("it holds no area")
            layouts[name] = layout
        except (OSError, ValueError, RecursionError) as error:
            damaged[name] = str(error)
    return layouts, damaged


def unread(damaged):
    """The rows for maps that `read` couldn't, and one that says what their absence does to the others' findings."""
    rows = [Row(file, areacheck.Finding(f"This file can't be read, so it wasn't checked ({why})")) for file, why in damaged.items()]
    if rows:
        rows.append(Row("", areacheck.Finding("Findings about flags and moves between maps may be wrong until "
                                              + ("that file is" if len(rows) == 1 else "those files are") + " mended")))
    return rows


def walk(value):
    """Every object in a layout's JSON."""
    if isinstance(value, dict):
        yield value
        value = value.values()
    elif not isinstance(value, list):
        return
    for part in value:
        yield from walk(part)


@dataclass(frozen=True)
class Uses:
    """The names a layout's own scripts write and read, and where they send the party."""
    written: dict
    tested: dict
    moves: list


def uses(layout):
    written, tested, moves = {}, {}, []
    story = {k: v for k, v in layout.items() if k not in ("objects", "tiles", "grid", "items", "flags", "counters")}
    parts = [(story.pop("actors", []), "actor"), (story.pop("triggers", []), "trigger"), ([story], None)]
    for rows, kind in parts:
        for i, row in enumerate(rows):
            where = {}
            if kind == "actor":
                where = dict(actor=i, square=(row["at"][0]//16, row["at"][1]//16))
            elif kind == "trigger":
                where = dict(trigger=i, square=tuple(row["rect"][:2]))
            for node in walk(row):
                _node(node, where, written, tested, moves)
    for name in (name for quest in layout.get("quests", []) for name in areaquests.names(quest)):
        tested.setdefault(name, {})
    for encounter in areastory.encounters(layout):
        for name in (encounter[key] for key in ENCOUNTER if key in encounter):
            written.setdefault(name, {})
            tested.setdefault(name, {})
    return Uses(written, tested, moves)


def _node(node, where, written, tested, moves):
    tests = [test for _, test in areastory.conditions({k: node[k] for k in ("if", "unless") if node.get(k)})]
    if "lock" in node:
        tests.append(node["lock"])
    for test in tests:
        name = test if isinstance(test, str) else test["count"][0] if "count" in test else None
        if name:
            tested.setdefault(name, where)
    for key in ("set", "clear"):
        if isinstance(node.get(key), str):
            written.setdefault(node[key], where)
    for key in ("add", "sub", "setcount"):
        if isinstance(node.get(key), list):
            written.setdefault(node[key][0], where)
    if isinstance(node.get("flag"), str):  # (a find's own flag)
        written.setdefault(node["flag"], where)
        tested.setdefault(node["flag"], where)
    if isinstance(node.get("move"), list):
        moves.append((node["move"], where))


def flags(layouts, found):
    """A flag that no map of the set writes, or none reads. One map alone can't tell: another may."""
    written, tested = {}, {}
    for file, layout in layouts.items():
        shared = layout.get("shared", {})
        loader = [layout[key] for key in ("night flag", "starlight flag") if key in layout]
        for names, into in ((found[file].written, written), (found[file].tested, tested)):
            for name, where in names.items():
                into.setdefault((shared.get(name, file), name), (file, where))
        for name in loader:  # (the Loader's clock writes these)
            written.setdefault((shared.get(name, file), name), (file, {}))
            tested.setdefault((shared.get(name, file), name), (file, {}))
    for key in sorted(tested.keys() - written.keys()):
        file, where = tested[key]
        yield Row(file, areacheck.Finding(f"{key[1]} is tested, but no map ever sets it", **where))
    for key in sorted(written.keys() - tested.keys()):
        file, where = written[key]
        yield Row(file, areacheck.Finding(f"{key[1]} is set, but no map ever tests it", **where))


def abroad(layouts, file):
    """The flags and counters of FILE's own that another map of LAYOUTS sets or tests."""
    found = set()
    for other, layout in layouts.items():
        if theirs := {name for name, owner in layout.get("shared", {}).items() if owner == file and other != file}:
            used = uses(layout)
            found |= theirs & (used.written.keys() | used.tested.keys())
    return found


def needed(file, layouts):
    """Every map FILE can't be built without, through the maps it requires."""
    todo, seen = [file], set()
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            layout = layouts.get(name, {})
            ends = {door["from"] for door in areas.doors(layout)}
            todo.extend(layout.get("requires", []))
            todo.extend(other for other, data in layouts.items() if data["area"] in ends & areas.FREE[data["game"]])
    return seen


def moves(stock, layouts, found, grids):
    """A move onto blocked ground, to a map that isn't there, or to one that may be left out."""
    owners = {layout["area"]: file for file, layout in layouts.items()}
    for file, layout in layouts.items():
        for (area, x, y), where in found[file].moves:
            def row(text):
                return Row(file, areacheck.Finding(f"Move to {area}: {x}, {y}  {text}", **where))
            if area not in grids:
                if area in areas.FREE[stock.game] or stock.filename(area) not in stock.files:
                    yield row("No map has this area number")
                    continue
                grids[area] = stock.region(area)["GMAP", area]
            if not areacheck.walkable(grids[area], x, y):
                yield row("The party arrives on blocked ground")
            owner = owners.get(area)
            if not owner or owner == file:
                continue
            if owner not in needed(file, layouts):
                yield row(f"Add {owner} to the maps this one requires")
            if [x, y] not in layouts[owner].get("arrivals", []):
                yield row(f"Add this square to the arrivals of {owner}")


@contextlib.contextmanager
def _set_of(layouts, game):
    """A folder holding LAYOUTS alone in place of the shipped ones, for a build."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp, "areas")
        (folder / game).mkdir(parents=True)
        for file, layout in layouts.items():
            (folder / game / file).write_text(json.dumps(layout), encoding="utf-8")
        shipped, areas.LAYOUTS = areas.LAYOUTS, folder
        try:
            yield Path(tmp)
        finally:
            areas.LAYOUTS = shipped


def build(stock, layouts):
    """What a start would leave out with all the maps in, and the saved numbers the set takes."""
    from . import icons, kalzith, ravager
    rav = stock.game == "wotr"
    left_out = list(areas.LEFT_OUT)
    try:
        with _set_of(layouts, stock.game) as tmp:
            dos = tmp / "dos"
            dos.mkdir()
            copies = {"GPLDATA.GFF": ravager.SCRIPT_COPY, "OBJEX.GFF": ravager.OBJECTS_COPY} if rav else {
                "GPLDATA.GFF": kalzith.SCRIPTS_FILE, "SEGOBJEX.GFF": icons.OBJECTS_FILE,
                "RESOURCE.GFF": icons.RESOURCE_FILE}  # (the maps' songs go in it)
            for source, copy in copies.items():
                shutil.copyfile(stock.files[source], dos / copy)
            areas.install(stock.folder, dos, stock.game, stock.other_folder)
            return [reason[0].upper() + reason[1:] for reason in areas.LEFT_OUT]
    finally:
        areas.LEFT_OUT[:] = left_out


def words(stock, layouts):
    taken = set()
    for layout in layouts.values():
        for table in ("flags", "counters"):
            values = layout.get(table)
            for name, value in values.items() if isinstance(values, dict) else ():
                try:
                    taken.update(areastory.spans(value, name))
                except ValueError:
                    pass  # (check() tells of it)
    pool = areastory.places(stock)
    return len(taken & set(pool)), len(pool)


def check(stock, layouts, progress=lambda file: None):
    """Every row found in LAYOUTS, {file name: layout}."""
    rows, grids, found = [], {}, {}
    progress("the whole set")
    rows += [Row("", areacheck.Finding(f"The game would start without {reason[0].lower()}{reason[1:]}"))
             for reason in build(stock, layouts)]
    with _set_of(layouts, stock.game):  # (a door leads to another map of the set, not to its file as it was saved)
        for file, layout in layouts.items():
            progress(file)
            try:
                region, _ = stock.build(layout, borrowed=areaart.Imports(stock))
                grids[layout["area"]] = region["GMAP", layout["area"]]
                # (which flags no map sets or tests is told once, for the whole set, by flags())
                named = {name for table in ("flags", "counters") for name in layout.get(table, {})}
                rows += [Row(file, finding) for finding in
                         areacheck.check(stock, areas.entered(layout, layouts.values()), region, named)]
                found[file] = uses(layout)
            except areas.ERRORS as error:
                rows.append(Row(file, areacheck.Finding(f"Cannot check this map  {error}")))
    whole = {file: layouts[file] for file in found}
    rows += flags(whole, found)
    rows += moves(stock, whole, found, grids)
    return list(dict.fromkeys(rows))  # (two scripts of one trigger can make the same move)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="the game's folder")
    parser.add_argument("--game", choices=("sl", "wotr"), default="sl")
    parser.add_argument("--other", help="the other game's folder, for borrowed pictures")
    args = parser.parse_args(argv)
    stock = areas.Stock(args.folder, args.game, args.other)
    layouts, damaged = read(files(args.game))
    rows = unread(damaged) + check(stock, layouts, lambda file: print(f"Checking {file}", file=sys.stderr))
    for row in rows:
        print(row.text)
    used, total = words(stock, layouts)
    print(f"{len(layouts)} maps, {len(rows)} findings, {total - used} of {total} saved numbers free")
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
