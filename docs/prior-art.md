# Prior art

Other work on Aliens Versus Predator: Extinction, with its licence, whether it is our build (PS2 `SLUS_201.47`, SHA-1
`bab47f7b34fa8192cd53b8baca3efd7c41833aa0`, PCSX2 CRC `64DA78A3`), and what we may take from it.

| project | kind | licence | target build | build match | what we may take |
|---|---|---|---|---|---|
| [AVP-Extinction-Decomp](https://github.com/Adolini1715/AVP-Extinction-Decomp) (read at `d345720`) | decompilation, C++; its README counts 7,994 game functions, checked against the original by replay, not byte-matched | `src/` (the game code): none, by its own notice. `platform/`, `include/`, `tools/`: MIT, except `platform/stb_truetype.h`, `platform/glad/` and `platform/launcher_fonts/`, which have their own | Xbox, USA retail `default.xbe` | another build of the same source: no address is ours; its names come from this PS2 file's symbol table | `src/`: evidence only, in our own words. The MIT folders: with attribution |
| [AVP-Extinction-Port](https://github.com/Adolini1715/AVP-Extinction-Port) (read at `a15d2e7`, v0.1.4) | PC port: static recompilation with the decompiled functions swapped in | its own code, tools and docs: MIT. `xboxrecomp/`: MIT, sp00nz, except `src/apu/apu_*`, `fpconv.h` and `src/nv2a/nv2a_regs.h`, LGPL-2.1 or later from xemu | the same Xbox build | `symbols/xbox_symbols.csv` pairs about 4,000 Xbox functions with PS2 names and addresses; three checked (`0x0018A120`, `0x00189FE0`, `0x0018A0B0`) and right | the MIT data and docs with attribution: `symbols/editables.json` (the level editor's own names for 2,322 fields of 297 classes; Xbox offsets, to be checked against the PS2 classes), `symbols/classes.json`, the TBD format tools |
| [AvP-Extinction-Vita](https://github.com/omgparkingspace/AvP-Extinction-Vita) | PS Vita port built on the two above | none in the repository; source only inside its release | the same Xbox build | no | nothing |
| [PCSX2 patches](https://github.com/PCSX2/pcsx2_patches), `SLUS-20147_64DA78A3.pnach` | widescreen and 60 fps patches | none | ours | yes: `0x0017FC74` in `CMatrix::LookAt` holds the word it replaces, `0x00179110` in `CRendAPI::EndFrame` too | evidence only |
| [AVP2-Reconstructed](https://github.com/lemiur/AVP2-Reconstructed) | decompilation of the PC game Aliens vs. Predator 2 | none | another game and engine | no | nothing |

Searched 2026-10-13 and 2026-12-23 (GitHub repositories and code, the web, decomp.dev). Not found: any decompilation,
symbol map or port of the PS2 build.

## The console's own software

What the game needs beside itself is a PS2 BIOS. Open replacements, read 2026-12-24:

| project | kind | licence | what we may take |
|---|---|---|---|
| [OpenPS2BIOS](https://github.com/TamaribaEmu/OpenPS2BIOS) 0.8 (read at `828f71e`), Tamariba Devs | a whole replacement ROM, EE and IOP, in C, for emulators | MIT | all of it, with its notice; the port runs on it. Its README says it is not clean-room in the strict sense: public documents, PS2SDK and PCSX2 were consulted and a retail BIOS's behaviour was compared. It also says that no Sony firmware is in it and that no code was copied from PS2SDK or PCSX2. That is its authors' statement; we have not audited it |
| [PS2SDK](https://github.com/ps2dev/ps2sdk) | open SDK with replacement kernel parts and IOP modules | AFL 2.0, which does not go with the GPL | evidence for service numbers and names |
| [Play!](https://github.com/jpd002/Play-) | emulator with its own high-level BIOS | BSD 2-clause | possible with its notice; not needed |
| fps2bios, in old PCSX2 trees | an unfinished replacement ROM | GPL | nothing: unfinished, and where its parts come from is not clear |
