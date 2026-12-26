"""Rewrite the counts in README.md from catalog.json.

Run from the repository root: python scripts/update_readme_counts.py
Every group of the catalog must be listed in one of the README's area tables; a missing one is an error.
"""

import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
ROW = re.compile(r"^\| (\[[^\]]+\]\(https://calcbasis\.com/calculations/mechanical/([a-z0-9-]+)/\)) \|.*$")


def main() -> None:
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    calculations = catalog["calculations"]
    per_group: dict[str, Counter] = defaultdict(Counter)
    kinds: Counter = Counter()
    for calc in calculations:
        per_group[calc["group"]]["open" if calc["availability"] == "available" else "hosted"] += 1
        kinds.update((calc.get("verification") or {}).get("by_kind", {}))
    listed: set[str] = set()

    def area(match: re.Match) -> str:
        block = match.group(0)
        slugs = [m.group(2) for line in block.splitlines() if (m := ROW.match(line))]
        if not slugs:
            return block
        listed.update(slugs)
        n_open = sum(per_group[s]["open"] for s in slugs)
        n_hosted = sum(per_group[s]["hosted"] for s in slugs)
        lines = []
        for line in block.splitlines():
            if row := ROW.match(line):
                counts = per_group[row.group(2)]
                cells = [counts["open"]] + ([counts["hosted"]] if n_hosted else [])
                line = f"| {row.group(1)} | " + " | ".join(str(c or "–") for c in cells) + " |"
            elif line.startswith("| Group |"):
                line = "| Group | Open | Hosted |" if n_hosted else "| Group | Open |"
            elif line.startswith("| --- |"):
                line = "| --- | ---: | ---: |" if n_hosted else "| --- | ---: |"
            elif line.startswith("<summary>"):
                counts = f"{n_open} open" + (f", {n_hosted} hosted" if n_hosted else "")
                line = re.sub(r"\d+ open(, \d+ hosted)?", counts, line)
            lines.append(line)
        return "\n".join(lines)

    text = README.read_text(encoding="utf-8")
    text = re.sub(r"<details[^>]*>\n<summary>.*?</details>", area, text, flags=re.S)
    if missing := sorted(set(per_group) - listed):
        sys.exit(f"README.md lists no row for these groups: {', '.join(missing)}")

    n_open = sum(c["open"] for c in per_group.values())
    n_hosted = sum(c["hosted"] for c in per_group.values())
    errata = len(re.findall(r"^\| E-\d+", (ROOT / "ERRATA.md").read_text(encoding="utf-8").split("<!--")[0], re.M))
    for pattern, new in [
        (r"Numbers from the catalog on \d{4}-\d\d-\d\d", f"Numbers from the catalog on {date.today()}"),
        (
            r"\| \*\*Calculations\*\* \|.*",
            f"| **Calculations** | **{n_open + n_hosted:,}** in total: {n_open:,} open source, "
            f"{n_hosted:,} closed source in the hosted service |",
        ),
        (
            r"\| \*\*Verification cases\*\* \|.*",
            f"| **Verification cases** | **{sum(kinds.values()):,}**: {kinds['published']:,} from published literature, "
            f"{kinds['hand_calculation']:,} hand calculations, {kinds['cross_check']:,} cross-checks, "
            f"{kinds['boundary']:,} boundary and {kinds['reject']:,} reject cases |",
        ),
        (r"\| \*\*Errata\*\* \| \d+", f"| **Errata** | {errata}"),
        (r"runs the [\d,]+ open calculations", f"runs the {n_open:,} open calculations"),
    ]:
        text, n = re.subn(pattern, new, text)
        if n != 1:
            sys.exit(f"README.md: expected one match for {pattern!r}, found {n}")
    README.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
