#!/usr/bin/env python3
"""Copy the engine packages into the Python Worker's source tree.

The Worker bundles everything under workers/engine/src. Copying the packages there keeps the
deployed code identical to what the tests ran against, without relying on how the Worker tooling
resolves local path dependencies.

    python scripts/bundle_engine.py
    python scripts/bundle_engine.py --extra-src /path/to/src/some_pack

``--extra-src`` (repeatable) adds a pack that lives outside this repository: the directory is
copied next to the open packages and its name is written to ``extra_packs.py``, which the Worker
imports at start-up. Without it, ``extra_packs.py`` lists nothing.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "workers" / "engine" / "src"
PACKAGES = {
    "calcbasis": ROOT / "packages" / "calcbasis" / "src" / "calcbasis",
    "calcbasis_mechanical": ROOT / "packages" / "calcbasis-mechanical" / "src" / "calcbasis_mechanical",
}
# Not needed at runtime in the Worker: the verification runner and catalog generator (PyYAML)
# and the local stdio MCP server (MCP SDK).
EXCLUDE = shutil.ignore_patterns("__pycache__", "*.pyc", "validation.py", "catalog.py", "changelog.py", "mcp_server.py")


def _copy(name: str, source: Path) -> None:
    destination = TARGET / name
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination, ignore=EXCLUDE)
    files = sum(1 for _ in destination.rglob("*.py"))
    print(f"bundled {name}: {files} files -> {destination.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--extra-src",
        action="append",
        default=[],
        type=Path,
        metavar="DIR",
        help="directory of an extra pack (an importable package); may be given more than once",
    )
    args = parser.parse_args()

    for name, source in PACKAGES.items():
        _copy(name, source)
    extra: list[str] = []
    for source in args.extra_src:
        source = source.resolve()
        if not (source / "__init__.py").is_file():
            parser.error(f"{source} is not a Python package (no __init__.py)")
        if source.name in PACKAGES or source.name in extra:
            parser.error(f"{source.name} is bundled already")
        _copy(source.name, source)
        extra.append(source.name)
    listing = "".join(f'    "{name}",\n' for name in extra)
    (TARGET / "extra_packs.py").write_text(
        '"""Packs bundled from outside this repository. Written by scripts/bundle_engine.py."""\n\n'
        + (f"EXTRA_PACKS: tuple[str, ...] = (\n{listing})\n" if extra else "EXTRA_PACKS: tuple[str, ...] = ()\n"),
        encoding="utf-8",
    )
    print(f"extra packs: {', '.join(extra) or 'none'}")


if __name__ == "__main__":
    main()
