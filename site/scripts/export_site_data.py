"""Write the data the website is built from that is not already in catalog.json.

For every open-source calculation this lists its verification cases and runs the
featured case through the engine, so the numbers on a calculation page are the
engine's own. It also parses ERRATA.md and writes short-id redirects: rules in _redirects up to
MAX_RULES, and all of them as a list from which short-id-pages.mjs writes small redirect pages.

Run from the repository root:  uv run python site/scripts/export_site_data.py
Output (not committed):         site/src/data/generated.json, site/src/data/calculators.json, site/public/_redirects
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import calcbasis_mechanical  # noqa: F401  (registers the pack)
import export_calculators
from calcbasis import api, editions, validation
from calcbasis.model import Source
from calcbasis.registry import default_registry
from calcbasis_mechanical.pinyin import PINYIN
from calcbasis_mechanical.search_terms import SYNONYMS

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
# Cloudflare refuses a deploy with more than 2000 static rules in _redirects.
MAX_RULES = 1900


def run_featured(case: validation.Case) -> dict:
    data = case.data
    result = api.run_calculation(
        case.calculation,
        data.get("inputs", {}),
        output_units=data.get("output_units"),
        calculation_version=data.get("calculation_version"),
    )
    outcome = validation.run_case(case)
    if result["status"] != "ok" or not outcome.passed:
        raise SystemExit(f"featured case {case.id} does not pass: {outcome.messages}")
    return {
        "id": case.id,
        "title": case.title,
        "kind": case.kind,
        "source": " ".join(str(data.get("source", "")).split()),
        "inputs": result["inputs"],
        "defaults_used": result.get("defaults_used", []),
        "results": result["results"],
        "intermediates": result["intermediates"],
        "warnings": result.get("warnings", []),
        "expected": (data.get("expect") or {}).get("results") or {},
    }


def errata() -> list[dict]:
    rows = []
    # The file ends with a commented-out template row; a comment is never an erratum.
    text = re.sub(r"<!--.*?-->", "", (ROOT / "ERRATA.md").read_text(encoding="utf-8"), flags=re.S)
    for line in text.splitlines():
        if not line.startswith("| E-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8:
            continue
        keys = ["id", "date", "calculation", "affected", "fixed_in", "description", "effect", "reported_by"]
        rows.append(dict(zip(keys, cells, strict=False)))
    return rows


def article_runs(collection: str) -> dict:
    """Run the calculations each article quotes (src/content/<collection>/<slug>.runs.json), so its numbers are the engine's.

    An input {"from": "<run>.<output>"} takes a result of an earlier run of the same file."""
    out: dict[str, dict] = {}
    for path in sorted((SITE / "src" / "content" / collection).glob("*.runs.json")):
        slug = path.name.removesuffix(".runs.json")
        out[slug] = {}
        for name, run in json.loads(path.read_text(encoding="utf-8")).items():
            inputs = {}
            for key, value in run["inputs"].items():
                if isinstance(value, dict) and "from" in value:
                    earlier, output = value["from"].split(".")
                    taken = out[slug][earlier]["results"][output]
                    value = {"value": taken["value"], "unit": taken["unit"]}
                inputs[key] = value
            result = api.run_calculation(run["calculation"], inputs)
            if result["status"] != "ok":
                raise SystemExit(f"{collection} {slug}: run {name!r} failed: {result.get('error')}")
            out[slug][name] = {
                "calculation": run["calculation"],
                "version": result.get("calculation_version"),
                "inputs": result["inputs"],
                "results": result["results"],
                "intermediates": result["intermediates"],
                "warnings": result.get("warnings", []),
            }
    return out


def edition_notices(closed: list[dict]) -> dict[str, dict]:
    """Calculations that follow an old edition of a standard, with the notice their page and the lists show."""
    fields = Source.__dataclass_fields__
    sources = {c.id: c.sources for c in default_registry.latest()}
    for calc in closed:
        sources[calc["id"]] = [Source(**{k: v for k, v in s.items() if k in fields}) for s in calc.get("sources", [])]
    notices = {calc_id: editions.source_notice(cited) for calc_id, cited in sorted(sources.items())}
    for entry in default_registry.planned():  # hosted, without an exported description: only the titles are known
        if entry.id not in notices and entry.methods:
            notices[entry.id] = editions.notice(entry.methods)
    return {calc_id: notice for calc_id, notice in notices.items() if notice}


def main() -> int:
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    cases = validation.load_cases(ROOT / "validation")
    by_calc: dict[str, list[validation.Case]] = {}
    for case in cases:
        by_calc.setdefault(case.calculation, []).append(case)

    # Closed calculations get a read-only page when their public description has been exported.
    closed_file = SITE / "src" / "data" / "closed-catalog.json"
    closed = json.loads(closed_file.read_text(encoding="utf-8"))["calculations"]
    closed_pages = {c["id"] for c in closed}

    out: dict[str, dict] = {}
    redirects: list[tuple[str, str]] = []
    for calc in catalog["calculations"]:
        domain, short = calc["id"].split("/")
        short_slug = short.lower()
        has_page = calc["availability"] == "available" or calc["id"] in closed_pages
        if has_page and calc["slug"] != short_slug:
            redirects.append((f"/calculations/{domain}/{short_slug}/", f"/calculations/{domain}/{calc['slug']}/"))
        if calc["availability"] != "available":
            continue
        mine = by_calc.get(calc["id"], [])
        featured = next((c for c in mine if c.id == calc.get("featured_case")), None)
        if featured is None:
            raise SystemExit(f"{calc['id']}: featured_case {calc.get('featured_case')!r} not found")
        out[calc["id"]] = {
            "cases": [
                {
                    "id": c.id,
                    "title": c.title or re.sub(r"[_-]", " ", str(c.data.get("expect_error", ""))),
                    "kind": c.kind,
                }
                for c in mine
            ],
            "featured": run_featured(featured),
        }

    # Search keywords (English and Chinese) live with the calculation code, not in catalog.json.
    keywords = {c.id: list(c.keywords) for c in [*default_registry.latest(), *default_registry.planned()] if c.keywords}

    (SITE / "src" / "data").mkdir(parents=True, exist_ok=True)
    (SITE / "src" / "data" / "generated.json").write_text(
        json.dumps(
            {
                "calculations": out,
                "editions": edition_notices(closed),
                "errata": errata(),
                "notes": article_runs("notes"),
                "comparisons": article_runs("compare"),
                "keywords": keywords,
                "search_terms": {"synonyms": SYNONYMS, "pinyin": PINYIN.strip()},
                "short_id_pages": redirects,
            },
            ensure_ascii=False,
            indent=1,
        )
        + "\n",
        encoding="utf-8",
    )
    rules = [f"{source} {target} 301" for source, target in redirects[:MAX_RULES]]
    (SITE / "public" / "_redirects").write_text("\n".join(rules) + "\n", encoding="utf-8")
    compared = export_calculators.write(SITE, catalog, by_calc)
    print(
        f"site data: {len(out)} calculations, {len(rules)} redirect rules, {len(redirects)} redirect pages, "
        f"{compared} cases for the page calculators"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
