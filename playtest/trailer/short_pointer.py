"""The pointer led smoothly over a filmed page, and its way kept beside the clip (short_pointer.py NAME SECONDS X,Y ...).
Opens the world map from the game's menu, passes over each X,Y of the 1920x1080 picture, clicks the last one and then Travel.
The page shows the desktop's own pointer, which the screen grab leaves out: NAME.json has (second, x, y) for the composer to draw it."""
import json
import subprocess
import sys
import threading
import time

RAW = '/tmp/trailer/raw/'
XDOTOOL = subprocess.Popen(['xdotool', '-'], stdin=subprocess.PIPE, text=True)
place = [1100, 760]


def key(name):
    subprocess.run(['xdotool', 'key', name])


def glide(x, y, seconds):
    """To (X, Y) of the picture, eased, 60 steps a second."""
    steps, (x0, y0) = max(2, int(seconds * 60)), place
    for i in range(1, steps + 1):
        u = i / steps
        u = u * u * (3 - 2 * u)
        place[:] = [int(x0 + (x - x0) * u), int(y0 + (y - y0) * u)]
        XDOTOOL.stdin.write(f'mousemove {place[0] + 5} {place[1] + 28}\n')
        XDOTOOL.stdin.flush()
        time.sleep(seconds / steps)


def press():
    subprocess.run(['xdotool', 'mousedown', '1'])
    time.sleep(.15)
    subprocess.run(['xdotool', 'mouseup', '1'])


def record(name, seconds):
    film = subprocess.Popen(f'ffmpeg -loglevel error -y -t {seconds} -f x11grab -draw_mouse 0 -framerate 60 -video_size 1920x1080 '
                            f'-i :55+5,28 -c:v libx264rgb -qp 0 -preset ultrafast {RAW}{name}.mkv', shell=True, stdin=subprocess.DEVNULL)
    time.sleep(.5)
    start, way = time.time() - .35, []  # (ffmpeg's first picture comes about .15 s after its start)

    def keep():
        while film.poll() is None:
            way.append((round(time.time() - start, 3), *place))
            time.sleep(1 / 60)
        with open(f'{RAW}{name}.json', 'w') as out:
            json.dump(way, out)
    threading.Thread(target=keep).start()
    return film


if __name__ == '__main__':
    name, seconds, *stops = sys.argv[1:]
    glide(1101, 760, .1)
    film = record(name, seconds)
    key('Escape')
    time.sleep(.9)
    glide(950, 672, .4)  # (the menu's World map)
    press()
    time.sleep(1.3)
    for stop in stops:
        glide(*map(int, stop.split(',')), .45)
        time.sleep(.3)
    press()
    time.sleep(.9)
    glide(72, 1032, .5)  # (Travel)
    time.sleep(.2)
    press()
    time.sleep(.4)
    glide(110, 1000, .2)
    film.wait()
