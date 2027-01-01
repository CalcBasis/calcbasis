"""Public change history of calculations (PRD section 12: public errata and change log).

Every calculation carries its own history, so that a user can see when a formula, a default, a limit
or a result changed, why, and who reported it. A domain pack supplies the history in a module
attribute ``CATALOG_CHANGES``::

    {"mechanical/B-01": [
        {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release.", "pr": 3},
        {"version": "1.0.1", "date": "2027-01-10", "kind": "correction", "summary": "...",
         "reason": "...", "effect_on_results": "...", "erratum": "E-0001", "issue": 41, "pr": 42,
         "reported_by": "@someone"},
    ]}

Entries are listed oldest first. ``kind`` is one of :data:`KINDS`. The catalog generator copies the
history into ``catalog.json`` (newest first), writes ``CHANGELOG.md`` from it and refuses a calculation
whose current version has no entry.

A second guard is the definition fingerprint in ``catalog.lock.json``: a hash of what a calculation
accepts, returns and computes. If the fingerprint changes while the version stays the same, the catalog
check fails until the version is bumped (and an entry is added) or the change is explicitly accepted as
one that cannot alter results.
"""

from __future__ import annotations

import ast
import datetime
import hashlib
import inspect
import json
import re
from typing import Any

REPOSITORY_URL = "https://github.com/CalcBasis/calcbasis"

KINDS = {
    "added": "First release of the calculation.",
    "correction": "A confirmed error was fixed. Results differ from the affected versions; see ERRATA.md.",
    "change": "The method, a formula, a default or a limit changed without the old one being an error. "
    "Results or the accepted range differ.",
    "verification": "Verification cases were added or tightened. Results are unchanged.",
    "maintenance": "Code or wording was reorganised. Results are unchanged.",
}
# Kinds that alter what a caller gets: they need a new version, a reason and the effect on results.
_ALTERING = ("correction", "change")
_VERSION = re.compile(r"^\d+\.\d+\.\d+$")
_ERRATUM = re.compile(r"^E-\d{4}$")
_KEYS = {
    "version", "date", "kind", "summary", "reason", "effect_on_results", "erratum", "pr", "issue", "reported_by",
}  # fmt: skip

# Changes to the engine and the service that affect every calculation. Oldest first.
ENGINE_CHANGES: list[dict[str, Any]] = [
    {
        "date": "2026-12-14",
        "summary": "First release of the engine: unit checking at the boundary, hard and soft applicability "
        "limits, documented defaults, result_hash, and verification cases run in CI.",
        "pr": 3,
    },
    {"date": "2026-12-14", "summary": "Table-type inputs (lists of rows, for example weld segments).", "pr": 6},
    {
        "date": "2026-12-14",
        "summary": "Public capability catalog (CATALOG.md and catalog.json), generated from the code and checked "
        "in CI. Closed-source calculations are listed with what they do and their methods.",
        "pr": 9,
    },
    {
        "date": "2026-12-14",
        "summary": "Calculations that are not released yet are no longer returned by search, describe or run.",
        "pr": 12,
    },
    {
        "date": "2026-12-14",
        "summary": "report_issue: an agent can report a suspected error as a public issue. A contact, if given, "
        "is stored privately and never published.",
        "pr": 17,
    },
    {
        "date": "2026-12-14",
        "summary": "catalog.json schema 2: groups, permanent URL slugs, guidance, LaTeX formulas, featured cases.",
        "pr": 24,
    },
    {
        "date": "2026-12-15",
        "summary": "review_status of calculations without a named reviewer is now community_verification "
        "(was pending_engineering_review). Results are unchanged.",
        "reason": "Calculations are verified by public test cases and by reports from users; no separate "
        "engineering review step is planned.",
        "pr": 34,
    },
    {
        "date": "2026-12-15",
        "summary": "Public change history: every calculation lists its changes in catalog.json, CHANGELOG.md is "
        "generated from them, and CI refuses a calculation whose definition changed without a new version.",
        "pr": 37,
    },
    {
        "date": "2026-12-15",
        "summary": "search_calculations ranks results: names, keywords and standard designations count most, rare "
        "words more than common ones. It corrects one-letter typos, knows synonyms (water hammer = surge, "
        "hoop = circumferential stress), treats B31.3, b31-3 and ASME B31.3 as the same standard, splits Chinese "
        "queries into known terms, and can filter by group or standard. Each result says why it matched and "
        "lists related calculations; hosted-only calculations are found too. catalog.json gives every "
        "calculation its keywords and a Chinese name (name_zh).",
        "pr": 124,
    },
    {
        "date": "2026-12-16",
        "summary": "A refused run_calculation call now reports every problem with the inputs at once (unknown "
        "names, wrong types or units, missing required inputs) in details.problems, instead of the first only. "
        "search_calculations can page with offset and next_offset, reports strong_matches (matches in the id, "
        "the name, a keyword or a standard) next to total_matches, and finds standards by the organisation "
        "alone (VDI, ASME).",
        "reason": "A test of the hosted service: groups of more than 50 calculations could not be listed, a "
        "search for VDI found nothing, and a wrong type hid a missing input.",
    },
    {
        "date": "2026-12-16",
        "summary": "Inputs that count things (bolts, shear planes, friction surfaces) can be declared as whole "
        "numbers; a fractional value is refused. describe_calculation shows whole_number on such inputs. "
        "Dimensionless outputs are always reported with the unit 1; fourteen piping calculations returned an "
        "empty unit string for ratios and Mach numbers.",
        "reason": "A test of the hosted service: 1.5 shear planes or 2.5 bolts were accepted by several "
        "calculations, and the unit of a ratio was sometimes empty and sometimes 1.",
    },
    {
        "date": "2026-12-22",
        "summary": "A rotational speed given in 1/min, 1/s or Hz is read as revolutions per that time, and r/min and "
        "rev/min are accepted. Affects inputs in rpm (P-339, P-340, P-345, V-9603 and V-9605 so far); speeds given in rpm "
        "or rad/s were always right.",
        "reason": "The unit library takes a plain 1/min as radians, so 1500 1/min was read as 239 rpm without an "
        "error.",
        "pr": 451,
    },
    {
        "date": "2026-12-22",
        "summary": "A displacement can be given per revolution (cm3/rev, cc/rev, in3/rev) and means the volume itself. "
        "gpm, lpm and cfm are read as US gallons, litres and cubic feet per minute, and cm3, in3 and ft3 are accepted.",
        "reason": "Makers of hydraulic pumps and motors write displacement and flow this way; these spellings were "
        "refused or misread before.",
        "pr": 450,
    },
    {
        "date": "2026-12-22",
        "summary": "A frequency given as an angular frequency in rad/s is converted to Hz with the factor 2π, and "
        "convert_units does the same both ways: 10 rad/s is 1.59 Hz. Affects frequency inputs given in rad/s or deg/s "
        "(G-8110, G-8111, G-9403, G-9505, L-4201, P-507, P-628, P-629, V-6306, V-6307, V-8402 and "
        "V-8404 to V-8407); frequencies given in Hz, 1/s or rpm were always right.",
        "reason": "The unit library takes a radian as a pure number, so 10 rad/s was read as 10 Hz without an error.",
        "pr": 461,
    },
    {
        "date": "2026-12-23",
        "summary": "Inputs with more than 200 choices, such as the cities of a code, are described with the first 12 "
        "and the total. A name that is not in the list returns the closest ones.",
    },
    {
        "date": "2026-12-23",
        "summary": "Calculations that follow an old edition of a standard are marked: edition_notice in "
        "describe_calculation and in every result, old_edition in search results, and a banner and a label on the "
        "website. They are for reference only; where only part of the standards cited is old, the notice says so. "
        "First-generation Eurocodes, still in force, get a softer notice. No result changes.",
    },
    {
        "date": "2026-12-25",
        "summary": "search_calculations understands Chinese typed with wrong characters that sound right "
        "(焊逢 for 焊缝) and pinyin (luoshuan for 螺栓), and reports what it read in spelling_corrections. "
        "The search box on the website does the same and knows the synonyms of the engine.",
        "reason": "Most Chinese is typed by sound: such slips led to unrelated calculations, and pinyin found nothing.",
    },
    {
        "date": "2026-12-26",
        "summary": "A feed can be given per revolution or per tooth (mm/rev, mm/r, in/rev, mm/tooth) and means the "
        "length itself, and convert_units does the same: 1 mm/turn is 1 mm. ipr, ipt, ipm and sfm are understood. "
        "A length per turn was refused before, except mm/turn, which came out too small by the factor 2π in "
        "any length given that way.",
        "reason": "The unit library counts a turn as 2π.",
        "pr": 631,
    },
    {
        "date": "2026-12-26",
        "summary": "An input that a calculation does not have, but a related one does, is now answered with the id of "
        "that calculation. The example inputs of run_calculation now belong to the example id.",
        "reason": "The tool description showed a nut factor next to mechanical/B-02-long, which does not take one.",
        "issue": 678,
        "pr": 680,
    },
    {
        "date": "2026-12-26",
        "summary": "search_calculations puts a calculation higher when its name or one of its keywords says what the "
        "query says as a whole, not only when the words occur somewhere in its texts, and long queries are answered "
        "faster. describe_calculation and run_calculation accept an id without its pack and in any case (b-02-long "
        "for mechanical/B-02-long), and a choice in any case if only one choice fits. An unknown id is answered with "
        "the closest calculations instead of the first fifty ids. Results of calculations are unchanged.",
        "reason": "Among thousands of calculations, words from unrelated keywords added up to a good score.",
        "pr": 679,
    },
    {
        "date": "2026-12-28",
        "summary": "Version 0.1.0 of the packages calcbasis and calcbasis-mechanical. An installation without the "
        "closed-source calculations now answers a request for one of them with hosted_only and the address of the "
        "hosted service. Results of calculations are unchanged.",
        "reason": "The answer was unknown_calculation, with the same id as the suggestion.",
        "pr": 752,
    },
    {
        "date": "2027-01-01",
        "summary": 'The nominal diameter of a bolt, screw or other metric thread can be given as a thread size: "M12" '
        'means 12 mm, and "M12x1.5" also gives the pitch where the calculation takes one. Such inputs show '
        "also_accepts in describe_calculation. A pitch that the calculation would ignore or that contradicts the "
        "pitch input is refused. Results are unchanged, and so is the result_hash: M12 and 12 mm are the same input.",
        "reason": "Callers of the hosted service wrote M12 for a bolt diameter and were refused.",
        "pr": 758,
    },
]


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _valid_date(text: Any) -> bool:
    try:
        return isinstance(text, str) and datetime.date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def problems(calc_id: str, changes: list[dict[str, Any]], current_version: str | None) -> list[str]:
    """What is wrong with one calculation's history. ``current_version`` is None for catalog-only entries."""
    found: list[str] = []
    if current_version is not None and not changes:
        return [f"{calc_id}: no change history. Add an entry of kind 'added' to CATALOG_CHANGES"]
    previous: dict[str, Any] | None = None
    for number, change in enumerate(changes, start=1):
        where = f"{calc_id}: change {number}"
        unknown = set(change) - _KEYS
        if unknown:
            found.append(f"{where} has unknown keys {sorted(unknown)}")
        kind = change.get("kind")
        if kind not in KINDS:
            found.append(f"{where} has kind {kind!r}; use one of {', '.join(KINDS)}")
        if not _valid_date(change.get("date")):
            found.append(f"{where} needs a date as YYYY-MM-DD")
        if len(str(change.get("summary", ""))) < 10:
            found.append(f"{where} needs a summary")
        version = change.get("version")
        if current_version is not None and not (isinstance(version, str) and _VERSION.match(version)):
            found.append(f"{where} needs the version it applies to, as MAJOR.MINOR.PATCH")
            version = None
        if (number == 1) != (kind == "added"):
            found.append(f"{where}: exactly the first entry must be of kind 'added'")
        if kind in _ALTERING:
            for key in ("reason", "effect_on_results"):
                if not change.get(key):
                    found.append(f"{where} of kind {kind!r} needs {key!r}")
        if kind == "correction" and not _ERRATUM.match(str(change.get("erratum", ""))):
            found.append(f"{where} of kind 'correction' needs the erratum id from ERRATA.md, as E-0001")
        for key in ("pr", "issue"):
            if key in change and not (isinstance(change[key], int) and change[key] > 0):
                found.append(f"{where}: {key!r} must be the number of the pull request or issue")
        if previous is not None:
            if _valid_date(change.get("date")) and _valid_date(previous.get("date")):
                if change["date"] < previous["date"]:
                    found.append(f"{where} is dated before the entry above it; list entries oldest first")
            if version and previous.get("version"):
                older, newer = _version_key(previous["version"]), _version_key(version)
                if newer < older:
                    found.append(f"{where} has a lower version than the entry above it")
                elif kind in _ALTERING and newer == older:
                    found.append(
                        f"{where} of kind {kind!r} alters results or the accepted range, so it needs a new version"
                    )
        previous = change
    if current_version is not None and changes and changes[-1].get("version") != current_version:
        found.append(
            f"{calc_id}: the code is at version {current_version} but the newest change entry is for "
            f"{changes[-1].get('version')}. Add an entry to CATALOG_CHANGES for {current_version}"
        )
    return found


def _references(change: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    if "issue" in change:
        out.append({"type": "issue", "number": change["issue"], "url": f"{REPOSITORY_URL}/issues/{change['issue']}"})
    if "pr" in change:
        out.append({"type": "pull_request", "number": change["pr"], "url": f"{REPOSITORY_URL}/pull/{change['pr']}"})
    return out


def public(change: dict[str, Any]) -> dict[str, Any]:
    """One entry as it appears in catalog.json."""
    out = {key: change[key] for key in ("version", "date", "kind", "summary") if key in change}
    for key in ("reason", "effect_on_results", "erratum", "reported_by"):
        if change.get(key):
            out[key] = change[key]
    out["references"] = _references(change)
    return out


def history(changes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A calculation's history for catalog.json: newest first."""
    return [public(change) for change in reversed(changes)]


def fingerprint(calc: Any) -> str:
    """Hash of what a calculation accepts, returns and computes.

    It covers the inputs (names, units, choices, defaults, limits), the outputs (names, units), the
    formulas as text, the applicability checks, and the functions and constants of the module that defines
    the formula. Descriptions and other wording are left out, so that rewording does not need a new
    version. So is also_accepts, another way to write the same value. Helpers shared between calculations in other modules are not covered; the verification cases
    guard those.
    """

    def strip(item: dict[str, Any]) -> dict[str, Any]:
        out = {
            k: v
            for k, v in item.items()
            if k not in ("description", "default_reason", "range_reason", "hint", "also_accepts")
        }
        if "row_fields" in out:
            out["row_fields"] = [strip(row) for row in out["row_fields"]]
        return out

    spec = {
        "id": calc.id,
        "inputs": [strip(p.to_dict()) | ({"choices": list(p.choices)} if p.choices else {}) for p in calc.inputs],
        "outputs": [{"name": o.name, "unit": o.unit, "intermediate": o.intermediate} for o in calc.outputs],
        "formulas": list(calc.formulas),
        "checks": [{"id": c.id, "severity": c.severity} for c in calc.checks],
    }
    digest = hashlib.sha256(json.dumps(spec, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8"))
    digest.update(_code_text(calc.formula).encode("utf-8"))
    return digest.hexdigest()[:16]


def _code_text(function: Any) -> str:
    """Functions and plain constants of the module that defines ``function``, without layout or comments."""
    module = inspect.getmodule(function)
    try:
        source = inspect.getsource(module) if module is not None else inspect.getsource(function)
    except (OSError, TypeError):
        return ""
    lines = source.splitlines()
    keep: list[str] = []
    for node in ast.parse(source).body:
        is_function = isinstance(node, ast.FunctionDef)
        is_constant = isinstance(node, ast.Assign | ast.AnnAssign) and not isinstance(node.value, ast.Call)
        if is_function or is_constant:
            keep += lines[node.lineno - 1 : node.end_lineno]
    stripped = (line.strip() for line in keep)
    return "\n".join(line for line in stripped if line and not line.startswith("#"))


def lock_problems(old: dict[str, Any], new: dict[str, Any], accepted: set[str]) -> list[str]:
    """Calculations whose definition changed while their version stayed the same."""
    found = []
    for calc_id, entry in new.items():
        before = old.get(calc_id)
        if not before or calc_id in accepted:
            continue
        if before["version"] == entry["version"] and before["fingerprint"] != entry["fingerprint"]:
            found.append(
                f"{calc_id}: inputs, outputs, formulas or code changed but the version is still "
                f"{entry['version']}. Bump the version and add an entry to CATALOG_CHANGES. If the change cannot "
                f"alter any result or the accepted range, regenerate the catalog with --accept {calc_id}"
            )
    return found


def _links(change: dict[str, Any]) -> str:
    refs = [f"[#{ref['number']}]({ref['url']})" for ref in _references(change)]
    return f" ({', '.join(refs)})" if refs else ""


def render_markdown(per_calc: dict[str, list[dict[str, Any]]], engine: list[dict[str, Any]] | None = None) -> str:
    """CHANGELOG.md: all changes by date, newest first."""
    by_date: dict[str, list[str]] = {}
    for change in engine if engine is not None else ENGINE_CHANGES:
        line = f"- **Engine** · {change['summary']}"
        if change.get("reason"):
            line += f" Reason: {change['reason']}"
        by_date.setdefault(change["date"], []).append(line + _links(change))
    for calc_id in sorted(per_calc):
        for change in per_calc[calc_id]:
            version = f" {change['version']}" if change.get("version") else ""
            line = f"- `{calc_id}`{version} · {change['kind']} · {change['summary']}"
            if change.get("reason"):
                line += f" Reason: {change['reason']}"
            if change.get("effect_on_results"):
                line += f" Effect on results: {change['effect_on_results']}"
            if change.get("erratum"):
                line += f" Erratum {change['erratum']}."
            if change.get("reported_by"):
                line += f" Reported by {change['reported_by']}."
            by_date.setdefault(change["date"], []).append(line + _links(change))
    lines = [
        "# Changelog",
        "",
        "<!-- Generated by `python -m calcbasis.catalog` from the CATALOG_CHANGES tables of the packs and from "
        "calcbasis.changelog.ENGINE_CHANGES. Do not edit by hand; CI checks that it matches the code. -->",
        "",
        "Every change to a calculation is recorded here and in the `changes` list of its entry in "
        "[`catalog.json`](catalog.json): the version, the date, what changed and why, and the issue or pull "
        "request behind it. A result carries the calculation version it was computed with, so it can always be "
        "matched to an entry. Confirmed errors are also listed in [ERRATA.md](ERRATA.md).",
        "",
        "| Kind | Meaning |",
        "| --- | --- |",
        *(f"| `{kind}` | {meaning} |" for kind, meaning in KINDS.items()),
        "",
        "A calculation's version changes whenever a result or the accepted input range can change. CI compares "
        "a fingerprint of each calculation's inputs, outputs, formulas and code with `catalog.lock.json` and "
        "fails if it changed without a new version and an entry here.",
    ]
    for date in sorted(by_date, reverse=True):
        lines += ["", f"## {date}", "", *by_date[date]]
    return "\n".join(lines) + "\n"
