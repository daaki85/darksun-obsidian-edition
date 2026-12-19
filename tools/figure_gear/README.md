# Rebuild the figure equipment review

Run from the root of this generator branch with the project's Python dependencies, both game directories, Git and the DejaVu Sans regular and bold fonts in /usr/share/fonts/truetype/dejavu. The reference build used Python 3.12 and Pillow 13.0.0. Use a full clone and fetch the draft branch. The renderer reads the original review artwork from f03ec8256463dd434a3b4760fc4e0b488d9161de with git show. Keep that commit available locally.

```sh
git fetch origin review/figure-gear
export DSUN_SL=/path/to/ds1 DSUN_WOTR=/path/to/ds2
export FIGURE_OUT="$(mktemp -d)"
python3 tools/figure_gear/check_reach.py
python3 tools/figure_gear/generate.py > "$FIGURE_OUT.sha256"
echo "$FIGURE_OUT"
```

The output directory mirrors reports/figure-gear. Without FIGURE_OUT the renderer writes there directly. Run generate.py --check to check existing sheets and print their SHA-256 manifest. Compare two manifests with cmp. To check the published pictures, run sha256sum -c with the manifest path from inside the draft's reports/figure-gear directory.

The 289 image files include old 1× drawings used as source layers and three unchanged reference sheets for 1080 and 1712. The registration table locates the drawings. The renderer uses the mod's Wake figures, the Shattered Lands objects and both games' floor tiles. It writes no game files. The ten Markdown files are edited separately.

The build checks dimensions indirectly through the shared rear frame comparison, GIF sizes, timing and decoded pixels in both short rear loops. The reach check measures new NPC joints against the corresponding arm in guard. Player redraws check against each body's resting arm markers while rendering. Neither check measures the unchanged stock frames. Inspect the pictures at 1× for occlusion, clothing and grip placement before selecting any art.
