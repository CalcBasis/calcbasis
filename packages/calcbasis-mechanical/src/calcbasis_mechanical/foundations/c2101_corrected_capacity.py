"""mechanical/C-2101 — bearing capacity corrected for width and depth (GB 50007, 5.2.4)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, not_negative, positive

CALC_ID = "mechanical/C-2101"

# Width and depth factors by the kind of soil under the base.
SOILS = {
    "mud": (0.0, 1.0),
    "uncontrolled_fill": (0.0, 1.0),
    "soft_clay": (0.0, 1.0),
    "wet_red_clay": (0.0, 1.2),
    "red_clay": (0.15, 1.4),
    "compacted_silt": (0.0, 1.5),
    "compacted_gravel": (0.0, 2.0),
    "clayey_silt": (0.3, 1.5),
    "silt": (0.5, 2.0),
    "firm_clay": (0.3, 1.6),
    "fine_sand": (2.0, 3.0),
    "coarse_sand": (3.0, 4.4),
}


def _formula(v, ctx):
    soil = v["soil"]
    own = (v["width_factor"], v["depth_factor"])
    if soil == "own_factors":
        if None in own:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: own_factors needs width_factor and depth_factor.",
                hint="Give both, or choose one of the soils.",
            )
        eta_b, eta_d = own
    else:
        if own != (None, None):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the soil {soil} already sets both factors.",
                hint="Choose soil own_factors to enter your own, or leave them out.",
            )
        eta_b, eta_d = SOILS[soil]
    if v["test"] == "deep_plate":
        eta_d = 0.0
    b = min(max(v["width"], 3.0), 6.0)
    width_part = eta_b * v["unit_weight_below"] * (b - 3.0)
    depth_part = eta_d * v["unit_weight_above"] * max(v["depth"] - 0.5, 0.0)
    if v["width"] > 6.0:
        ctx.warn("width_limited", f"A width of {v['width']:g} m counts as 6 m.")
    return {
        "corrected_capacity": v["base_capacity"] + width_part + depth_part,
        "width_part": width_part,
        "depth_part": depth_part,
        "counted_width": b,
        "used_width_factor": eta_b,
        "used_depth_factor": eta_d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of soil corrected for width and depth (GB 50007)",
        version="1.0.0",
        summary=(
            "Characteristic bearing capacity f_a of the soil under a footing: the value from a plate test or from experience, "
            "raised for a base wider than 3 m and deeper than 0.5 m, to GB 50007-2011, 5.2.4."
        ),
        keywords=(
            "bearing capacity",
            "depth correction",
            "width correction",
            "allowable soil pressure",
            "characteristic value of subsoil bearing capacity",
            "地基承载力特征值",
            "深宽修正",
            "承载力修正",
            "ηb ηd",
            "GB 50007",
        ),
        inputs=(
            positive("base_capacity", "Characteristic bearing capacity before the correction.", "kPa", "f_ak"),
            Param(
                "soil",
                "Soil under the base. mud: mud and muddy soil. uncontrolled_fill: man-made fill. soft_clay: clay with void "
                "ratio or liquidity index of 0.85 or more. wet_red_clay: red clay with water ratio above 0.8; red_clay: up to "
                "0.8. compacted_silt: large compacted fill of silt with at least 10 % clay, compaction above 0.95. "
                "compacted_gravel: large compacted fill of graded sand and gravel above 2100 kg/m³. clayey_silt: silt with at "
                "least 10 % clay; silt: with less. firm_clay: clay with void ratio and liquidity index both below 0.85. "
                "fine_sand: silty and fine sand, not when very moist or saturated and only slightly dense. coarse_sand: "
                "medium, coarse and gravelly sand and crushed stone. own_factors: enter both factors.",
                kind="choice",
                choices=(*SOILS, "own_factors"),
            ),
            positive("width", "Width of the base, the shorter side.", "m", "b"),
            not_negative("depth", "Depth of the base below the outside ground level.", "m", "d"),
            positive(
                "unit_weight_below",
                "Unit weight of the soil below the base; buoyant below ground water.",
                "kN/m**3",
                "γ",
            ),
            positive(
                "unit_weight_above",
                "Mean unit weight of the soil above the base; effective weight below ground water.",
                "kN/m**3",
                "γ_m",
            ),
            Param(
                "test",
                "Where base_capacity comes from. deep_plate: a deep plate test, which already contains the depth.",
                kind="choice",
                choices=("shallow", "deep_plate"),
                default="shallow",
                default_reason="shallow plate test, other field tests or experience",
            ),
            not_negative("width_factor", "Only with own_factors: factor for the width.", "1", "η_b0", False),
            not_negative("depth_factor", "Only with own_factors: factor for the depth.", "1", "η_d0", False),
        ),
        outputs=(
            Output("corrected_capacity", "Characteristic bearing capacity after the correction.", "kPa", "f_a"),
            Output("width_part", "Gain from the width.", "kPa", "Δf_b"),
            Output("depth_part", "Gain from the depth.", "kPa", "Δf_d"),
            Output("counted_width", "Width that counts, between 3 and 6 m.", "m", "b_1", intermediate=True),
            Output("used_width_factor", "Factor for the width.", "1", "η_b", intermediate=True),
            Output("used_depth_factor", "Factor for the depth.", "1", "η_d", intermediate=True),
        ),
        formulas=(
            "f_a = f_ak + Δf_b + Δf_d",
            "Δf_b = η_b·γ·(b_1 − 3), b_1 = b between 3 m and 6 m",
            "Δf_d = η_d·γ_m·(d − 0.5), 0 for d < 0.5 m",
        ),
        assumptions=(
            "Fill counts for the depth only if it is placed before the building goes up.",
            "Below a basement, use the depth from the outside ground for a raft and from the basement floor for single and "
            "strip footings.",
        ),
        limitations=(
            SCOPE,
            "Rock that is not strongly or fully weathered is not corrected; use mechanical/C-2103.",
            "Loess, frozen and swelling soils have codes of their own.",
        ),
        sources=(
            gb50007(
                "5.2.4, expression (5.2.4), Table 5.2.4 with notes",
                "Correction of the bearing capacity, factors by kind of soil, limits of 3 and 6 m, no depth factor after a "
                "deep plate test.",
            ),
        ),
        related=("mechanical/C-2104", "mechanical/C-2102", "mechanical/C-2105", "mechanical/C-2001"),
        formula=_formula,
    )
)
