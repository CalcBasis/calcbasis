#!/usr/bin/env python3
"""Copy the engine packages into the Python Worker's source tree.

The Worker bundles everything under workers/engine/src. Copying the packages there keeps the
deployed code identical to what the tests ran against, without relying on how the Worker tooling
resolves local path dependencies.

    python scripts/bundle_engine.py
"""

from __future__ import annotations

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
EXCLUDE = shutil.ignore_patterns("__pycache__", "*.pyc", "validation.py", "catalog.py", "mcp_server.py")


def main() -> None:
    for name, source in PACKAGES.items():
        destination = TARGET / name
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(source, destination, ignore=EXCLUDE)
        files = sum(1 for _ in destination.rglob("*.py"))
        print(f"bundled {name}: {files} files -> {destination.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
