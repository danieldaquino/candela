#!/usr/bin/env python3
"""Fails when a function is too complex.

`python3 scripts/check_complexity.py DIR` reads the JSON files that
`rust-code-analysis-cli --metrics` wrote to DIR and prints the most complex
functions as a Markdown table.
"""

import json
import pathlib
import sys

# The metric counts every `?`, `match` arm and `&&`/`||` as a branch. Move work
# into helper functions rather than raising the limit.
MAX_CYCLOMATIC = 15
TOP_N = 15


def functions(node, path):
    """Yields (complexity, name, location) for each function and closure under `node`."""
    children = node.get("spaces", [])
    if node["kind"] in ("function", "closure"):
        # A node's sum includes the closures nested in it, which are scored on their own.
        own = node["metrics"]["cyclomatic"]["sum"] - sum(c["metrics"]["cyclomatic"]["sum"] for c in children)
        yield int(own), node.get("name") or "<anonymous>", f"{path}:{node['start_line']}"
    for child in children:
        yield from functions(child, path)


def main(root):
    found = []
    for report in pathlib.Path(root).rglob("*.json"):
        data = json.loads(report.read_text(encoding="utf-8"))
        found += functions(data, data["name"])
    if not found:
        sys.exit("No functions found: the analysis produced nothing to check.")

    found.sort(reverse=True)
    too_complex = [f for f in found if f[0] > MAX_CYCLOMATIC]
    print(f"{len(found)} functions analyzed; {len(too_complex)} above the limit of {MAX_CYCLOMATIC}.\n")
    print("| Cyclomatic | Function | Location |\n|---:|---|---|")
    for complexity, name, location in found[: max(TOP_N, len(too_complex))]:
        print(f"| {complexity} | `{name}` | {location} |")
    sys.exit(1 if too_complex else 0)


if __name__ == "__main__":
    main(sys.argv[1])
