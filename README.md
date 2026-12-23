# Aliens Versus Predator: Extinction decomp

Reverse engineering of **Aliens Versus Predator: Extinction** for the PlayStation 2 (USA, `SLUS-20147`), set up with
[splat](https://github.com/ethteck/splat). It holds the split configuration of the game's one executable, a symbol map
that names every function, and notes on how the game works. No C is matched yet.

The PC port [avpe](https://github.com/SomeoneIsWorking/avpe) consumes this repository as a submodule and reads its guest
addresses from the symbol map.

## Bring your own disc

No game bytes are ever committed here: not the executable, not the split assembly or data. Copy the file from your own
disc to `disc/SLUS_201.47` (gitignored). The config carries its SHA-1 and splat refuses another file.

## Progress

Counted by re-harness's `tools/decomp_progress.py` over the split: C is functions written in matched C, by count and by
code bytes; named is functions the symbol map names; noted is functions a doc under `docs/` describes. The names are the
game's own: the disc's executable still has its symbol table.

<!-- progress -->
| image | functions | C | C (bytes) | named | noted |
|---|---:|---:|---:|---:|---:|
| slus_201_47 | 9928 | 0.0 % | 0.0 % | 100.0 % | 1.6 % |
| **all** | **9928** | **0.0 %** | **0.0 %** | **100.0 %** | **1.6 %** |

As of 2026-12-23.
<!-- /progress -->

## Split

```
uv run --frozen splat split config/slus_201_47.yaml
```

Output goes to `asm/`, `assets/` and `build/`, all gitignored. splat is pinned in `pyproject.toml`/`uv.lock`.

## Checks

```
uv run --frozen python tools/symtab.py disc/SLUS_201.47    # the tracked map is what the file's symbol table gives
uv run --frozen python tools/constants.py --check          # format, duplicates, sections, labels inside functions
```

## Layout

| path | what |
|---|---|
| `config/slus_201_47.yaml` | the splat config |
| `config/images.toml` | the executable's hash and sections |
| `config/symbols/slus_201_47.txt` | the symbol map, splat `symbol_addrs` format, made by `tools/symtab.py` |
| `config/symbols/ours.txt` | names of our own for places inside functions |
| `config/symbols/fields.txt` | names of our own for fields of named objects; splat does not read it |
| `tools/constants.py` | the map as a C++ header, for the port's build |
| `docs/notes/` | how the game works, by subject |
| `docs/re-frontier.md` | the ordered RE evidence chain (`re_frontier.py` from re-harness) |
| `docs/prior-art.md` | other work on this game, licences and what we take |

## Licence

MIT (`LICENSE`), covering this repository's own files only. Aliens Versus Predator: Extinction was developed by Zono and
published by Electronic Arts; nothing of it is distributed here.

Built with AI assistance (Claude and other LLMs).
