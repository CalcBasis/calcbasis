"""mechanical/C-7204 — Anchor against floating: length and steel (JGJ 476)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj476, positive

CALC_ID = "mechanical/C-7204"
SCOPE = "Follows JGJ 476-2019. Regional codes may set other values."


def _formula(v, ctx):
    share = 0.8 if v["ground"] == "rock" else 1.0
    size = v["anchor_diameter"]
    grip = share * math.pi * size / 1000.0 * v["bond_strength"]  # kN per m
    needed = v["safety_factor"] * v["load"] / grip
    area = v["steel_safety_factor"] * v["load"] * 1000.0 / v["steel_strength"]
    if size < 150.0 * (1.0 - 1e-9):
        ctx.warn("thin_anchor", "The grouted body must be at least 150 mm thick (7.5.1).")
    if needed > 8.0 * (1.0 + 1e-9):
        ctx.warn(
            "long_anchor",
            "Above 8 m the code asks to place the bond lengths of neighbours at different depths (7.5.3).",
        )
    result = {"length_needed": needed, "steel_needed": area, "least_spacing": max(8.0 * size / 1000.0, 1.5)}
    if v["bond_length"] is not None:
        result["ultimate_strength"] = grip * v["bond_length"]
        result["characteristic_strength"] = grip * v["bond_length"] / 2.0
        result["utilization"] = use = 100.0 * needed / v["bond_length"]
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("too_short", f"The bond length must be {needed:.4g} m.")
    if (v["bar_count"] is None) != (v["bar_diameter"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the bars need bar_count and bar_diameter.", hint="Give both or neither."
        )
    if v["bar_count"] is not None:
        given = v["bar_count"] * math.pi * v["bar_diameter"] ** 2 / 4.0
        result["steel_area"] = given
        result["steel_utilization"] = use = 100.0 * area / given
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("too_little_steel", f"The bars have {given:.4g} mm², but {area:.4g} mm² are needed.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Anchor against floating: length and steel (JGJ 476)",
        version="1.0.0",
        summary="Bond length and steel area of an anchor that holds a basement down against ground water, in rock or in soil, to JGJ 476-2019, 7.5.4, 7.5.6 and 7.5.7.",
        keywords=(
            "anti-flotation anchor",
            "uplift anchor",
            "anchor length",
            "bond length",
            "basement",
            "ground water",
            "tie-down",
            "抗浮锚杆",
            "锚固长度",
            "锚固段长度",
            "锚杆筋体",
            "筋体截面面积",
            "岩层锚杆",
            "土层锚杆",
            "粘结强度标准值",
            "JGJ 476",
        ),
        inputs=(
            positive("load", "Pull of one anchor.", "kN", "N_t"),
            Param("ground", "What the anchor stands in.", kind="choice", choices=("rock", "soil")),
            positive("anchor_diameter", "Diameter of the grouted body.", "mm", "d"),
            positive(
                "bond_strength",
                "Characteristic bond strength between the grout and the ground, from tests or from Tables 7.5.4-1 and 7.5.4-2.",
                "kPa",
                "f_rb",
            ),
            positive(
                "safety_factor",
                "Safety factor for the bond.",
                "1",
                "K",
                default=2.0,
                default_reason="JGJ 476-2019, 7.5.4",
            ),
            positive(
                "steel_safety_factor",
                "Safety factor for the bars.",
                "1",
                "K_t",
                default=2.0,
                default_reason="JGJ 476-2019, 7.5.6",
            ),
            positive(
                "steel_strength",
                "Design strength of the bars or strands.",
                "MPa",
                "f_y",
                default=360.0,
                default_reason="HRB400",
            ),
            positive("bond_length", "Bond length that you chose, for a check.", "m", "l_1", False),
            Param(
                "bar_count",
                "Number of bars in one anchor.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive("bar_diameter", "Diameter of these bars.", "mm", "d_b", False),
        ),
        outputs=(
            Output("length_needed", "Bond length that is needed.", "m", "l_a"),
            Output("steel_needed", "Steel area that is needed.", "mm**2", "A_s"),
            Output("utilization", "Length that is needed over the length you chose.", "percent", "η"),
            Output("steel_utilization", "Steel that is needed over the steel you chose.", "percent", "η_s"),
            Output("ultimate_strength", "Ultimate strength of the chosen length.", "kN", "R_t"),
            Output("characteristic_strength", "Characteristic strength of the chosen length.", "kN", "N_ka"),
            Output("steel_area", "Area of the bars that you chose.", "mm**2", "A_1"),
            Output("least_spacing", "Least distance between anchors.", "m", "s_min"),
        ),
        formulas=(
            "rock: l_a = K·N_t/(0.8·π·d·f_rb)",
            "soil: l_a = K·N_t/(π·d·f_rb)",
            "A_s = K_t·N_t/f_y",
            "R_t = 0.8·π·d·l_1·f_rb in rock, π·d·l_1·f_rb in soil",
            "N_ka = R_t/2",
            "s_min = max(8·d, 1.5 m)",
        ),
        assumptions=(
            "The readable copy of the standard leaves out the formulas of 7.5.4 and 7.5.6 as pictures. They follow from its text, from formula 7.5.5-1 and from the balance of forces.",
            "The code speaks of the pull from the basic combination, as a characteristic value.",
            "For soil the bond is taken as even along the anchor. For several layers use C-7205.",
        ),
        limitations=(
            SCOPE,
            "For buildings of uplift grade A the strength must come from tests on site (7.5.5).",
            "Leave the top 0.5 to 1.0 m out of the bond length, since the ground there is disturbed.",
            "Also check the group (C-7205), the bond of the bars in the grout, and the cracks in the grout (7.5.8).",
        ),
        sources=(
            jgj476(
                "7.5.1, 7.5.3, 7.5.4, 7.5.6, 7.5.7",
                "Bond length, steel, characteristic strength and spacing of anchors.",
            ),
        ),
        related=(
            "mechanical/C-7205",
            "mechanical/C-7201",
            "mechanical/C-2412",
            "mechanical/C-6507",
        ),
        formula=_formula,
    )
)
