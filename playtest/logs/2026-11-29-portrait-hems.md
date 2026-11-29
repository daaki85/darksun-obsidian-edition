# Full-length portrait hems in the inventory

The 21 revised figures were staged in a private copy of Shattered Lands using the roster importer and the pictures from `inventoryart.chunks()`. Each test party started from a disposable copy of the pens-after-arena save with the required figure and classes. Opening the inventory and switching party members displayed the patched pictures at 320 × 240 in DOSBox.

Each check covered the entire portrait panel, including each newly opened strip of parchment. Opaque pixels were compared with the decoded PNG after the screen’s 6:5 vertical scaling, allowing up to four RGB levels per channel for DOS display rounding. Transparent pixels and the surrounding margins were compared exactly with an empty inventory panel from the same save. All 21 panels passed.

The Shattered Lands import changed 21 of the 307 class pictures. In a separate check, the Wake of the Ravager converter produced the same 21 silhouettes from the revised resource using the sequel’s stable colours. The sequel and the character-creation screens were checked through their shared art path only.

[Inventory captures and source PNGs](../../reports/inventory-portrait-hems/README.md)

## Second art pass

The half-giant Psionicist/Ranger was compared with the class painting before either repair. Only 15 pixels differ, all transparent cuts in rows 78 through 83 at the ends of two teal pleats. The silver piping, belt, skin and upper pleats match the original pixel for pixel. The human and half-elf Rangers also match their original class paintings across the head and shoulders. The updated 2× review sheet was checked against all pixels of both images in each pair, including the muls’ feet.

[Three-way cloth comparison](../../reports/inventory-portrait-hems/psionicist-ranger-comparison.png) · [Half-giant inventory screen](../../reports/inventory-portrait-hems/psionicist-ranger-inventory.png)
