"""Check the built packages before they go to PyPI. A version on PyPI can never be replaced.

    uv build --package calcbasis --out-dir dist
    uv build --package calcbasis-mechanical --out-dir dist
    python scripts/check_packages.py dist [--version 0.1.0]

Checks that the version is the same everywhere, that every archive has the licence and the README, and that none
contains closed-source code, anything that is not part of the package, or something that looks like a key.
"""

from __future__ import annotations

import argparse
import re
import sys
import tarfile
import tomllib
import zipfile
from email.parser import Parser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = {"calcbasis": "calcbasis", "calcbasis-mechanical": "calcbasis_mechanical"}
MAX_BYTES = 95_000_000  # PyPI refuses files over 100 MB
CLOSED = re.compile(rb"^\s*(?:import|from)\s+calcbasis_pro\b", re.M)
SECRET = re.compile(
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}"
    rb"|\bpypi-[A-Za-z0-9_-]{40,}|\bnpm_[A-Za-z0-9]{30,}|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9_-]{30,}"
)


def source_versions() -> dict[str, str]:
    """Every place in the repository that states the version."""
    found = {}
    for package, module in PACKAGES.items():
        folder = ROOT / "packages" / package
        project = tomllib.loads((folder / "pyproject.toml").read_text("utf-8"))["project"]
        found[f"{package}/pyproject.toml"] = project["version"]
        for dependency in project["dependencies"]:
            if dependency.startswith("calcbasis"):
                found[f"{package}/pyproject.toml, dependency"] = dependency.partition("==")[2]
        name = "_version.py" if package == "calcbasis" else "__init__.py"
        text = (folder / "src" / module / name).read_text("utf-8")
        found[f"{module}/{name}"] = re.search(r'^(?:ENGINE_VERSION|__version__) = "([^"]+)"', text, re.M)[1]
    return found


def read_archive(path: Path) -> dict[str, bytes]:
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as wheel:
            return {name: wheel.read(name) for name in wheel.namelist()}
    with tarfile.open(path) as sdist:
        members = [m for m in sdist.getmembers() if not m.isdir()]
        # A link has no content of its own and could point out of the package.
        return {m.name.partition("/")[2]: sdist.extractfile(m).read() if m.isfile() else b"" for m in members}


def check_archive(path: Path, package: str, version: str) -> list[str]:
    module = PACKAGES[package]
    wheel = path.suffix == ".whl"
    files = read_archive(path)
    info = f"{module}-{version}.dist-info/"
    problems = []
    if path.stat().st_size > MAX_BYTES:
        problems.append(f"{path.stat().st_size} bytes, more than PyPI accepts")
    metadata = files.get(info + "METADATA" if wheel else "PKG-INFO", b"").decode("utf-8")
    headers = Parser().parsestr(metadata)
    if (headers["Name"], headers["Version"]) != (package, version):
        problems.append(f"metadata says {headers['Name']} {headers['Version']}")
    if len(headers.get_payload()) < 500:
        problems.append("the project description is missing")
    if files.get(info + "licenses/LICENSE" if wheel else "LICENSE") != (ROOT / "LICENSE").read_bytes():
        problems.append("LICENSE is missing or differs from the one of the repository")
    allowed = (f"{module}/", info) if wheel else (f"src/{module}/", "tests/")
    extra = () if wheel else ("LICENSE", "README.md", "PKG-INFO", "pyproject.toml", ".gitignore")
    for name, content in files.items():
        if not name.startswith(allowed) and name not in extra:
            problems.append(f"unexpected file {name}")
        if "calcbasis_pro" in name or CLOSED.search(content):
            problems.append(f"closed-source code in {name}")
        if SECRET.search(content):
            problems.append(f"{name} contains something that looks like a key")
    # Everything in the source folder must have been packed, and nothing else.
    source = ROOT / "packages" / package / "src" / module
    prefix = "" if wheel else "src/"
    wanted = {f"{prefix}{module}/{p.relative_to(source).as_posix()}" for p in source.rglob("*.py")}
    packed = {name for name in files if name.startswith(f"{prefix}{module}/")}
    if wanted != packed:
        problems.append(f"differs from the source folder: {sorted(wanted ^ packed)[:5]}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dist", type=Path)
    parser.add_argument("--version", help="The version that is meant to be released.")
    args = parser.parse_args()

    versions = source_versions()
    version = args.version or versions["calcbasis/pyproject.toml"]
    problems = [f"{place} says {found}, not {version}" for place, found in versions.items() if found != version]
    expected = {}
    for package, module in PACKAGES.items():
        expected[f"{module}-{version}-py3-none-any.whl"] = package
        expected[f"{module}-{version}.tar.gz"] = package
    present = {p.name for p in args.dist.iterdir() if not p.name.startswith(".")}
    problems += [f"{name} was not built" for name in sorted(expected.keys() - present)]
    problems += [f"{name} does not belong to this release" for name in sorted(present - expected.keys())]
    for name in sorted(expected.keys() & present):
        path = args.dist / name
        found = check_archive(path, expected[name], version)
        problems += [f"{name}: {problem}" for problem in found]
        print(f"{name}: {path.stat().st_size / 1e6:.1f} MB, {'problems' if found else 'ok'}")
    for problem in problems:
        print(f"::error::{problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
