# AGENTS.md

Facts about this repository; the working rules are the global instructions and the skills.

- Python runs through `uv run --frozen`. Checks: README, Checks. Run both after any change under `config/`.
- `config/symbols/slus_201_47.txt` is made by `tools/symtab.py` down to its `Names of our own` line. Below it, a place
  inside a function is a `type:label` named `<Class>_<Method>_<what happens there>`. A structure's field goes into
  `config/layouts/slus_201_47.txt`. The port adds the name here first and bumps the submodule in the change that uses it.
- The map's names are the compiler's mangled ones with `<`, `>`, `,`, `$`, `.` turned into `_`, so they work in C++.
- Notes state guest facts only. What the port does with them stays in the port's docs.
- The frontier: `python <re-harness>/tools/re_frontier.py <cmd>` from this root.
- Game files never enter git.
