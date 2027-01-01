#!/bin/sh
# go.sh CLIP...: run clips fast (or FILM=1 for the film) on display :71
export DISPLAY=:71 XCURSOR_THEME=DMZ-White XCURSOR_SIZE=40; cd /tmp/film; rm -f out/fail.png
[ -n "$FILM" ] || export FAST=1
for c in "$@"; do timeout ${T:-250} /usr/bin/python3.12 tools/clips.py $c || exit 1; done
