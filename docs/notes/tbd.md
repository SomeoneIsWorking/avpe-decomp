# TBD files and level loading

All content is in `TBD/TBF.TBF`, an archive of `.tbd` files. A TBD file is a RIFF set of chunks:
serialised objects, their fixups, and tables of names published to and wanted from other files.

`CTbdFile::LoadCore` (`0x00173FC0`) reads the chunks (`ReadChunk`, `0x00173CB0`, whose per-chunk
callback runs at `0x00173D90`) and then, in this order: `FixupOffsets` (`0x00174200`), `FixupExterns`
(`0x001742C0`), `SetupPublics` (`0x00174480`), `FixupHandles` (`0x001743A0`), `InitTypes`
(`0x001745F0`), which runs each object's initialiser at `0x0017467C`. `Error` (`0x00173770`) reports a
bad file.

`SetupPublics` puts each public `{crc, region:4 | offset:28}` into the symbol table of
`CTbdFixupManager`, `pSymbolTable` (`0x00367350`): `{mask, buckets}`, a bucket `{entries, last index,
capacity}` of 12 bytes, an entry `{value, crc, label}`. `CHashTableElement::Find` (`0x001731A0`) scans
`0..last` inclusive. An object copies what it needs when `InitTypes` creates it, so changing a loaded
string afterwards does nothing until the file is loaded again.

## The archive on the disc

`TBF.TBF` starts with `TBF`; from byte 20 stand `{name crc, file offset}` pairs. A file is `LIST TBD2`, with a `LIST PS2 ` for the
loaded part: `TYPE`, `PUBL`, `EXTN` and `OFFS` are its tables, `DATA` the objects as they are, `DATX` the objects packed (the
unpacked size as a word, then the same BWJ stream as a save's), `TEMX` and `EXTA` the rest. The tutorials are at `0x3DDE0C6`
(basic), `0x3FFEA40` (advanced), `0x4221978` (Alien), `0x4445C16` (Marine) and `0x466B93E` (Predator).

## Shell

`CShell` (singleton `0x003672F0`): `MainLoop` (`0x0016F720`), `ShellLoadLevel` (`0x0016F910`, resumes
from the file load at `0x0016FA4C`), `SetNextLevel` (`0x0016F8E0`), `Quit` (`0x0016F8D0`). `+0x808` holds
the requests: bit 2 is a saved game to load. `MainLoop` is the only caller of `CProfile::LoadGame`; if
that fails it opens the load error menu.
