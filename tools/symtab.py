"""symtab.py <SLUS_201.47> [--write]: the symbol map, from the names the retail ELF still carries.

The ELF was shipped with its symbol table, so `config/symbols/slus_201_47.txt` is made from the player's own file:
every function and object with a real name, in splat `symbol_addrs` format. Without `--write` it checks that the
tracked map is what the file gives and exits 1 when it is not; either way the file must be the pinned build.

- Names are the compiler's (Metrowerks CodeWarrior mangling: `Method__5ClassFArgs`), with every character a C name
  cannot hold turned into `_`.
- A name that stands at several addresses (file-static data, inline copies) gets its address as a suffix at each.
- Where one address has several names, the first wins: function, object, assembler label; then global, then weak, then local, then by name.
- The linker's sizes and the marks it puts inside objects are left out.
- Compiler-made literal names (`@123`) are left out; they carry no information.

Names of our own, for addresses the table does not name, follow the `Names of our own` line at the end of the map and are
kept. Each must be in the image, at an address of its own, and a `type:label` on an instruction inside a function.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import struct
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN_SECTION = 4
NOTYPE, OBJECT, FUNC = 0, 1, 2
GLOBAL = 1
LITERAL = re.compile(r"^@\d+$")
OURS = "// Names of our own. tools/symtab.py keeps what follows."
OUR_NAME = re.compile(r"^[A-Za-z_]\w* = 0x([0-9A-F]{8});( // type:label)?$", re.ASCII)
BINDING_ORDER = {1: 0, 13: 1, 2: 2, 0: 3}  # global, Metrowerks' own, weak, local


def section_headers(elf: bytes) -> list[tuple[int, ...]]:
    offset = struct.unpack_from("<I", elf, 0x20)[0]
    count = struct.unpack_from("<H", elf, 0x30)[0]
    return [struct.unpack_from("<10I", elf, offset + 40 * index) for index in range(count)]


def read_symbols(elf: bytes) -> list[tuple[int, int, int, int, str]]:
    """(address, size, type, binding, name) for every function, object and assembler global of the loaded section."""
    sections = section_headers(elf)
    table = next(section for section in sections if section[1] == 2)
    names = sections[table[6]]
    symbols = []
    for offset in range(table[4], table[4] + table[5], 16):
        name_at, address, size, info, _, section = struct.unpack_from("<IIIBBH", elf, offset)
        kind, binding = info & 15, info >> 4
        if section != MAIN_SECTION or kind not in (OBJECT, FUNC) and (kind, binding) != (NOTYPE, GLOBAL):
            continue
        start = names[4] + name_at
        name = elf[start : elf.index(b"\0", start)].decode("ascii")
        if name and not LITERAL.match(name):
            symbols.append((address, size, kind, binding, name))
    return symbols


def c_name(name: str) -> str:
    name = re.sub(r"\W", "_", name, flags=re.ASCII)
    return f"_{name}" if name[0].isdigit() else name


def is_address(symbol: tuple[int, int, int, int, str], symbols: list, sections: list[dict]) -> bool:
    """An assembler global that is a place in the image, not one of the linker's sizes or a mark inside an object."""
    address, _, kind, _, _ = symbol
    if not any(section["start"] <= address < section["start"] + section["size"] for section in sections):
        return False
    return kind != NOTYPE or not any(s[2] != NOTYPE and s[0] < address < s[0] + s[1] for s in symbols)


def symbol_map(elf: bytes, sections: list[dict]) -> str:
    symbols = read_symbols(elf)
    symbols = [symbol for symbol in symbols if is_address(symbol, symbols, sections)]
    chosen: dict[int, tuple[int, int, int, int, str]] = {}
    for symbol in sorted(symbols, key=lambda s: (s[0], -s[2], BINDING_ORDER.get(s[3], 9), s[4])):
        chosen.setdefault(symbol[0], symbol)
    uses = Counter(c_name(symbol[4]) for symbol in chosen.values())
    lines = [
        '// Made by tools/symtab.py from the symbol table of SLUS_201.47, down to "Names of our own".',
    ]
    for address, size, kind, _, name in sorted(chosen.values()):
        name = c_name(name)
        if uses[name] > 1:
            name = f"{name}_{address:08X}"
        attributes = (["type:func"] if kind == FUNC else []) + ([f"size:0x{size:X}"] if size else [])
        lines.append(f"{name} = 0x{address:08X};" + (f" // {' '.join(attributes)}" if attributes else ""))
    return "\n".join(lines) + "\n"


def check_ours(ours: str, elf: bytes, sections: list[dict]) -> None:
    symbols = read_symbols(elf)
    named = {symbol[0] for symbol in symbols}
    for line in ours.splitlines():
        if not line or line.startswith("//"):
            continue
        match = OUR_NAME.match(line)
        if not match:
            raise ValueError(f"not a name of ours: {line}")
        address = int(match.group(1), 16)
        if address in named or not any(s["start"] <= address < s["start"] + s["size"] for s in sections):
            raise ValueError(f"already named by the file, or outside the image: {line}")
        inside = any(kind == FUNC and start < address < start + size for start, size, kind, _, _ in symbols)
        if match.group(2) and (address % 4 or not inside):
            raise ValueError(f"not on an instruction inside a function: {line}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("elf", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    image = tomllib.loads((ROOT / "config/images.toml").read_text())["image"][0]
    elf = args.elf.read_bytes()
    if hashlib.sha1(elf).hexdigest() != image["sha1"]:
        print(f"{args.elf}: not the pinned {image['file']} (SHA-1 {image['sha1']})", file=sys.stderr)
        return 1
    path = ROOT / image["symbols"]
    _, mark, ours = path.read_text().partition(OURS)
    if not mark:
        print(f"{path}: no line `{OURS}`", file=sys.stderr)
        return 1
    try:
        check_ours(ours, elf, image["sections"])
    except ValueError as error:
        print(f"{path}: {error}", file=sys.stderr)
        return 1
    text = symbol_map(elf, image["sections"]) + "\n" + mark + ours
    if args.write:
        path.write_text(text)
    elif path.read_text() != text:
        print(f"{path}: differs from the file's symbol table; run with --write", file=sys.stderr)
        return 1
    print(f"{path.name}: {text.count(' = ')} names, {text.count('type:func')} functions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
