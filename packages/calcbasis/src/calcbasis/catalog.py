"""Public capability catalog: ``catalog.json`` for machines and ``CATALOG.md`` for people.

Both files are generated from the registered calculations and their verification cases, so
they cannot drift from the code (PRD section 11.5). CI runs this module with ``--check``.

    python -m calcbasis.catalog --pack calcbasis_mechanical --cases validation \\
        --json catalog.json --markdown CATALOG.md [--check]

Schema version 2 adds what a website needs to give every calculation its own page: a ``group``, a
stable ``slug``, an ``updated`` date, LaTeX for formulas and symbols, hand-written ``guidance`` and a
``featured_case``. A domain pack supplies these in a module attribute ``CATALOG_PRESENTATION``::

    {"groups": {key: {"name": ..., "description": ...}},
     "calculations": {id: {"group": key, "slug": ..., "guidance": ..., "formulas_latex": [...],
                           "featured_case": optional case id, "symbols_latex": optional {symbol: latex}}}}

Every calculation also carries ``keywords`` (English and Chinese search terms, including any a pack adds
for search) and, where a pack gives one, ``name_zh``; groups may carry ``name_zh``. These are additions
within schema 2.

``updated`` comes from git (the last commit that touched the source file or the case file; the time of
generation for files with uncommitted changes), so ``--check`` does not compare it.
"""

from __future__ import annotations

import argparse
import datetime
import importlib
import inspect
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from . import changelog
from ._version import ENGINE_VERSION
from .registry import Registry, default_registry

SCHEMA_VERSION = 2
TIERS = {
    "open": "Open source (AGPL-3.0). Runs in the self-hosted engine and in the cloud service.",
    "cloud": "Closed source. Offered through the CalcBasis cloud service.",
    "enterprise": "Closed source. Offered in the enterprise edition or private deployment package.",
}
_REQUIRED_AVAILABLE = ("summary", "inputs", "outputs", "formulas", "assumptions", "limitations", "sources")
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_FEATURED_KINDS = ("hand_calculation", "published")

_GREEK = {
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta", "θ": r"\theta", "μ": r"\mu", "ν": r"\nu",
    "ρ": r"\rho", "σ": r"\sigma", "τ": r"\tau", "φ": r"\varphi", "Φ": r"\Phi", "Δ": r"\Delta", "Ω": r"\Omega",
    "π": r"\pi", "⊥": r"\perp", "∥": r"\parallel",
}  # fmt: skip


def _latex_token(token: str) -> str:
    """One part of a symbol: a single letter stays italic, a word becomes upright."""
    if token in ("max", "min"):
        return "\\" + token
    if len(token) == 1:
        return _GREEK.get(token, token)
    if all(ch in _GREEK for ch in token):
        return " ".join(_GREEK[ch] for ch in token)
    return r"\mathrm{" + "".join(_GREEK.get(ch, ch) for ch in token) + "}"


def symbol_to_latex(symbol: str) -> str:
    """LaTeX for a plain-text symbol such as ``F_v,Rd``, ``γ_M2`` or ``d2``.

    Symbols that do not follow the ``base_subscript`` pattern get an explicit entry in the pack's
    ``symbols_latex`` table instead.
    """
    if "_" in symbol:
        base, sub = symbol.split("_", 1)
        return _latex_token(base) + "_{" + ",".join(_latex_token(part) for part in sub.split(",")) + "}"
    trailing = re.fullmatch(r"(\D)(\d+)", symbol)
    if trailing:
        return f"{_latex_token(trailing.group(1))}_{{{trailing.group(2)}}}"
    return _latex_token(symbol)


def _add_symbol_latex(items: list[dict[str, Any]], table: dict[str, str]) -> None:
    for item in items:
        if "symbol" in item:
            item["symbol_latex"] = table.get(item["symbol"]) or symbol_to_latex(item["symbol"])
        _add_symbol_latex(item.get("row_fields", []), table)


class _GitDates:
    """Last-modified time of files, from git. Returns None outside a git checkout.

    One pass over the status and the history covers every file, instead of two git calls per file.
    """

    def __init__(self, root: Path | None) -> None:
        self.now = datetime.datetime.now(datetime.UTC).replace(microsecond=0).isoformat()
        self.stamps: dict[Path, str] = {}
        if root is None:
            return
        top = self._git(root, "rev-parse", "--show-toplevel")
        # -c also lists files that a merge commit itself added or changed.
        history = self._git(root, "log", "-c", "-z", "--format=%x01%cI", "--name-only")
        status = self._git(root, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all")
        if top is None or history is None or status is None:
            return
        base = Path(top.strip())
        for commit in history.split("\x01")[1:]:
            when, *names = (part.strip("\n") for part in commit.split("\0"))
            stamp = datetime.datetime.fromisoformat(when).astimezone(datetime.UTC).isoformat()
            for name in filter(None, names):
                self.stamps.setdefault(base / name, stamp)
        for entry in filter(None, status.split("\0")):
            self.stamps[base / entry[3:]] = self.now

    @staticmethod
    def _git(root: Path, *args: str) -> str | None:
        try:
            done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=60, check=False)
        except (OSError, subprocess.SubprocessError):
            return None
        return done.stdout if done.returncode == 0 else None

    def of(self, path: Path) -> str | None:
        return self.stamps.get(path.resolve()) if path.is_file() else None

    def latest(self, paths: list[Path]) -> str | None:
        stamps = [stamp for stamp in (self.of(path) for path in paths) if stamp]
        if not stamps:
            return None
        return max(stamps, key=datetime.datetime.fromisoformat)


def _source_file(obj: Any) -> Path | None:
    try:
        found = inspect.getsourcefile(obj)
    except TypeError:
        return None
    return Path(found) if found else None


def build(
    registry: Registry | None = None,
    cases: list[Any] | None = None,
    cases_root: Path | None = None,
    presentation: dict[str, Any] | None = None,
    planned_source: Path | None = None,
    changes: dict[str, list[dict[str, Any]]] | None = None,
) -> dict:
    """Assemble the catalog. ``cases`` are verification cases from :mod:`calcbasis.validation`.

    ``presentation`` is the merged ``CATALOG_PRESENTATION`` of the packs; ``planned_source`` is the file
    that registers the catalog-only entries (used for their ``updated`` date).
    """
    reg = registry or default_registry
    shown = presentation or {}
    per_calc: dict[str, dict[str, Any]] = shown.get("calculations", {})
    recorded = changes or {}
    dates = _GitDates(cases_root)
    by_calc: dict[str, list[Any]] = {}
    for case in cases or []:
        by_calc.setdefault(case.calculation, []).append(case)

    def present(entry: dict[str, Any], files: list[Path]) -> dict[str, Any]:
        extra = per_calc.get(entry["id"], {})
        name_zh = reg.name_zh(entry["id"])
        if name_zh:
            entry["name_zh"] = name_zh
        entry["keywords"] = list(reg.search_keywords(entry["id"]))
        for key in ("group", "slug", "guidance"):
            if extra.get(key):
                entry[key] = extra[key]
        updated = dates.latest(files)
        if updated:
            entry["updated"] = updated
        if changes is not None:
            entry["changes"] = changelog.history(recorded.get(entry["id"], []))
        return extra

    entries: list[dict[str, Any]] = []
    for calc in reg.latest():
        entry = calc.describe()
        entry.pop("input_format", None)
        entry["available_versions"] = reg.versions(calc.id)
        have = by_calc.get(calc.id, [])
        kinds: dict[str, int] = {}
        for case in have:
            kinds[case.kind] = kinds.get(case.kind, 0) + 1
        verification: dict[str, Any] = {"cases": len(have), "by_kind": dict(sorted(kinds.items()))}
        if have and cases_root is not None:
            verification["file"] = have[0].path.resolve().relative_to(cases_root.resolve()).as_posix()
        entry["verification"] = verification
        files = [path for path in (_source_file(calc.formula), have[0].path if have else None) if path]
        extra = present(entry, files)
        latex = list(extra.get("formulas_latex", []))
        entry["formulas"] = [
            {"text": text, "latex": latex[i] if i < len(latex) else ""} for i, text in enumerate(entry["formulas"])
        ]
        entry["formulas_latex_count"] = len(latex)
        entry["definition_fingerprint"] = changelog.fingerprint(calc)
        table = extra.get("symbols_latex", {})
        for key in ("inputs", "outputs", "intermediates"):
            _add_symbol_latex(entry[key], table)
        featured = extra.get("featured_case")
        if not featured:
            for kind in _FEATURED_KINDS:
                featured = next((case.id for case in have if case.kind == kind), None)
                if featured:
                    break
        if featured:
            entry["featured_case"] = featured
        entries.append(entry)
    for planned in reg.planned():
        entry = planned.describe()
        present(entry, [planned_source] if planned_source else [])
        entries.append(entry)
    entries.sort(key=lambda e: e["id"])
    change_problems: list[str] = []
    if changes is not None:
        known = {e["id"]: e.get("version") if e["availability"] == "available" else None for e in entries}
        for calc_id in sorted(set(known) | set(recorded)):
            if calc_id not in known:
                change_problems.append(f"{calc_id}: CATALOG_CHANGES has entries for a calculation that does not exist")
            else:
                change_problems += changelog.problems(calc_id, recorded.get(calc_id, []), known[calc_id])
    return {
        "schema_version": SCHEMA_VERSION,
        "engine_version": ENGINE_VERSION,
        "tiers": TIERS,
        "groups": shown.get("groups", {}),
        "counts": {
            "available": sum(e["availability"] == "available" for e in entries),
            "hosted": sum(e["availability"] == "hosted" for e in entries),
            "planned": sum(e["availability"] == "planned" for e in entries),
        },
        **({"engine_changes": changelog.history(changelog.ENGINE_CHANGES)} if changes is not None else {}),
        "calculations": entries,
        "change_problems": change_problems,
    }


def finish(catalog: dict) -> dict:
    """Remove the working fields from a built catalog and return the lock: version and fingerprint per id."""
    catalog.pop("change_problems", None)
    lock = {}
    for entry in catalog["calculations"]:
        entry.pop("formulas_latex_count", None)
        if "definition_fingerprint" in entry:
            lock[entry["id"]] = {"version": entry["version"], "fingerprint": entry.pop("definition_fingerprint")}
    return lock


def without_dates(catalog: dict) -> dict:
    """The catalog without the ``updated`` dates, which depend on git history and not on the code."""
    return {
        **catalog,
        "calculations": [{k: v for k, v in entry.items() if k != "updated"} for entry in catalog["calculations"]],
    }


def problems(catalog: dict) -> list[str]:
    """Catalog entries with missing fields. An incomplete entry must not be published."""
    found: list[str] = list(catalog.get("change_problems", []))
    groups = catalog.get("groups", {})
    for key, group in groups.items():
        if not group.get("name") or not group.get("description"):
            found.append(f"group {key!r} needs a name and a description")
    slugs: dict[str, str] = {}
    for entry in catalog["calculations"]:
        if entry["tier"] not in TIERS:
            found.append(f"{entry['id']}: unknown tier {entry['tier']!r}")
        if groups:
            if entry.get("group") not in groups:
                found.append(f"{entry['id']}: group {entry.get('group')!r} is not in the groups table")
            slug = entry.get("slug", "")
            words = slug.split("-")
            prefix = entry["id"].split("/", 1)[-1].lower()
            extra_words = len(words) - len(prefix.split("-"))
            if not _SLUG.match(slug) or not slug.startswith(prefix + "-") or not 2 <= extra_words <= 4:
                found.append(f"{entry['id']}: slug {slug!r} must be {prefix!r} plus 2 to 4 lowercase words")
            elif slug in slugs:
                found.append(f"{entry['id']}: slug {slug!r} is already used by {slugs[slug]}")
            slugs[slug] = entry["id"]
            if len(entry.get("guidance", "")) < 60:
                found.append(f"{entry['id']}: guidance is missing")
        if entry["availability"] != "available":
            if not entry.get("summary") or not entry.get("methods"):
                found.append(f"{entry['id']}: a catalog-only entry needs a summary and its methods")
            continue
        for key in _REQUIRED_AVAILABLE:
            if not entry.get(key):
                found.append(f"{entry['id']}: catalog field {key!r} is empty")
        for param in entry.get("inputs", []):
            if not param.get("description"):
                found.append(f"{entry['id']}: input {param['name']!r} has no description")
        if not entry["verification"]["cases"]:
            found.append(f"{entry['id']}: no verification cases")
        if groups:
            if entry.get("formulas_latex_count") != len(entry["formulas"]):
                found.append(
                    f"{entry['id']}: {len(entry['formulas'])} formulas but "
                    f"{entry.get('formulas_latex_count')} LaTeX entries"
                )
            if not entry.get("featured_case"):
                found.append(f"{entry['id']}: no hand_calculation or published case to feature")
    return found


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _limits(param: dict) -> str:
    if param["kind"] == "choice":
        more = param.get("choices_total", 0) - len(param["choices"])
        return "one of: " + ", ".join(f"`{c}`" for c in param["choices"]) + (f" and {more} more" if more > 0 else "")
    if param["kind"] == "table":
        return f"{param['min_rows']} to {param['max_rows']} rows of: " + ", ".join(
            f"`{f['name']}` ({f['unit']})" for f in param["row_fields"]
        )
    parts = []
    rng = param.get("range", {})
    if "hard_min" in rng:
        parts.append(f"{'>' if rng.get('hard_min_exclusive') else '≥'} {rng['hard_min']:g}")
    if "hard_max" in rng:
        parts.append(f"≤ {rng['hard_max']:g}")
    if param.get("whole_number"):
        parts.append("whole number")
    text = ", ".join(parts)
    soft = []
    if "soft_min" in rng:
        soft.append(f"≥ {rng['soft_min']:g}")
    if "soft_max" in rng:
        soft.append(f"≤ {rng['soft_max']:g}")
    if soft:
        text += ("; " if text else "") + "warns unless " + ", ".join(soft)
    if "default" in param:
        text += ("; " if text else "") + f"default {param['default']['value']:g}"
    return text or "—"


def render_markdown(catalog: dict) -> str:
    lines = [
        "# CalcBasis capability catalog",
        "",
        "<!-- Generated by `python -m calcbasis.catalog`. Do not edit by hand; CI checks that it matches the code. -->",
        "",
        f"Engine version `{catalog['engine_version']}`. "
        f"{catalog['counts']['available']} calculations available in this open-source engine, "
        f"{catalog['counts']['hosted']} more on the hosted service only, {catalog['counts']['planned']} planned. "
        "The same information is in [`catalog.json`](catalog.json) for programs and agents.",
        "",
        "Every calculation is listed here, including closed-source ones: what it does, its inputs and outputs, "
        "its methods and its limits are public even where the implementation is not.",
        "",
        "| Tier | Meaning |",
        "| --- | --- |",
        *(f"| `{tier}` | {meaning} |" for tier, meaning in catalog["tiers"].items()),
        "",
        "## Overview",
        "",
        "| ID | Calculation | Tier | Status | Version | Verification cases |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for entry in catalog["calculations"]:
        available = entry["availability"] == "available"
        anchor = entry["id"].lower().replace("/", "").replace(" ", "-")
        lines.append(
            f"| [`{entry['id']}`](#{anchor}) | {_cell(entry['name'])} | `{entry['tier']}` | {entry['availability']} | "
            f"{entry['version'] if available else '—'} | {entry['verification']['cases'] if available else '—'} |"
        )
    for entry in catalog["calculations"]:
        lines += ["", f"## {entry['id']}", "", f"**{entry['name']}**", ""]
        if entry["availability"] != "available":
            status = (
                "available on the hosted service, closed-source"
                if entry["availability"] == "hosted"
                else "planned, not available yet"
            )
            lines += [
                f"Tier `{entry['tier']}` · {status}",
                "",
                entry["summary"],
                *(["", "When to use: " + entry["guidance"]] if entry.get("guidance") else []),
                "",
                "Methods: " + " ".join(entry["methods"]),
            ]
            if entry["availability"] == "hosted":
                lines += ["", entry["note"]]
            if entry["related"]:
                lines += ["", "Related: " + ", ".join(f"`{r}`" for r in entry["related"])]
            continue
        review = (
            "independently reviewed"
            if entry["review_status"] == "reviewed"
            else "verified by test cases, open to community checking"
        )
        lines += [
            f"Tier `{entry['tier']}` · version {entry['version']} · {review}",
            "",
            entry["summary"],
            *(["", "When to use: " + entry["guidance"]] if entry.get("guidance") else []),
            "",
            "**Inputs**",
            "",
            "| Name | Unit | Required | Limits | Description |",
            "| --- | --- | --- | --- | --- |",
        ]
        for param in entry["inputs"]:
            unit = param.get("unit", "—")
            lines.append(
                f"| `{param['name']}` | {'—' if unit == '1' else _cell(unit)} | {'yes' if param['required'] else 'no'} | "
                f"{_cell(_limits(param))} | {_cell(param['description'])} |"
            )
        lines += ["", "**Outputs**", "", "| Name | Unit | Description |", "| --- | --- | --- |"]
        for out in [*entry["outputs"], *entry["intermediates"]]:
            lines.append(
                f"| `{out['name']}` | {'—' if out['unit'] == '1' else _cell(out['unit'])} | {_cell(out['description'])} |"
            )
        lines += ["", "**Formulas**", "", *(f"- `{formula['text']}`" for formula in entry["formulas"])]
        lines += ["", "**Assumptions**", "", *(f"- {text}" for text in entry["assumptions"])]
        lines += ["", "**Limitations**", "", *(f"- {text}" for text in entry["limitations"])]
        if entry["applicability_checks"]:
            lines += ["", "**Applicability checks**", ""]
            lines += [
                f"- {'Refused' if check['severity'] == 'hard' else 'Warning'}: {check['description']}"
                for check in entry["applicability_checks"]
            ]
        lines += ["", "**Methods and sources**", ""]
        for source in entry["sources"]:
            detail = ", ".join(str(source[k]) for k in ("publisher", "year") if k in source)
            lines.append(
                f"- {source['title']}" + (f" ({detail})" if detail else "") + f". Status: {source['license_status']}."
                + (f" {source['note']}" if "note" in source else "")
                + (f" <{source['url']}>" if "url" in source else "")
            )  # fmt: skip
        verification = entry["verification"]
        kinds = ", ".join(f"{count} {kind}" for kind, count in verification["by_kind"].items())
        lines += [
            "",
            f"**Verification**: {verification['cases']} cases ({kinds})"
            + (f", in [`{verification['file']}`]({verification['file']})." if "file" in verification else "."),
        ]
        if entry["related"]:
            lines += ["", "Related: " + ", ".join(f"`{r}`" for r in entry["related"])]
        if entry.get("changes"):
            lines += ["", "**History**", ""]
            for change in entry["changes"]:
                refs = ", ".join(f"[#{ref['number']}]({ref['url']})" for ref in change["references"])
                lines.append(
                    f"- {change['date']} · {change['version']} · {change['kind']} · {change['summary']}"
                    + (f" ({refs})" if refs else "")
                )
    lines += [
        "",
        "## Changes and errata",
        "",
        "Every change to a calculation is recorded in [CHANGELOG.md](CHANGELOG.md); confirmed errors and their "
        "fixes also in [ERRATA.md](ERRATA.md).",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or check the CalcBasis capability catalog.")
    parser.add_argument("--pack", action="append", default=[], help="Python module of a domain pack to import")
    parser.add_argument("--cases", help="directory of verification cases (YAML)")
    parser.add_argument("--json", dest="json_path", default="catalog.json")
    parser.add_argument("--markdown", dest="markdown_path", default="CATALOG.md")
    parser.add_argument("--changelog", dest="changelog_path", default="CHANGELOG.md")
    parser.add_argument("--lock", dest="lock_path", default="catalog.lock.json")
    parser.add_argument(
        "--accept",
        action="append",
        default=[],
        metavar="ID",
        help="accept a changed definition of this calculation without a new version (results must be unaffected)",
    )
    parser.add_argument("--check", action="store_true", help="fail if the files on disk are out of date")
    args = parser.parse_args(argv)

    presentation: dict[str, Any] = {"groups": {}, "calculations": {}}
    changes: dict[str, list[dict[str, Any]]] = {}
    planned_source = None
    for name in args.pack:
        module = importlib.import_module(name)
        extra = getattr(module, "CATALOG_PRESENTATION", None)
        if extra:
            presentation["groups"].update(extra.get("groups", {}))
            presentation["calculations"].update(extra.get("calculations", {}))
        changes.update(getattr(module, "CATALOG_CHANGES", {}))
        planned_module = getattr(module, "planned", None)
        if planned_module is not None and planned_source is None:
            planned_source = _source_file(planned_module)
    cases = None
    if args.cases:
        from . import validation

        cases = validation.load_cases(args.cases)
    catalog = build(
        cases=cases,
        cases_root=Path.cwd(),
        presentation=presentation,
        planned_source=planned_source,
        changes=changes,
    )
    found = problems(catalog)
    lock = finish(catalog)
    lock_path, changelog_path = Path(args.lock_path), Path(args.changelog_path)
    try:
        old_lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old_lock = {}
    unchanged_version = changelog.lock_problems(old_lock, lock, set(args.accept))
    found += unchanged_version
    changelog_text = changelog.render_markdown(changes)
    for problem in found:
        print(f"CATALOG  {problem}")
    json_path, markdown_path = Path(args.json_path), Path(args.markdown_path)
    stale = []
    if args.check:
        try:
            on_disk = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            on_disk = None
        if on_disk is None or without_dates(on_disk) != without_dates(catalog):
            stale.append(str(json_path))
        if not markdown_path.exists() or markdown_path.read_text(encoding="utf-8") != render_markdown(catalog):
            stale.append(str(markdown_path))
        if not changelog_path.exists() or changelog_path.read_text(encoding="utf-8") != changelog_text:
            stale.append(str(changelog_path))
        if old_lock != lock and not unchanged_version:
            stale.append(str(lock_path))
    else:
        if not unchanged_version:
            lock_path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        changelog_path.write_text(changelog_text, encoding="utf-8")
        json_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        markdown_path.write_text(render_markdown(catalog), encoding="utf-8")
        print(f"wrote {json_path}")
        print(f"wrote {markdown_path}, {changelog_path}" + ("" if unchanged_version else f", {lock_path}"))
    for path in stale:
        print(f"CATALOG  {path} is out of date. Regenerate it with: python -m calcbasis.catalog "
              + " ".join(f"--pack {m}" for m in args.pack) + (f" --cases {args.cases}" if args.cases else ""))  # fmt: skip
    counts = catalog["counts"]
    print(
        f"{counts['available']} available, {counts['hosted']} hosted only, {counts['planned']} planned, "
        f"{len(found)} problem(s)."
    )
    return 1 if found or stale else 0


if __name__ == "__main__":
    sys.exit(main())
