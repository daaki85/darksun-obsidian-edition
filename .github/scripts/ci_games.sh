#!/bin/sh
# ci_games.sh INSTALL_DIR OUT_DIR: both games for the tests that read them (OUT_DIR/sl, Shattered
# Lands, and OUT_DIR/rav, Wake of the Ravager), unpacked with innoextract from the owner's GOG
# installers in a checkout of the private repository daaki85/darksun-installation-files
# (INSTALL_DIR). The workflow checks that repository out with the INSTALL_FILES_TOKEN secret;
# nothing here downloads a game from a public link, and nothing it unpacks may go into an artifact
# or the log (this repository and its runs are public). Needs innoextract.
set -e
IN=${1:?usage: ci_games.sh INSTALL_DIR OUT_DIR}
OUT=${2:?usage: ci_games.sh INSTALL_DIR OUT_DIR}
DL=$(mktemp -d)
sh "$IN/join.sh" "$DL" >/dev/null
for g in sl rav; do
  mkdir -p "$OUT/$g"
  innoextract -s -d "$OUT/$g" "$DL/$g.exe"
  # GOG's install copies the starting saves out of __support/save; innoextract doesn't
  # (playtest/setup_game.sh).
  for f in "$OUT/$g"/__support/save/*; do [ -f "$f" ] && [ ! -f "$OUT/$g/$(basename "$f")" ] && cp "$f" "$OUT/$g/"; done
done
rm -rf "$DL"
ls "$OUT/sl/DSUN.EXE" "$OUT/sl/GPLDATA.GFF" "$OUT/sl/SEGOBJEX.GFF" "$OUT/sl/RESOURCE.GFF" "$OUT/rav/DSUN.EXE" >/dev/null
echo "both games unpacked"
