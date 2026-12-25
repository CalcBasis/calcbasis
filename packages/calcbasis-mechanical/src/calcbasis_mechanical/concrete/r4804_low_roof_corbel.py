"""mechanical/R-4804 — Corbel that carries the lower roof of a workshop in an earthquake (GB/T 50011)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
)

CALC_ID = "mechanical/R-4804"


def _formula(v, ctx):
    h0, b = v["effective_depth"], v["width"]
    if v["height"] <= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="It runs from the bottom of the corbel at the column to the top bars.",
        )
    fy = STEEL[v["steel"]][1]
    arm = max(v["load_distance"], 0.3 * h0)
    if arm > h0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load is further out than the effective depth.",
            hint="Design it as a cantilever beam.",
        )
    down = v["gravity_force"] * 1000.0 * arm / (0.85 * h0 * fy)
    pull = 1.2 * v["seismic_pull"] * 1000.0 / fy
    ratio = max(0.0020, 0.45 * CONCRETE[v["concrete"]][1] / fy)
    least = max(ratio * b * v["height"], 452.0)
    first = max(v["seismic_factor"] * down, least)
    area = first + v["seismic_factor"] * pull
    result = {
        "steel_area": area,
        "gravity_bars": v["seismic_factor"] * down,
        "pull_bars": v["seismic_factor"] * pull,
        "minimum_bars": least,
        "used_distance": arm,
        "gravity_ratio": 100.0 * first / (b * h0),
    }
    if first > 0.006 * b * h0 * (1.0 + 1e-9):
        ctx.warn("many_bars", "The bars for the gravity load are above 0.6 % of the section. Make the corbel deeper.")
    if v["provided_area"] is not None:
        result["utilization"] = 100.0 * area / v["provided_area"]
        if area > v["provided_area"] * (1.0 + 1e-9):
            ctx.warn("too_few_bars", "The bars on the drawing are not enough.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Corbel that carries the lower roof of a workshop in an earthquake (GB/T 50011)",
        version="1.0.0",
        summary="Top bars of the column corbel that carries the lower roof of a workshop with two roof heights, for gravity and earthquake pull, to GB/T 50011-2010, 9.1.12.",
        keywords=(
            "corbel",
            "workshop",
            "lower roof",
            "column",
            "seismic",
            "tension bars",
            "GB/T 50011",
            "厂房",
            "低跨屋盖",
            "牛腿",
            "柱肩",
            "不等高厂房",
            "抗震",
        ),
        inputs=(
            positive(
                "gravity_force",
                "Design force on the corbel from the gravity loads that go with the earthquake.",
                "kN",
                "N_G",
            ),
            not_negative(
                "seismic_pull", "Design pull on the corbel, level, from the earthquake combination.", "kN", "N_E"
            ),
            not_negative(
                "load_distance", "Distance from the gravity force to the face of the lower column.", "mm", "a"
            ),
            positive("width", "Width of the corbel.", "mm", "b"),
            positive("height", "Height of the corbel at the column.", "mm", "h"),
            positive("effective_depth", "Effective depth there.", "mm", "h_0"),
            CONCRETE_GRADE,
            BARS,
            Param(
                "seismic_factor",
                "Factor γ_RE for the strength in an earthquake.",
                unit="1",
                symbol="γ_RE",
                default=1.0,
                default_reason="GB/T 50011, 9.1.12",
                hard_min=0.75,
                hard_max=1.0,
            ),
            positive("provided_area", "Top bars on the drawing, for a check.", "mm**2", "A_p", False),
        ),
        outputs=(
            Output("steel_area", "Top bars that the corbel needs.", "mm**2", "A_s"),
            Output("gravity_bars", "Bars for the gravity force.", "mm**2", "A_s1"),
            Output("pull_bars", "Bars for the pull.", "mm**2", "A_s2"),
            Output("minimum_bars", "Least bars for the gravity force.", "mm**2", "A_min"),
            Output("used_distance", "Distance in the formula.", "mm", "a_u"),
            Output("gravity_ratio", "Ratio of the bars for the gravity force.", "percent", "ρ"),
            Output("utilization", "Bars needed over bars on the drawing.", "percent", "η"),
        ),
        formulas=(
            "a_u = max(a, 0.3·h_0)",
            "A_s1 = γ_RE·N_G·a_u/(0.85·h_0·f_y)",
            "A_s2 = γ_RE·1.2·N_E/f_y",
            "A_min = max[0.0020·b·h, 0.45·(f_t/f_y)·b·h, 452 mm²]",
            "A_s = max(A_s1, A_min) + A_s2",
            "ρ = max(A_s1, A_min)/(b·h_0)",
        ),
        assumptions=(
            "452 mm² are four bars of 12 mm, the least number in GB/T 50010, 9.3.12.",
            "The least ratio counts for the bars of the gravity force only, and for the full height of the corbel, to be safe.",
        ),
        limitations=(
            SCOPE,
            "The size of the corbel for cracks, its bearing stress and its stirrups come from R-6201.",
            "GB/T 50011 has more rules for the bars and welds of the plate on top of the corbel (9.1.20 to 9.1.25).",
            "The bars must run into the upper column with their full anchorage length.",
        ),
        sources=(
            gb50011("9.1.12", "Bars of the corbel."),
            gb50010("9.3.12", "Least and largest ratio of the bars."),
        ),
        related=(
            "mechanical/R-6201",
            "mechanical/R-4801",
            "mechanical/R-6403",
        ),
        formula=_formula,
    )
)
