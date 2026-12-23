# RE frontier

The ordered chain of what is known about the game's program, and how. `python <re-harness>/tools/re_frontier.py list`.
Evidence from running the game was taken with the port [avpe](https://github.com/SomeoneIsWorking/avpe); its issues hold
the runs.

## Image

### AVP-01 — Split the executable at its own boundaries
- status: re-verified
- deps:
- evidence: SHA-1 checked by splat and `tools/symtab.py`; 9,923 functions with name and size, no gap between them but padding.
- where: `config/slus_201_47.yaml`, `config/symbols/`, `docs/notes/image.md`
- gap: `.relmain` is not used yet; it would confirm every reference splat pairs by itself.

### AVP-02 — Matching compiler
- status: todo
- deps: AVP-01
- evidence: the `.mwcats` section, the name mangling and `.comment` say Metrowerks CodeWarrior for PS2.
- where:
- gap: compiler version and flags are not identified, so no C can be matched.

## Input

### AVP-10 — Pad, callback registry and dispatch
- status: re-verified
- deps: AVP-01
- evidence: decompiled and observed at `0x001147CC` in the front end and in Marine mission 1.
- where: `docs/notes/input.md`
- gap: none known for the paths the port uses.

### AVP-11 — Pointer, selection, orders and camera
- status: re-partial
- deps: AVP-10
- evidence: decompiled; clicks, box, type and group selection, context order and camera jump run live in Marine mission 1.
- where: `docs/notes/pointer.md`
- gap: Alien and Predator pointers are unseen.

## Menus

### AVP-20 — Menu, item, hotkey and Back contracts
- status: re-verified
- deps: AVP-10
- evidence: decompiled; title, profiles, pause, audio, save and load error menus driven live.
- where: `docs/notes/menus.md`
- gap: none known for those menus.

### AVP-21 — Mission HUD menus
- status: re-partial
- deps: AVP-20, AVP-11
- evidence: Marine unit menu, order menu, grouping and Dropship Uplink observed live.
- where: `docs/notes/menus.md`
- gap: Alien upgrades, Predator skull spending, mission goals during play and the debrief are unseen.

### AVP-22 — Button prompts
- status: re-partial
- deps: AVP-20, AVP-30
- evidence: the five glyph meshes and their placement measured live.
- where: `docs/notes/prompts.md`
- gap: the screen of string `0x7B0E244D` is not identified.

## Rendering

### AVP-30 — Screen layout and the mesh path to VU1
- status: re-verified
- deps: AVP-01
- evidence: decompiled and disassembled; the 8 pixel offset measured on a captured frame.
- where: `docs/notes/rendering.md`
- gap: widescreen and the frame rate lock are not studied.

## Data

### AVP-40 — TBD files, publics and level load order
- status: re-partial
- deps: AVP-01
- evidence: decompiled; the load order observed at each step, a published string replaced live.
- where: `docs/notes/tbd.md`
- gap: most chunk types and object fields.

### AVP-41 — Profile and save format
- status: re-partial
- deps: AVP-01
- evidence: two real saves parsed to their last byte (1,262 objects each).
- where: `docs/notes/saves.md`
- gap: what the fields mean; no save has been written and loaded back.

### AVP-42 — Movies
- status: re-verified
- deps: AVP-01
- evidence: decompiled; the logo movie skipped live twice with clean teardown.
- where: `docs/notes/movies.md`
- gap: none known.

## System

### AVP-50 — BIOS and IOP services the game needs
- status: re-partial
- deps: AVP-01
- evidence: all system call sites listed; 18 numbers observed at run time.
- where: `docs/notes/firmware.md`
- gap: 61 numbers have callers and no observation; the IOP side needs the disc's IRX files.
