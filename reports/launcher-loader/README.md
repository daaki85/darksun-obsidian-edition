# Dark Sun Recompiled and Loader design review

[Compare the proofs with the game menus, build prompt and Loader in the three-page PDF](Dark-Sun-UI.pdf).

These generated mockups explore appearance and layout. They use illustrative progress and character data. Keep live values, labels and controls in the applications. Draw original scalable borders and use the Loader's existing sprite sources. Keep the proof images out of runtime packages.

## 1. Recompiled launcher

![Launcher with six keyboard choices grouped by edition and transfer method](launcher.png)

Both games frame their menus with a sun above a violet stone slab against black. Reserve that silhouette for the launcher. Use flame lettering for the heading and a plain bitmap face for actions. Scale the decorative pixels by whole numbers and let labels wrap before clipping.

In [Recompiled](https://github.com/daaki85/darksun-recompiled), start with `runtime/main.c` for the available entries and `runtime/picker.c` for drawing and input. Compute row rectangles once for drawing, pointer hits and Rebuild. Skip empty groups and keep number keys tied to the displayed actions. Keep Launch and the separate Rebuild target when a game is ready.

**Change from the proof:** keep both transfer consequences visible even before hover. A click can act immediately.

- **Obsidian Loader** keeps items, kits and weapon specializations.
- **SSI transfer** carries only original-game items. Mod additions are lost.

Use the footer for secondary details. Mark the Return target with an arrow and outline. Lighten the hovered bevel separately.

## 2. Confirmation and progress

![First build confirmation above a segmented progress meter](build.png)

Reuse the frame with a smaller crest. Preserve the choices supplied by `runtime/build.c` to `picker_ask`. Include Build both only when offered. Keep the explanation that neither game starts beside that choice. Retain Escape and the existing fallback dialogs.

Drive the meter from actual progress. Show the step, file count and percentage, adding an estimate only when available. Keep the edition in view. On failure, allow long explanations to wrap and preserve Show the log when available.

## 3. Obsidian Edition Loader

![Two stacked party summaries beside the dialogue transcript](loader.png)

Compare [View Character](../../obsidian-edition/docs/view-character.png) with the [current Loader](../../obsidian-edition/docs/dialogue.png). In `obsidian-edition/dsloader/`:

- **palette.py and theme.py** — use the existing deep background (#30304D), amber speech (#FFA600), yellow values (#E7EB18) and blue PSP (#86ABFF). Keep the existing focus color and scalable named fonts. Limit texture to borders.
- **viewer.py and partyview.py** — retain both panes, connection details and toolbar controls. Stack summaries when narrow and use columns when space permits. Keep equipment, saving throws and attacks accessible in expanded sheets.
- **Other tabs** — align dice results, retain speaker search and portraits, give spells a visible selection marker and preserve keyboard operation of collapsible Options sections.

## Questions for Claude

1. Can the longest title, Rebuild and both transfer warnings fit at the smallest supported launcher size? Check one-game and mixed Build/Launch states.
2. Can the same geometry keep mouse hover, keyboard selection and the actual Return action unambiguous?
3. With four party members and enlarged text, which fields must remain visible when summaries collapse?

For implementation, review launcher captures first, then build and error states, then the Loader at default and enlarged text sizes. Check contrast against the actual rendered surfaces, run the theme tests and follow the repository's start-up test instructions before pushing Loader changes.
