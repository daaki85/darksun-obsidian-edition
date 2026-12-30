# stagetalk.py sl|rav SCRIPT FROM TO FACE [REPLY...]: a talk page of a game's own scripts as the hex for startat.py's --run,
# to see it in the talk box from any save, with no person to find: a short line, a click, then the words that the game's
# own GPLDATA.GFF has in SCRIPT from FROM to TO (hex, as dec.py shows them) under portrait FACE, and a menu of the REPLYs.
# A pick ends it. With no REPLY the words stand alone: a click goes on to one more short line and a "Goodbye.".
# Read the words' place and the face (command 54h) with dec.py first.
#
#   python3 startat.py 1 1 1 --run $(python3 stagetalk.py sl 190 0x1084 0x1217 120 "Who took it?" "Goodbye.")
#   python3 startat.py --rav 1 1 1 --run $(python3 stagetalk.py rav 125 0xa49 0xbba 63 "What must we do?" "Goodbye.")
#   (the area and square after it are not used)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import REPO, GAME, WORK
sys.path.insert(0, os.path.join(REPO, 'obsidian-edition'))
from dsloader import gpl

START = 1                                       # (startat.py's scripts: the commands stand past the first byte)
SAY, MENU, FACE = 0x4F, 0x48, 0x54
TITLE, MORE, CLEAR = (('var', 0x86, n) for n in (1, 2, 3))


def command(code, *args):
    return gpl.encode_op((code, list(args)))


def say(what):
    return command(SAY, ('n', 115), what)


def menu(replies, end):
    return command(MENU, {'before': [], 'title': TITLE, 'replies': [
        {'text': ('str', text), 'goto': ('n', end), 'if': ('n', 1), 'before': [], 'after': []} for text in replies]})


def main():
    if len(sys.argv) < 6:
        sys.exit(__doc__ or 'stagetalk.py sl|rav SCRIPT FROM TO FACE [REPLY...]')
    game, script, first, last, face, *replies = sys.argv[1:]
    folder = GAME if game == 'sl' else os.path.join(WORK, 'rav')
    scripts, _ = gpl.load_scripts(open(os.path.join(folder, 'GPLDATA.GFF'), 'rb').read())
    words = scripts[('GPL ', int(script))][int(first, 16):int(last, 16)]
    talk = command(FACE, ('n', int(face))) + say(('str', 'Well met.')) + say(MORE) + say(CLEAR) + words
    if not replies:
        talk, replies = talk + say(MORE) + say(CLEAR) + say(('str', 'Farewell.')), ['Goodbye.']
    end = START + len(talk) + len(menu(replies, 9999))      # (startat.py's exit stands there)
    print((talk + menu(replies, end)).hex())


if __name__ == '__main__':
    main()
