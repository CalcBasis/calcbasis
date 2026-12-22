"""mechanical/L-8008 — SPT liquefaction check and liquefaction index, GB/T 50011 4.3.4 and 4.3.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8008"
N0 = {"0.10g": 7.0, "0.15g": 10.0, "0.20g": 12.0, "0.30g": 16.0, "0.40g": 19.0}
BETA = {"1": 0.80, "2": 0.95, "3": 1.05}


def critical_blow_count(n0: float, beta: float, ds: float, dw: float, clay: float) -> float:
    """Expression (4.3.4): Ncr = N0 β [ln(0.6 ds + 1.5) − 0.1 dw] √(3/ρc), ρc not below 3."""
    return n0 * beta * (math.log(0.6 * ds + 1.5) - 0.1 * dw) * math.sqrt(3.0 / max(clay, 3.0))


def weight(mid_depth: float) -> float:
    """Wi: 10 m⁻¹ to 5 m, 0 at 20 m, linear between."""
    if mid_depth <= 5.0:
        return 10.0
    if mid_depth >= 20.0:
        return 0.0
    return 10.0 * (20.0 - mid_depth) / 15.0


def grade(index: float) -> float:
    if index <= 0.0:
        return 0.0
    if index <= 6.0:
        return 1.0
    return 2.0 if index <= 18.0 else 3.0


def _formula(v, ctx):
    n0, beta, dw = N0[v["design_acceleration"]], BETA[v["design_group"]], v["water_depth"]
    limit = float(v["check_depth"])
    total = 0.0
    liquefied = 0
    lines = []
    ncr_first = None
    for k, r in enumerate(v["points"], 1):
        ds = r["depth"]
        if ds > 20.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: point {k} at {ds:g} m is below 20 m.",
                            hint="Expression (4.3.4) covers points within 20 m of the ground surface.")  # fmt: skip
        ncr = critical_blow_count(n0, beta, ds, dw, r["clay_content"])
        if ncr_first is None:
            ncr_first = ncr
        n = r["blow_count"]
        if ds > limit:
            n = max(n, ncr)
        is_liq = n <= ncr
        liquefied += is_liq
        term = (1.0 - min(n, ncr) / ncr) * r["thickness"] * weight(r["mid_depth"]) if ncr > 0 else 0.0
        total += term
        lines.append(f"{ds:g} m: N = {r['blow_count']:g}, Ncr = {ncr:.2f}{' liquefies' if is_liq else ''}")
    ctx.warn("points", "; ".join(lines))
    g = grade(total)
    names = {0.0: "not liquefiable", 1.0: "slight", 2.0: "moderate", 3.0: "severe"}
    if liquefied:
        ctx.warn("liquefaction", f"{liquefied} point(s) liquefy; liquefaction grade {names[g]} (I_lE = {total:.2f}).")
    return {
        "liquefaction_index": total,
        "liquefaction_grade": g,
        "liquefied_points": float(liquefied),
        "critical_blow_count_first": ncr_first,
        "reference_blow_count": n0,
        "group_factor": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="SPT liquefaction check and liquefaction index (GB 50011)",
        version="1.0.0",
        summary=(
            "Critical SPT blow count Ncr = N0 β [ln(0.6ds + 1.5) − 0.1dw] √(3/ρc) for each test point within "
            "20 m, the liquefaction index I_lE = Σ(1 − Ni/Ncri) di Wi of a borehole and the liquefaction grade "
            "(slight, moderate, severe) by GB/T 50011-2010 (2024 edition) 4.3.4 and 4.3.5."
        ),
        keywords=(
            "GB 50011",
            "liquefaction",
            "SPT",
            "liquefaction index",
            "液化判别",
            "液化指数",
            "标准贯入锤击数临界值",
            "液化等级",
            "抗震",
        ),  # fmt: skip
        inputs=(
            Param(
                "design_acceleration",
                "Design basic acceleration: 0.10g, 0.15g, 0.20g, 0.30g or 0.40g.",
                kind="choice",
                choices=tuple(N0),
            ),  # fmt: skip
            Param("design_group", "Design earthquake group 1, 2 or 3.", kind="choice", choices=tuple(BETA)),
            Param("water_depth", "Groundwater depth.", unit="m", symbol="d_w", hard_min=0.0),
            Param(
                "points",
                "SPT points of one borehole, each with the soil thickness it represents.",
                kind="table",
                fields=(
                    Param("depth", "Depth of the SPT point.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param("blow_count", "Measured blow count (no rod-length correction).", unit="1", hard_min=0.0),
                    Param(
                        "clay_content",
                        "Clay content in percent (3 for sand or below 3).",
                        unit="1",
                        hard_min=0.0,
                        hard_max=100.0,
                    ),  # fmt: skip
                    Param("thickness", "Thickness di the point represents.", unit="m", hard_min=0.0),
                    Param("mid_depth", "Mid-depth of that layer, for Wi.", unit="m", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=60,
            ),
            Param(
                "check_depth",
                "Depth of the check: 20 m, or 15 m for buildings exempt by 4.2.1.",
                kind="choice",
                choices=("20", "15"),
                default="20",
                default_reason="4.3.4 sets 20 m; 15 m only for buildings of 4.2.1.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("liquefaction_index", "Liquefaction index of the borehole.", "1", "I_lE"),
            Output("liquefaction_grade", "Grade: 0 none, 1 slight, 2 moderate, 3 severe.", "1", "grade"),
            Output("liquefied_points", "Number of points with N ≤ Ncr.", "1", "n_liq"),
            Output("critical_blow_count_first", "Ncr of the first point.", "1", "N_cr,1"),
            Output("reference_blow_count", "Reference blow count N0.", "1", "N_0", intermediate=True),
            Output("group_factor", "Group factor β.", "1", "β", intermediate=True),
        ),
        formulas=(
            "N_cr = N_0 β [ln(0.6 d_s + 1.5) − 0.1 d_w] √(3/ρ_c)",
            "I_lE = Σ (1 − N_i/N_cri) d_i W_i, W_i = 10 to 5 m, 0 at 20 m",
        ),
        assumptions=(
            "Ni above Ncri is taken as Ncri in the index; with the 15 m check, points below 15 m take Ni = Ncri.",
            "di and the mid-depths are the user's division of the borehole (upper bound not above the water "
            "table, lower bound not below the liquefaction depth).",
        ),
        limitations=(
            "The preliminary screening of 4.3.3 and the countermeasures of Table 4.3.6 are not covered.",
            "The whole-site grade combines several boreholes; this gives one borehole.",
        ),
        sources=(
            gb50011(
                "4.3.4, expression (4.3.4), Table 4.3.4",
                "Ncr = N0 β [ln(0.6ds + 1.5) − 0.1dw] √(3/ρc); ρc = 3 when below 3 or for sand; β = 0.80, "
                "0.95, 1.05 for groups 1 to 3; N0 = 7, 10, 12, 16, 19 for 0.10g, 0.15g, 0.20g, 0.30g, 0.40g.",
            ),  # fmt: skip
            gb50011(
                "4.3.5, expression (4.3.5), Table 4.3.5",
                "I_lE = Σ[1 − Ni/Ncri] di Wi; Ni > Ncri taken as Ncri; Wi = 10 m⁻¹ for mid-depth ≤ 5 m, "
                "0 at 20 m, linear between; grade slight 0 < I ≤ 6, moderate 6 < I ≤ 18, severe I > 18.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-8002",),
        formula=_formula,
    )
)
