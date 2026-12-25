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

The Worker does not import the calculation modules at start-up: thousands of them do not fit into the
memory snapshot that Cloudflare takes of it. The script imports the bundled packs once (so it has to run
in an environment with the engine's dependencies), writes what search needs to know about every
calculation to ``calculation_index.py``, and takes the imports of the calculation modules out of the
copied ``__init__.py`` files. The engine then imports a module when its calculation is described or run.

What only the public catalog needs (descriptions, LaTeX, change history) is left out of the copy: of
``presentation.py`` the Worker keeps the groups and the group of each calculation. The index is stored
compressed and in parts, because the memory needed for a moment to read it in one piece stays part of
the snapshot. scripts/engine_size.mjs measures the result.

Cloudflare refuses an upload of more than 5,000 files ("multipart: message too large", code 10021), and
every calculation is a module of its own. The script therefore moves the modules of the calculations into
the files of the package ``packed_modules``, some twenty compressed modules to a file. An import hook
(``packed_modules/__init__.py``) finds them there; a file is read when one of its modules is imported.
"""

from __future__ import annotations

import argparse
import ast
import base64
import json
import shutil
import subprocess
import sys
import zlib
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
# Calculations per compressed part of calculation_index.py.
INDEX_PART = 500
# Modules per file of packed_modules, on average.
PACKED_MODULES = 20


def _copy(name: str, source: Path) -> None:
    destination = TARGET / name
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination, ignore=EXCLUDE)
    files = sum(1 for _ in destination.rglob("*.py"))
    print(f"bundled {name}: {files} files -> {destination.relative_to(ROOT)}")


# Runs in a new interpreter, with the bundled source tree first on the path.
_LIST_CALCULATIONS = """
import importlib, json, sys
from dataclasses import asdict

from calcbasis import registry
from calcbasis.model import LazyCalculation

modules = {}
register = registry.Registry.register


def note_module(self, calc):
    frame = sys._getframe(1)
    while frame.f_globals["__name__"].split(".")[0] == "calcbasis" or frame.f_globals["__name__"].endswith("._registry"):
        frame = frame.f_back
    modules[calc.id, calc.version] = frame.f_globals["__name__"]
    return register(self, calc)


registry.Registry.register = note_module
for pack in sys.argv[1:]:
    importlib.import_module(pack)
reg = registry.default_registry
presentation = {pack: getattr(sys.modules[pack], "CATALOG_PRESENTATION", None) for pack in sys.argv[1:]}
json.dump(
    {
        "entries": [asdict(LazyCalculation.of(reg.get(*key), module)) for key, module in sorted(modules.items())],
        "groups": {
            pack: {"groups": p["groups"], "calculations": {k: {"group": v["group"]} for k, v in p["calculations"].items()}}
            for pack, p in presentation.items()
            if p
        },
    },
    sys.stdout,
)
"""


# packed_modules/__init__.py in the Worker. The number of a module's file follows from its name, so that no
# list of the modules takes up memory.
_IMPORT_HOOK = '''"""Finds the modules of the calculations. Written by scripts/bundle_engine.py."""

import base64
import importlib
import importlib.abc
import importlib.util
import sys
import zlib

FILES = {files}
PACKS = {packs}


def _source(name):
    """The source of a packed module, or None."""
    file = f"{{__name__}}.p{{zlib.crc32(name.encode()) % FILES:04d}}"
    packed = importlib.import_module(file).MODULES.get(name)
    del sys.modules[file]  # its memory is needed no longer
    return None if packed is None else zlib.decompress(base64.b85decode(packed)).decode()


class _Loader(importlib.abc.InspectLoader):
    def __init__(self, source):
        self.source = source

    def get_source(self, name):
        return self.source

    def is_package(self, name):
        return False


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if "." not in name or name.split(".")[0] not in PACKS:
            return None
        source = _source(name)
        return None if source is None else importlib.util.spec_from_loader(name, _Loader(source))


sys.meta_path.append(_Finder())  # last: only for modules that are not found as a file
'''


def _pack_modules(packs: list[str], modules: set[str]) -> None:
    """Move the source of the calculation modules into the files of ``packed_modules``."""
    target = TARGET / "packed_modules"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir()
    sources = {}
    for name in sorted(modules):
        file = TARGET.joinpath(*name.split(".")).with_suffix(".py")
        if file.is_file():  # not the __init__.py of a package
            sources[name] = file.read_text(encoding="utf-8")
            file.unlink()
    count = max(1, len(sources) // PACKED_MODULES)
    files: list[dict[str, str]] = [{} for _ in range(count)]
    for name, source in sources.items():
        files[zlib.crc32(name.encode()) % count][name] = _packed_text(source)
    for number, content in enumerate(files):
        lines = "".join(f'    "{name}": "{packed}",\n' for name, packed in content.items())
        (target / f"p{number:04d}.py").write_text(f"MODULES = {{\n{lines}}}\n", encoding="utf-8")
    (target / "__init__.py").write_text(_IMPORT_HOOK.format(files=count, packs=tuple(packs)), encoding="utf-8")
    print(f"packed modules: {len(sources)} modules in {count} files")


def _write_index(packs: list[str]) -> None:
    listing = subprocess.run(
        [sys.executable, "-B", "-c", _LIST_CALCULATIONS, *packs],
        cwd=TARGET,
        stdout=subprocess.PIPE,
        check=True,
        text=True,
    ).stdout
    found = json.loads(listing)
    entries = found["entries"]
    parts = [_packed(entries[i : i + INDEX_PART]) for i in range(0, len(entries), INDEX_PART)]
    (TARGET / "calculation_index.py").write_text(
        '"""The calculations of the bundled packs. Written by scripts/bundle_engine.py."""\n\n'
        "import base64\nimport json\nimport zlib\n\n"
        "import packed_modules  # noqa: F401  (the import hook for the modules listed here)\n"
        "from calcbasis import default_registry\n"
        "from calcbasis.model import LazyCalculation\n\n"
        "_parts = [\n" + "".join(f'    "{part}",\n' for part in parts) + "]\n"
        "while _parts:  # each part is released before the next one is read\n"
        "    for _entry in json.loads(zlib.decompress(base64.b85decode(_parts.pop(0)))):\n"
        "        default_registry.register_lazy(\n"
        "            LazyCalculation(**{k: tuple(v) if isinstance(v, list) else v for k, v in _entry.items()})\n"
        "        )\n",
        encoding="utf-8",
    )
    for name in packs:
        _drop_catalog_data(TARGET / name, found["groups"].get(name))
    modules = {entry["module"] for entry in entries}
    for name in packs:
        for init in (TARGET / name).rglob("__init__.py"):
            _drop_imports(init, ".".join(init.parent.relative_to(TARGET).parts), modules)
    _pack_modules(packs, modules)
    print(f"calculation index: {len(entries)} calculations in {len(modules)} modules")


def _packed(value: object) -> str:
    """JSON, compressed, as text that needs no escaping in a Python string."""
    return _packed_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")))


def _packed_text(text: str) -> str:
    return base64.b85encode(zlib.compress(text.encode("utf-8"), 9)).decode("ascii")


def _drop_catalog_data(pack: Path, groups: dict | None) -> None:
    """Remove the data that only calcbasis.catalog reads; keep the groups, which search uses."""
    for file in pack.glob("presentation*.py"):
        file.unlink()
    if groups:
        (pack / "presentation.py").write_text(
            '"""Groups of the calculations. Written by scripts/bundle_engine.py."""\n\n'
            "import base64\nimport json\nimport zlib\n\n"
            f'CATALOG_PRESENTATION = json.loads(zlib.decompress(base64.b85decode("{_packed(groups)}")))\n',
            encoding="utf-8",
        )
    if (pack / "changes.py").exists():
        (pack / "changes.py").write_text(
            '"""Left out of the Worker by scripts/bundle_engine.py."""\n\nCATALOG_CHANGES: dict = {}\n',
            encoding="utf-8",
        )


def _drop_imports(init: Path, package: str, modules: set[str]) -> None:
    """Remove ``from . import x`` for every x that is, or only contains, calculation modules."""
    lines = init.read_text(encoding="utf-8").splitlines(keepends=True)
    for node in reversed(ast.parse("".join(lines)).body):
        if not (isinstance(node, ast.ImportFrom) and node.level == 1 and node.module is None):
            continue
        keep = [
            alias.name
            for alias in node.names
            if not any(m == f"{package}.{alias.name}" or m.startswith(f"{package}.{alias.name}.") for m in modules)
        ]
        new = [f"from . import {', '.join(keep)}  # noqa: F401\n"] if keep else []
        lines[node.lineno - 1 : node.end_lineno] = new
    init.write_text("".join(lines), encoding="utf-8")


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
    _write_index([name for name in PACKAGES if name != "calcbasis"] + extra)


if __name__ == "__main__":
    main()
