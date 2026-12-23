# The executable

`SLUS_201.47` (USA, NTSC, `VER = 1.00`): an ELF for the R5900 that loads as one segment at
`0x00100000` (file offset `0x80`), entry `0x00100008`, `$gp` `0x0036CB70`, end of image
`0x00366D00`, end of BSS `0x003DDD80`. Built with Metrowerks CodeWarrior for PS2; names use its
mangling (`Input_PressMouse1__11GAvPPointerFP10CInputData`). `G*` classes are the game, `C*` the
engine.

It was shipped with `.symtab` and `.strtab`, with `.relmain` (relocations against that table) and
with `.mwcats` (the linker's list of functions). Every one of its 9,923 functions has a name, an
address and a size, and nothing but alignment padding lies between them. Local data names
(`sides$549`) keep their compiler number; string and float literals are only `@<number>`.

| part | from | what |
|---|---|---|
| `text` | `0x00100000` | game code, then the Sony SDK; `0x002BC6C0` on are the kernel patches |
| `vu` | `0x002CEB00` | `SpriteMeshDMA` and the other VU1 programs in their DMA chains |
| `data` | `0x002D18D0` | initialised data and constants |
| `sinit` | `0x0031AE80` | the static initialiser of each C++ file (`__sinit_<file>.cpp`), 156 of them |
| `data2` | `0x0032FA70` | the initialiser table, vtables (`__vt__<class>`), small data, exception tables |
| `bss` | `0x00366D00` | zeroed data; singletons are `pThe__<class>` |

The 156 `__sinit_` names are Zono's own file names. A Ghidra import needs the EmotionEngine
extension and the language `r5900:LE:32:default`: plain MIPS garbles the MMI code.

## Objects and names

- Every `GObject` has its name at `+0x1C` as a CRC. Objects refer to each other through handles
  resolved in `GObject::TheHandleArray` (`0x00371020`).
- `CCRC32::GetCRC` (`0x0010C4E0`, table `0x002D1E40`) is the reflected CRC-32 with polynomial
  `0xEDB88320` and initial value `0xFFFFFFFF`, without the final inversion:
  `crc32(name) ^ 0xFFFFFFFF`. The empty name is `0xFFFFFFFF`. Ghidra's decompiler drops the loop
  body; read the disassembly.
- `theClassTypeDatabase_870` (`0x003B10B0`) lists the registered classes: 831 of 832 entries used.
  `GObject::Create` (`0x00127E90`) looks a class up and calls its factory at `0x00127EC0`.
- `MessageTypeDatabase` (`0x003B10C0`) has 256 slots of creator, size and name pointer, indexed by
  the low byte of the message type; 92 are used. Type `0x67` has size `0xFFFFFFFF`: its size is the
  16-bit word at `+0x0C` of the message.
