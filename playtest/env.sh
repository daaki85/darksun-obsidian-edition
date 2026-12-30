# env.sh: sourced by every playtest shell tool. PT the kit, REPO the repository, WORK the scratch
# folder (screenshots, logs: never committed), GAME the extracted GOG game. Override with
# PLAYTEST_WORK and DS_GAME. The X display the game runs on is :55 (Xvfb).
PT=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$PT/.." && pwd)
WORK=${PLAYTEST_WORK:-/tmp/playtest}; GAME=${DS_GAME:-$WORK/inst}
# PT_TARGET=dosbox (default) or recomp (Dark Sun Recompiled, $DSUN): which program runs the game.
# WINQ finds its window for xdotool; grab320 WINDOW OUT.png takes a 320x240 grab of the game's picture.
# DOSBox's window is that picture. The program draws its own title bar (28 rows) and a 5-pixel grip
# round the picture (runtime/titlebar.h, since 2026-12-19), so start_recomp.sh makes its window
# RECOMP_W x RECOMP_H and the grab cuts the frame off.
TARGET=${PT_TARGET:-dosbox}; DSUN=${DSUN:-/home/user/darksun-recompiled/build/cmake/dsun}
if [ "$TARGET" = recomp ]; then WINQ="--name Recompiled"; else WINQ="--class dosbox"; fi
RECOMP_W=${RECOMP_W:-330}; RECOMP_H=${RECOMP_H:-273}
unframe() { if [ "$TARGET" = recomp ]; then convert png:- -gravity northwest -chop 5x28 -gravity southeast -chop 5x5 +repage png:-; else cat; fi; }
grab320() { timeout 10 import -window "$1" png:- | unframe > "$2"; }
# INSTALL: the owner's private repository of the installers and the walkthrough, checked out beside
# this one (never public: the files are the owner's own copies; setup_game.sh joins them from it)
INSTALL=${PT_INSTALL_FILES:-$REPO/../darksun-installation-files}
# PT_DISPLAY: another display than :55, for a game of its own beside the shared one (start_dosboxx.sh)
export PT REPO WORK GAME TARGET DSUN WINQ INSTALL DISPLAY=${PT_DISPLAY:-:55}; mkdir -p "$WORK"

# Startup scripts run this before replacing the current run's emulator and logger. (The display is up when it
# answers: a socket left in /tmp/.X11-unix by an Xvfb that is gone said yes, and DOSBox then found no display.)
display_up() {
    timeout 3 xdotool getdisplaygeometry >/dev/null 2>&1
}

start_display() {
    display_up && return 0
    setsid Xvfb "$DISPLAY" -screen 0 1024x768x24 >/dev/null 2>&1 </dev/null &
    for try in 1 2 3 4 5; do
        sleep 1
        display_up && return 0
    done
    echo "Cannot open display $DISPLAY" >&2
    return 1
}

stop_game() {
    python3 "$PT/session.py" stop "$WORK/dice.pid" &&
    python3 "$PT/session.py" stop "$WORK/dsun.pid"
}

start_dice() {
    if [ -n "$PT_WIDE_SHEETS" ] && [ "$PT_TARGET" = recomp ]; then  # (the wide sheet's files too: widedice.py)
        python3 "$PT/session.py" start "$WORK/dice.pid" python3 -u "$PT/widedice.py" "$WORK/widesheet" \
            "$(cat "$WORK/dsun.pid")" >"$WORK/dice.txt" 2>&1
    else
        python3 "$PT/session.py" start "$WORK/dice.pid" python3 -u -m dsloader dicelog \
            --pid "$(cat "$WORK/dsun.pid")" >"$WORK/dice.txt" 2>&1
    fi
}
