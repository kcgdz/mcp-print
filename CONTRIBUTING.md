# Contributing to mcp-print

Thanks for helping. Bug reports, corrections to print-industry values, and new
tools are all welcome.

## Setup

```bash
git clone https://github.com/kcgdz/mcp-print.git
cd mcp-print
pip install -e ".[pdf]"
pip install pytest ruff
pytest tests/ -v
ruff check src/
```

## Adding a tool

1. Put the logic in a plain function in `src/mcp_print/tools/<name>.py`. It
   takes simple arguments, returns a `dict`, and raises `ValueError` with a
   clear message on bad input. No MCP imports in this module.
2. Add tests in `tests/test_<name>.py`, covering normal values, edge cases, and
   every `ValueError` branch.
3. Register it in `src/mcp_print/server.py` with `@mcp.tool()`. The wrapper
   catches `ValueError` and returns `{"error": ...}`. Its docstring is what the
   AI assistant sees, so describe arguments and units precisely.
4. Update the tool count in `tests/test_server.py`, the tool tables in
   `README.md`, and the `Unreleased` section of `CHANGELOG.md`.

## Ground rules

- **Offline only.** Tools must not make network calls or download data.
- **No third-party color libraries.** Do not add or generate proprietary color
  data (for example Pantone values). Palette features read the user's own file.
- **Cite your numbers.** When a tool uses an industry figure (dot gain, ink
  limits, paper calipers), note the source or the assumption in a comment.
- **Approximations say so.** If a result is an estimate, the output should make
  that clear rather than look like a measured or catalog value.
- Keep dependencies at `mcp` only; optional extras (like `pypdf`) must stay
  optional.

## Pull requests

- One topic per pull request.
- `pytest` and `ruff check src/` must pass; CI runs on Python 3.10–3.14.
- Use conventional commit prefixes (`feat:`, `fix:`, `docs:`, `chore:`).
