"""mechanical/Y-9401 — gauge repeatability and reproducibility (GR&R)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import VARIANCE, scope_error

CALC_ID = "mechanical/Y-9401"


def _formula(v, ctx):
    cells: dict[tuple[int, int], list[float]] = {}
    for row in v["readings"]:
        cells.setdefault((int(row["part"]), int(row["operator"])), []).append(row["value"])
    parts, people = sorted({p for p, _ in cells}), sorted({o for _, o in cells})
    n, m = len(parts), len(people)
    repeats = {len(c) for c in cells.values()}
    if n < 2 or m < 2 or len(cells) != n * m or len(repeats) != 1 or min(repeats) < 2:
        raise scope_error(
            CALC_ID,
            "the study is not complete.",
            "Take at least 2 parts, 2 operators and 2 readings each, the same number in every combination.",
        )
    r = repeats.pop()
    # deviations from the first reading keep the digits of large values
    base = v["readings"][0]["value"]
    data = {key: [x - base for x in c] for key, c in cells.items()}
    cell = {key: math.fsum(c) / r for key, c in data.items()}
    by_part = {p: math.fsum(cell[p, o] for o in people) / m for p in parts}
    by_person = {o: math.fsum(cell[p, o] for p in parts) / n for o in people}
    mean = math.fsum(by_part.values()) / n
    ms_part = m * r * math.fsum((x - mean) ** 2 for x in by_part.values()) / (n - 1)
    ms_person = n * r * math.fsum((x - mean) ** 2 for x in by_person.values()) / (m - 1)
    mixed = math.fsum((cell[p, o] - by_part[p] - by_person[o] + mean) ** 2 for p in parts for o in people)
    ms_mixed = r * mixed / ((n - 1) * (m - 1))
    ms_error = math.fsum((x - cell[key]) ** 2 for key, c in data.items() for x in c) / (n * m * (r - 1))
    interaction = max(0.0, (ms_mixed - ms_error) / r)
    person = max(0.0, (ms_person - ms_mixed) / (n * r))
    part = max(0.0, (ms_part - ms_mixed) / (m * r))
    gauge = ms_error + interaction + person
    total = gauge + part
    if total <= 0.0 or gauge <= 0.0:
        raise scope_error(CALC_ID, "the readings do not vary.", "The gauge is too coarse for this study.")
    if part == 0.0:
        ctx.warn("parts_alike", "The parts differ no more than the readings: choose parts over the whole range.")
    out = {
        "repeatability": math.sqrt(ms_error),
        "reproducibility": math.sqrt(interaction + person),
        "gauge_deviation": math.sqrt(gauge),
        "part_deviation": math.sqrt(part),
        "total_deviation": math.sqrt(total),
        "gauge_share": 100.0 * math.sqrt(gauge / total),
        "categories": math.floor(math.sqrt(2.0 * part / gauge)),
    }
    if v["tolerance"] is not None:
        out["tolerance_share"] = 100.0 * v["coverage"] * math.sqrt(gauge) / v["tolerance"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gauge repeatability and reproducibility (GR&R)",
        version="1.0.0",
        summary="Repeatability, reproducibility and part variation from repeated measurements of several parts by several operators by analysis of variance, as shares of the total variation and of the tolerance.",
        keywords=(
            "gauge R&R",
            "GR&R",
            "measurement system analysis",
            "MSA",
            "repeatability",
            "reproducibility",
            "量具重复性",
            "再现性",
            "测量系统分析",
            "方差分析",
        ),
        inputs=(
            Param(
                "readings",
                "All readings. Every operator measures every part equally often.",
                kind="table",
                fields=(
                    Param("part", "Number of the part.", symbol="i", hard_min=1.0, whole=True),
                    Param("operator", "Number of the operator.", symbol="j", hard_min=1.0, whole=True),
                    Param("value", "Reading.", symbol="x_ijk"),
                ),
                min_rows=8,
                max_rows=400,
            ),
            Param(
                "tolerance",
                "Width of the tolerance in the unit of the readings.",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "coverage",
                "Number of standard deviations set against the tolerance.",
                symbol="k_T",
                required=False,
                default=6.0,
                default_reason="99.7 % of the readings",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("repeatability", "Standard deviation of one operator on one part.", "1", "σ_r"),
            Output("reproducibility", "Standard deviation between operators with the interaction.", "1", "σ_o"),
            Output("gauge_deviation", "Standard deviation of the measurement.", "1", "σ_g"),
            Output("part_deviation", "Standard deviation of the parts.", "1", "σ_P"),
            Output("total_deviation", "Standard deviation of all.", "1", "σ_t"),
            Output("gauge_share", "Gauge over total deviation.", "percent", "p_g"),
            Output("tolerance_share", "Gauge spread over the tolerance.", "percent", "p_T"),
            Output("categories", "Number of classes of parts that the gauge can tell apart.", "1", "n_c"),
        ),
        formulas=(
            "σ_r² = MS_e, σ_oP² = (MS_oP − MS_e)/r",
            "σ_o² = σ_oP² + (MS_o − MS_oP)/(n·r)",
            "σ_P² = (MS_P − MS_oP)/(m·r), σ_g² = σ_r² + σ_o²",
            "p_g = σ_g/σ_t, p_T = k_T·σ_g/T, n_c = ⌊√2·σ_P/σ_g⌋",
        ),
        assumptions=(
            "Parts and operators are random samples; readings were taken in random order without knowing earlier ones.",
            "Negative estimates of a variance are set to zero. The interaction is always kept in the model.",
        ),
        limitations=(
            "Few operators give a rough value of the reproducibility.",
            "Software that drops a small interaction gives slightly different numbers.",
            "Bias and linearity of the gauge are separate checks.",
        ),
        sources=(VARIANCE,),
        related=(
            "mechanical/M-1013",
            "mechanical/Y-9402",
            "mechanical/Y-9301",
        ),
        formula=_formula,
    )
)
