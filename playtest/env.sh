# env.sh: sourced by every playtest shell tool. PT the kit, REPO the repository, WORK the scratch
# folder (screenshots, logs: never committed), GAME the extracted GOG game. Override with
# PLAYTEST_WORK and DS_GAME. The X display the game runs on is :55 (Xvfb).
PT=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$PT/.." && pwd)
WORK=${PLAYTEST_WORK:-/tmp/playtest}; GAME=${DS_GAME:-$WORK/inst}
# PT_TARGET=dosbox (default) or recomp (Dark Sun Recompiled, $DSUN): which program runs the game.
# WINQ finds its window for xdotool; grab320 WINDOW OUT.png takes a 320x240 grab of it (DOSBox's
# window is that size; the program's is resized to it by start_recomp.sh).
TARGET=${PT_TARGET:-dosbox}; DSUN=${DSUN:-/home/user/darksun-recompiled/build/cmake/dsun}
if [ "$TARGET" = recomp ]; then WINQ="--name Recompiled"; else WINQ="--class dosbox"; fi
# INSTALL: the owner's private repository of the installers and the walkthrough, checked out beside
# this one (never public: the files are the owner's own copies; setup_game.sh joins them from it)
INSTALL=${PT_INSTALL_FILES:-$REPO/../darksun-installation-files}
# PT_DISPLAY: another display than :55, for a game of its own beside the shared one (start_dosboxx.sh)
export PT REPO WORK GAME TARGET DSUN WINQ INSTALL DISPLAY=${PT_DISPLAY:-:55}; mkdir -p "$WORK"

# Startup scripts run this before replacing the current run's emulator and logger. (The display is
# up when its X socket is there: nothing to install, where xdpyinfo is x11-utils, not in the kit's list.)
display_up() {
    n=${DISPLAY#*:}; test -S "/tmp/.X11-unix/X${n%%.*}"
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
