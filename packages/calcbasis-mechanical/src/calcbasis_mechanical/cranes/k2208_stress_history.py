"""mechanical/K-2208 — equivalent stress range of a crane member from its load history."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/K-2208"


def _formula(v, ctx):
    slope = v["slope"]
    rows = [(r["share"] / 100.0, r["stress_range"], r["repeats"]) for r in v["history"]]
    whole = sum(share for share, _, _ in rows)
    if whole > 1.0 + 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the shares add up to more than 100 %.",
            hint="Each share is a part of all lifts. Put several stress ranges of one lift into repeats.",
        )
    lifts = v["lifts"]
    cycles = sum(share * lifts * n for share, _, n in rows)
    top = max(s for _, s, _ in rows)
    factor = sum(share * lifts * n * (s / top) ** slope for share, s, n in rows) / cycles
    even = top * factor ** (1.0 / slope)
    at_two = even * (cycles / 2.0e6) ** (1.0 / slope)
    result = {
        "stress_cycles": cycles,
        "largest_range": top,
        "spectrum_factor": factor,
        "equivalent_range": even,
        "range_two_million": at_two,
        "lifts_covered": 100.0 * whole,
    }
    if v["detail_range"] is not None:
        limit = v["detail_range"] / v["safety"]
        result["utilization"] = 100.0 * at_two / limit
        result["damage"] = (at_two / limit) ** slope
        result["allowed_lifts"] = lifts / result["damage"]
        if at_two > limit * (1.0 + 1e-9):
            ctx.warn("fatigue_life_short", "The detail does not reach the planned number of lifts.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane member: equivalent stress range",
        version="1.0.0",
        summary="Number of stress cycles, spectrum factor and equivalent stress range of a detail in a crane from its lifts and load history, with the lifts that a fatigue detail can take.",
        keywords=(
            "crane fatigue load spectrum",
            "equivalent stress range",
            "stress history crane",
            "Miner rule crane",
            "起重机 疲劳 等效应力幅",
            "应力循环次数 工作级别",
            "应力谱系数 起重机",
        ),
        inputs=(
            positive("lifts", "Lifting cycles in the planned life of the crane.", None, "C"),
            Param(
                "history",
                "Groups of lifts, each with its stress range at the detail.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "share",
                        "Share of all lifts.",
                        unit="percent",
                        symbol="p_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=100.0,
                    ),
                    Param(
                        "stress_range",
                        "Stress range at the detail.",
                        unit="MPa",
                        symbol="Δσ_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "repeats",
                        "How often this range occurs in one lift, for example once for each trolley wheel.",
                        symbol="n_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "slope",
                "Slope of the fatigue curve.",
                symbol="m",
                default=3.0,
                default_reason="usual for welded details",
                hard_min=1.0,
                hard_max=15.0,
            ),
            positive(
                "detail_range",
                "Fatigue strength of the detail at two million cycles, from your code.",
                "MPa",
                "Δσ_C",
                required=False,
            ),
            Param(
                "safety",
                "Safety factor on this strength.",
                symbol="γ",
                default=1.0,
                default_reason="no reduction",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("stress_cycles", "Stress cycles at the detail.", "1", "N"),
            Output("largest_range", "Largest stress range.", "MPa", "Δσ_max"),
            Output("spectrum_factor", "Spectrum factor. One: every cycle is a full one.", "1", "k_m"),
            Output("equivalent_range", "Equivalent stress range for the same number of cycles.", "MPa", "Δσ_e"),
            Output("range_two_million", "Equivalent stress range for two million cycles.", "MPa", "Δσ_E2"),
            Output("lifts_covered", "Share of the lifts in the table.", "percent", "p"),
            Output("utilization", "Equivalent stress range over the strength.", "percent", "U"),
            Output("damage", "Damage sum.", "1", "D"),
            Output("allowed_lifts", "Lifts until the damage sum reaches one.", "1", "C_max"),
        ),
        formulas=(
            "N = C·Σ p_i·n_i",
            "k_m = Σ p_i·n_i·(Δσ_i/Δσ_max)^m/Σ p_i·n_i",
            "Δσ_e = Δσ_max·k_m^(1/m)",
            "Δσ_E2 = Δσ_e·(N/2·10⁶)^(1/m)",
            "D = (γ·Δσ_E2/Δσ_C)^m, U = γ·Δσ_E2/Δσ_C, C_max = C/D",
        ),
        assumptions=(
            "Damage adds up linearly, and one straight fatigue curve without a limit counts for all cycles. This is on the safe side for small ranges.",
            "Lifts that are missing in the table cause no damage.",
        ),
        limitations=(
            "The page gives no fatigue strength. Take it from the detail table of your crane code.",
            "Shear stress and the effect of the mean stress are not covered.",
        ),
        sources=(
            Source(
                title="Linear damage sum with a fatigue curve of one slope",
                license_status="own_derivation",
                note="Damage of each group added and turned into one stress range, derived for this page.",
            ),
        ),
        related=("mechanical/K-1001", "mechanical/K-2201", "mechanical/K-2101", "mechanical/K-3007"),
        formula=_formula,
    )
)
