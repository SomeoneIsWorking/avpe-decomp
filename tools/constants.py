"""constants.py <out.h> --namespace <ns>: the symbol map as C++ constants.

Writes `inline constexpr std::uint32_t <name> = 0x...u;` for every name in `config/symbols/`, and `<section>_begin` and
`<section>_end` for the sections in `config/images.toml`. The port runs it at build time; the header is never committed,
and is rewritten only when its text changes. `--check` writes nothing.

It refuses a malformed line, a name or an address given twice, an address outside the image, code (`func`, `label`)
outside an executable section, and a label that is not inside a function or on an instruction.
"""

from __future__ import annotations

import argparse
import bisect
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYMBOL = re.compile(r"^([A-Za-z_]\w*) = 0x([0-9A-F]{8});(?: // (.+))?$", re.ASCII)
ATTRIBUTE = re.compile(r"^(?:type:(func|label)|size:(0x[0-9A-F]+))$")


class MapError(Exception):
    pass


@dataclass(frozen=True)
class Symbol:
    name: str
    address: int
    kind: str
    size: int


def read_map(path: Path) -> list[Symbol]:
    symbols = []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not line or line.startswith("//"):
            continue
        match = SYMBOL.match(line)
        attributes = [ATTRIBUTE.match(word) for word in (match.group(3) or "").split()] if match else []
        if not match or None in attributes:
            raise MapError(f"{path.name}:{number}: not a symbol line: {line}")
        kind = next((a.group(1) for a in attributes if a.group(1)), "")
        size = next((int(a.group(2), 16) for a in attributes if a.group(2)), 0)
        symbols.append(Symbol(match.group(1), int(match.group(2), 16), kind, size))
    return symbols


def load_symbols(root: Path = ROOT) -> tuple[list[Symbol], list[dict]]:
    """Every symbol of the map in address order, checked, and the image's sections."""
    sections = tomllib.loads((root / "config/images.toml").read_text())["image"][0]["sections"]
    symbols = sorted(
        (symbol for path in sorted((root / "config/symbols").glob("*.txt")) for symbol in read_map(path)),
        key=lambda symbol: symbol.address,
    )
    functions = [symbol for symbol in symbols if symbol.kind == "func"]
    starts = [function.address for function in functions]
    names: set[str] = set()
    addresses: set[int] = set()
    for symbol in symbols:
        where = f"{symbol.name} 0x{symbol.address:08X}"
        if symbol.name in names or symbol.address in addresses:
            raise MapError(f"{where}: name or address given twice")
        names.add(symbol.name)
        addresses.add(symbol.address)
        section = next((s for s in sections if s["start"] <= symbol.address < s["start"] + s["size"]), None)
        if section is None:
            raise MapError(f"{where}: outside the image")
        if symbol.kind and not section["execute"]:
            raise MapError(f"{where}: code in section {section['name']}")
        if symbol.kind == "label":
            function = functions[bisect.bisect_right(starts, symbol.address) - 1]
            if symbol.address % 4 or not function.address < symbol.address < function.address + function.size:
                raise MapError(f"{where}: not on an instruction inside a function")
    return symbols, sections


def header(namespace: str, symbols: list[Symbol], sections: list[dict]) -> str:
    bounds = [
        (f"{section['name']}_{edge}", section["start"] + offset)
        for section in sections
        for edge, offset in (("begin", 0), ("end", section["size"]))
    ]
    constants = bounds + [(symbol.name, symbol.address) for symbol in symbols]
    if len({name for name, _ in constants}) != len(constants):
        raise MapError("a symbol has the name of a section bound")
    return "\n".join(
        [
            "// Made by avpe-decomp tools/constants.py from its symbol map. Do not edit.",
            "#pragma once",
            "",
            "#include <cstdint>",
            "",
            f"namespace {namespace}",
            "{",
            *(f"inline constexpr std::uint32_t {name} = 0x{address:08X}u;" for name, address in constants),
            f"}} // namespace {namespace}",
            "",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--namespace", default="avpe::symbols")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and args.output is None:
        parser.error("name the header to write, or --check")
    try:
        text = header(args.namespace, *load_symbols())
    except MapError as error:
        print(f"constants.py: {error}", file=sys.stderr)
        return 1
    if args.check:
        print(f"{text.count(' constexpr ')} constants")
    elif not args.output.is_file() or args.output.read_text() != text:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
