"""Production dependency budget (ADR-0005 rule 9). Usage: web_dep_budget.py <pnpm-lock.yaml>

Counts distinct name@version reachable from the `.` importer's production and optional
dependencies. Fails closed on anything it does not understand. Stdlib only.
"""

import re
import sys
from pathlib import Path

# ADR-0005 rule 9: UI-2a's 3, plus its two UI-3a growth lines (3 -> 14, 14 -> 16); growth needs a new line
BASELINE = 16
PRODUCTION = ("dependencies", "optionalDependencies")


def tree(lines: list[str], section: str) -> dict:
    """The block under the top-level `section:` as nested dicts (the YAML subset pnpm writes)."""
    if lines.count(f"{section}:") != 1:
        raise ValueError(f"expected exactly one `{section}:` section")
    root: dict = {}
    stack = [(0, root)]
    for line in lines[lines.index(f"{section}:") + 1 :]:
        text = line.lstrip(" ")
        indent = len(line) - len(text)
        if not text or text.startswith("- "):  # lists (transitivePeerDependencies) name no edges
            continue
        if indent == 0:
            break
        m = re.fullmatch(r"('[^']+'|[^'\s].*?):(?: +(.+))?", text)
        if not m:
            raise ValueError(f"unreadable line: {line!r}")
        while stack[-1][0] >= indent:
            stack.pop()
        key, value = m[1].strip("'"), m[2]
        node = {} if value in (None, "{}") else value.strip("'")
        parent = stack[-1][1]
        if not isinstance(parent, dict) or key in parent:
            raise ValueError(f"unexpected or duplicate entry: {line!r}")
        parent[key] = node
        stack.append((indent, node))
    return root


def count(lock: str) -> int:
    lines = lock.splitlines()
    if "lockfileVersion: '9.0'" not in lines:
        raise ValueError("not a pnpm lockfile version 9.0")
    importers, snapshots = tree(lines, "importers"), tree(lines, "snapshots")
    if list(importers) != ["."]:  # a second workspace package would escape the count
        raise ValueError(f"expected only the `.` importer, found {list(importers)}")
    todo = [(n, d["version"]) for s in PRODUCTION for n, d in importers["."].get(s, {}).items()]
    seen: set[str] = set()
    while todo:
        name, version = todo.pop()
        # an alias records the full `real-name@version` as its version
        key = f"{name}@{version}" if f"{name}@{version}" in snapshots else version
        if key not in snapshots:
            raise ValueError(f"no snapshot for {name}: {version}")
        if key not in seen:
            seen.add(key)
            todo += [edge for s in PRODUCTION for edge in snapshots[key].get(s, {}).items()]
    return len({key.split("(")[0] for key in seen})  # peer variants are one package


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        found = count(Path(sys.argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"web dependency budget: cannot read {sys.argv[1]}: {e!r}", file=sys.stderr)
        return 2
    over = found > BASELINE
    print(f"web production packages: {found} (baseline {BASELINE}){' OVER BUDGET' if over else ''}")
    return int(over)


if __name__ == "__main__":
    sys.exit(main())
