"""mechanical/N-4206 — effective flow area of gaps in parallel and in series."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, NISTIR_4551
from ._smoke import AIR, COEFFICIENT, gap_flow, series

CALC_ID = "mechanical/N-4206"


def _formula(v, ctx):
    barriers: dict[int, float] = {}
    for row in v["gaps"]:
        key = int(row["barrier"])
        barriers[key] = barriers.get(key, 0.0) + row["count"] * row["area"]
    area, tight = series(*barriers.values()), min(barriers.values())
    share = (area / tight) ** 2
    out = {"effective_area": area, "tightest_area": tight, "tightest_share": share, "barriers": len(barriers)}
    if v["pressure"] is not None:
        out["air_flow"] = 3600.0 * gap_flow(v["flow_coefficient"], area, v["pressure"], v["air_density"])
        out["tightest_pressure"] = share * v["pressure"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective flow area of gaps in parallel and in series (NBS Handbook 141)",
        version="1.0.0",
        summary=(
            "Area of a single opening that passes the same air as a system of gaps side by side and one behind "
            "the other, with the air flow and the share of the pressure that the tightest barrier takes."
        ),
        keywords=(
            "effective flow area",
            "parallel leakage paths",
            "series leakage paths",
            "smoke control flow network",
            "equivalent leakage area",
            "有效流通面积",
            "并联缝隙",
            "串联缝隙",
            "等效漏风面积",
            "有效漏风面积",
        ),
        inputs=(
            Param(
                "gaps",
                "Gaps along the way of the air. Gaps with the same barrier number lie side by side; the barriers lie one behind the other.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param("barrier", "Number of the barrier.", symbol="k_j", hard_min=1.0, hard_max=1000.0, whole=True),
                    Param("area", "Area of the gap.", unit="m**2", symbol="A_j", hard_min=0.0, hard_min_exclusive=True),
                    Param("count", "Number of these gaps.", symbol="n_j", hard_min=1.0, hard_max=10000.0, whole=True),
                ),
            ),
            Param(
                "pressure",
                "Pressure across all barriers together.",
                unit="Pa",
                symbol="Δp",
                hard_min=0.0,
                required=False,
            ),
            COEFFICIENT,
            AIR,
        ),
        outputs=(
            Output("effective_area", "Effective area of the system.", "m**2", "A_e"),
            Output("tightest_area", "Area of the tightest barrier.", "m**2", "A_t"),
            Output("tightest_share", "Share of the pressure at the tightest barrier.", "1", "x_t"),
            Output("barriers", "Number of barriers.", "1", "n_k"),
            Output("air_flow", "Air flow through the system.", "m**3/h", "L"),
            Output("tightest_pressure", "Pressure across the tightest barrier.", "Pa", "Δp_t"),
        ),
        formulas=(
            "A_k = Σ n_j·A_j of the gaps in barrier k",
            "A_e = (Σ 1/A_k²)^(−1/2)",
            "A_t = min A_k",
            "x_t = (A_e/A_t)², Δp_t = x_t·Δp",
            "L = 3600·C·A_e·√(2·Δp/ρ)",
        ),
        assumptions=(
            "All gaps have the same flow coefficient and the air has one temperature.",
            "Between two barriers the air comes to rest and has one pressure.",
        ),
        limitations=(
            "A path that skips a barrier cannot be entered. Combine such a system step by step.",
            (
                "Smoke of 38 °C in one of two gaps changes the area by 2 % only, hot gases of 538 °C by about 25 % "
                "(NISTIR 4551)."
            ),
            "The handbook is from 1983. The current NFPA 92 has to be bought and was not compared.",
        ),
        sources=(
            NBS_141,
            NISTIR_4551,
        ),
        related=(
            "mechanical/N-4205",
            "mechanical/N-4207",
            "mechanical/N-4209",
        ),
        formula=_formula,
    )
)
