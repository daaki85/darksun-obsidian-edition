#!/bin/sh
# ravstart.sh [FOLDER]: Wake of the Ravager in DOSBox (GOG's settings, sound off), from FOLDER (default
# $WORK/rav; $WORK/ravfix for ravfixes.py's copy), to the first scene in Tyr: Shift skips the intro, S
# on the menu is START GAME, then the narrated cinematic (about 60 s, no skip). D: is the CD's data
# track alone (a cue it writes: Linux's DOSBox can't take GOG's game.ins, its music .ogg). Its pid in
# $WORK/rav.pid, its config $WORK/rav.conf. `RAV_UMB=1` runs it as the mod would (EMS off,
# UMBPLUS.COM first). `RAV_LOADER=1` starts it as the Loader does (its 48h sheets: FOLDER's roster and saves widened, NAME.42H backups; `python -m dsloader.ravager narrow FOLDER` before a plain start); `RAV_SKIP=NAME,...` with it leaves parts out for a control (patches, script fixes, object parts: every name and what it changes in RESEARCH-RAVAGER-AUDIT.md, "A control run: RAV_SKIP"); the new items' pictures from $GAME's Shattered Lands, `RAV_SL=` none; `RAV_SETTINGS=1` with it makes the copies with the Loader's saved switches (obsidian-edition/settings.json, as the Loader's own start gives them to ravager.prepare: New spells unticked leaves the new spells out of RESOURC2.GFF; without it every switch is on, whatever the file says). `RAV_CORE=normal` runs DOSBox's normal CPU core; `RAV_CYCLES=N` runs N cycles on the dynamic core, as the Loader's Game speed does (GOG's own: 15000). `RAV_NOEXIT=1` keeps DOSBox up when the game quits; `RAV_PAUSE=1` pauses before DOSBox closes; `RAV_MARK=1` writes ENDED.TXT in the game folder when the game ends; `RAV_STDOUT=1` sends the game's printing to STDOUT.TXT there (a fatal error's message: "Illegal Op (gpl=N)"); `RAV_POKE=OFF=HEX,...` puts bytes at file offsets of the patched program (with RAV_LOADER). `RAV_SOUND=1` keeps DOSBox's sound on (SDL's dummy audio device: the game finds its card, nothing heard); `PT_AUDIO=FILE` keeps it on into FILE (SDL's disk driver, as start.sh's: raw 16-bit stereo, for soundmatch.py). `RAV_CD_MUSIC=1` mounts the CD with its music tracks (GOG's game.ins, its paths made Linux's), so the CD's music plays. `RAV_MENU=1` stops at the
# title menu, START GAME not pressed (ravload.sh loads a save from there): dsloader.ravager's
# copies (DSUNLOG2.EXE, RESOURC2.GFF, GPLDAT2.GFF) in the mod's dos folder, run from E: with the game as C:. Kills nothing: stop an earlier one first. About 90 s.
. "$(dirname "$0")/env.sh"
F=${1:-$WORK/rav}
[ -f "$F/DSUN.EXE" ] || { echo "no $F/DSUN.EXE (setup_ravager.sh)"; exit 1; }
for f in "$F"/__support/save/*; do [ -f "$F/$(basename "$f")" ] || cp "$f" "$F/"; done
printf 'FILE "game.gog" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n' > "$F/data.cue"
# (RAV_CD_MUSIC=1: the CD's music tracks in the cue too, GOG's game.ins with its paths as Linux reads them
#  ("music\TrackNN.ogg" is MUSIC/TrackNN.ogg here), so DOSBox plays the CD's music; with PT_AUDIO it is in the recording)
[ -n "$RAV_CD_MUSIC" ] && tr -d '\r' < "$F/game.ins" | sed 's#"music\\#"MUSIC/#' > "$F/data.cue"
C=$WORK/rav.conf
grep -v "^#" "$F/__support/app/dosbox_darksun2.conf" | sed '/^\[autoexec\]/,$d' |
  sed 's/^output=.*/output=surface/; s/^fullscreen=.*/fullscreen=false/; s/^nosound=.*/nosound=true/' > "$C"
[ -n "$RAV_SOUND$PT_AUDIO" ] && sed -i 's/^nosound=.*/nosound=false/' "$C"   # (sound on, to a dummy audio device: the game's sound driver found as with a card; or, PT_AUDIO named, to that file, as start.sh's)
[ -n "$RAV_UMB" ] && sed -i 's/^ems=true/ems=false/' "$C"
if [ -n "$RAV_LOADER" ]; then   # the Loader's way: its copies (dsloader.ravager) and its autoexec
  sed -i '/^\[dos\]/,$d' "$C"
  python3 - "$F" "$REPO/obsidian-edition/dos" "${RAV_SL-$GAME}" >> "$C" <<'PY' || exit 1
import sys, os
sys.path.insert(0, os.path.join(sys.argv[2], '..'))
from dsloader import areas, gamepatch, ravager, ravglow, ravicons, ravobjects, ravscripts, ravspells, ravtexts, savepages
sl = sys.argv[3] if len(sys.argv) > 3 and os.path.isfile(os.path.join(sys.argv[3], 'SEGOBJEX.GFF')) else None
settings = {}   # (every switch on; RAV_SETTINGS=1: the Loader's saved ones, as launch._prepare_wotr gives prepare)
if os.environ.get('RAV_SETTINGS'):
    from dsloader import launch
    settings = launch.load_settings()
    print('# the copies made with the saved switches; left out by them:', ', '.join(sorted(ravager.skipped(settings))) or 'nothing')
problem = ravager.prepare(sys.argv[1], sys.argv[2], settings, sl)   # (the new items with Shattered Lands' pictures: $GAME's, RAV_SL= none)
if problem: sys.exit('ravager.prepare: ' + problem)
for what in areas.LEFT_OUT: print('left out:', what, file=sys.stderr)   # (a map of the area editor's that can't be built)
ravager.widen_files(sys.argv[1])   # (the roster's and the saves' sheets the copy's 48h, as launch does; .42H backups)
skip = [s for s in os.environ.get('RAV_SKIP', '').split(',') if s]   # (a control run: those fixes left out)
if skip:
    exe = os.path.join(sys.argv[2], ravager.PATCHED_EXE); data = bytearray(open(exe, 'rb').read())
    # (parts of the resources and objects whose patches of the program go with them, as ravager.prepare leaves them out)
    withit = {'light_slot': gamepatch.LANTERN_PATCHES, ravager.PICK_POINTER: {'pp_pointer'}, ravspells.SUNSTROKE_SKIP: ravspells.SUNSTROKE_PATCHES}
    skip += sorted({p for s in set(skip) & set(withit) for p in withit[s]} - set(skip))
    small = {'small_portraits'} & set(skip)   # (the talk portraits at Shattered Lands' size: its patches; the faces in GPLDAT2.GFF, the window and frame in RESOURC2.GFF, kept out of every rewrite below)
    if small:
        skip = [s for s in skip if s != 'small_portraits'] + sorted(ravager.ravportraits.PATCH_NAMES)
    for p in ravager.PATCHES:
        if p.name in skip:
            assert data[p.offset:p.offset + len(p.replacement)] == p.replacement, p.name
            data[p.offset:p.offset + len(p.original)] = p.original; skip.remove(p.name)
    gone = [s for s in skip if s in ravscripts.script_fix_names()]   # (a script fix: GPLDAT2.GFF without it)
    if gone or small:
        ravager.write_scripts(sys.argv[1], os.path.join(sys.argv[2], ravager.SCRIPT_COPY), set(gone) | small)
        skip = [s for s in skip if s not in gone]
    # (the mod's item types, its new items, or the new spells' spellbooks: OBJEX2.GFF without them, the
    # spells themselves kept; all the parts asked for in one write, since each write starts from the
    # game's own file: one at a time, the last put back what the others left out, 2026-11-27's audit)
    in_objects = {'mod_types', 'new_items', 'new_spells', 'item_shine', 'weights', 'spell_arrows', 'melee_range', 'materials', 'object_types', 'figures', 'class_outfits', 'transfer_items', 'light_slot',
                  ravager.RATES_SKIP, ravager.BRACERS_OBJECTS_SKIP, ravager.SWORD_SKIP, ravicons.SKIP, ravglow.SKIP, *(name for name, _ in ravobjects.OBJECT_MENDS)}
    in_resources = {'spell_arrows', 'figures', 'sl_interface', 'spell_immunity_icon', 'light_slot', *ravager.SPELL_FIXES, *ravager.RAV_SPELL_FIXES, ravager.DODGE_FIX, ravager.SLAY_TEXT, ravager.SPELL_GRID,
                    ravager.WEAPON_WINDOW, ravager.KIT_PAGES, ravager.ROLL_BUTTONS, ravager.PICK_BUTTON_ICON, ravager.PICK_POINTER, ravager.MOD_SOUNDS, ravager.INVENTORY_ART, ravtexts.SKIP, ravspells.SUNSTROKE_SKIP, savepages.SKIP}
    in_regions = {'figures', *(name for mends in ravobjects.REGION_MENDS.values() for name, _ in mends)}
    parts = set(skip) & (in_objects | in_resources | in_regions)
    if parts & in_objects:
        ravager.write_objects(sys.argv[1], os.path.join(sys.argv[2], ravager.OBJECTS_COPY), parts & in_objects, sl)
    if parts & in_resources or small:   # (the spells' records, the windows and icons; new_spells is the books alone: the spells stay)
        ravager.write_resources(sys.argv[1], os.path.join(sys.argv[2], ravager.RESOURCE_COPY), parts & in_resources | small, sl)
    if parts & in_regions:   # (the redrawn figures' dining room: no RGN03A2.GFF, the game's own read)
        ravager.write_regions(sys.argv[1], sys.argv[2], parts & in_regions)
    skip = [s for s in skip if s not in parts]
    if skip: sys.exit('RAV_SKIP: no such patch ' + ','.join(skip))
    open(exe, 'wb').write(data); print('# left out:', os.environ['RAV_SKIP'])
for poke in [p for p in os.environ.get('RAV_POKE', '').split(',') if p]:   # (FILEOFFSET=HEX: bytes put in the copy, a test's probe)
    exe = os.path.join(sys.argv[2], ravager.PATCHED_EXE); data = bytearray(open(exe, 'rb').read())
    at, new = poke.split('='); at = int(at, 16); new = bytes.fromhex(new)
    data[at:at + len(new)] = new; open(exe, 'wb').write(data); print('# poked %X: %s' % (at, new.hex()))
print('\n'.join(ravager.conf_lines(sys.argv[1], sys.argv[2], cd=os.path.join(sys.argv[1], 'data.cue'))))
PY
python3 "$PT/startat.py" --prepare --rav >&2   # (startat.py's jump scripts in the copy: read at the game's start)
else
{ echo "[autoexec]"; echo "mount c $F"; echo "imgmount d $F/data.cue -t iso"
  [ -n "$RAV_UMB" ] && { echo "mount e $REPO/obsidian-edition/dos"; echo 'e:\umbplus.com'; }
  echo "c:"; echo "DSUN -W0 -L"; } >> "$C"
fi
[ -n "$RAV_CYCLES" ] && sed -i "s/^cycles=.*/cycles=fixed $RAV_CYCLES/; s/^core=.*/core=dynamic/" "$C"   # (the Loader's speeds: launch.cpu_lines, 20000 or 35000 on the dynamic core; GOG's is 15000)
[ -n "$RAV_CORE" ] && sed -i "s/^core=.*/core=$RAV_CORE/" "$C"   # (DOSBox's CPU core: normal for a control of the dynamic one)
[ -n "$RAV_NOEXIT" ] && sed -i '/^exit$/d' "$C"   # (the game's own exit leaves DOSBox up: its last words on screen)
[ -n "$RAV_PAUSE" ] && sed -i 's/^exit$/echo The game has ended.\npause\nexit/' "$C"   # (the game's exit then a key: its last words on screen, the autoexec unchanged before it)
[ -n "$RAV_MARK" ] && sed -i 's/^exit$/echo ended > c:\\ENDED.TXT\nexit/' "$C"   # (a file when the autoexec goes on past the game: when it ended)
[ -n "$RAV_STDOUT" ] && sed -i 's/^\(.*dsun[a-z0-9]*\.exe -W0 -L\)$/\1 > c:\\STDOUT.TXT/I' "$C"   # (the game's own printing, a fatal error's message among it, to a file)
pgrep -x Xvfb >/dev/null || { setsid nohup Xvfb :55 -screen 0 1024x768x24 >/dev/null 2>&1 & sleep 2; }
if [ -n "$PT_AUDIO" ]; then export SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE="$PT_AUDIO"; else export SDL_AUDIODRIVER=${RAV_SOUND:+dummy}; fi
setsid nohup dosbox -conf "$C" > "$WORK/rav-dosbox.log" 2>&1 &
echo $! > "$WORK/rav.pid"; sleep 6
python3 "$(dirname "$0")/notegame.py" "$WORK/rav.pid" "$F"
W=$(timeout 5 xdotool search --pid "$(cat "$WORK/rav.pid")" | tail -1)
[ -z "$W" ] && { echo "no DOSBox window"; exit 1; }
for t in 1 2; do xdotool keydown --window "$W" Shift_L; sleep 1; xdotool keyup --window "$W" Shift_L; sleep 3; done
[ -n "$RAV_MENU" ] && { import -window "$W" "$WORK/rav-menu.png"; echo "pid $(cat "$WORK/rav.pid"), window $W: at the title menu ($WORK/rav-menu.png)"; exit 0; }
xdotool key --window "$W" s; sleep 80
import -window "$W" "$WORK/rav-tyr.png"; echo "pid $(cat "$WORK/rav.pid"), window $W: $WORK/rav-tyr.png"
