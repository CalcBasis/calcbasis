"""mechanical/J-6703 — solid wood column (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_COLUMN_C, NDS_E_MIN, NDS_SCOPE, nds2024, nds_stability, scope_error

CALC_ID = "mechanical/J-6703"


_END_FACTORS = {  # Table G1, recommended design values
    "pinned": 1.0,
    "fixed_fixed": 0.65,
    "fixed_pinned": 0.80,
    "fixed_sway": 1.2,
    "cantilever": 2.1,
    "pinned_sway": 2.4,
}


def _formula(v, ctx):
    deep = v["depth"]
    if v["shape"] == "circle":
        area = math.pi * deep**2 / 4.0
        deep = thin = math.sqrt(area)
    else:
        thin = v["width"] or deep
        if thin > deep:
            raise scope_error(CALC_ID, "width is above depth.", "Give the larger side as depth.")
        area = deep * thin
    factor = 1000.0 * _END_FACTORS[v["ends"]]
    weak = v["length_strong"] if v["length_weak"] is None else v["length_weak"]
    ratios = (factor * v["length_strong"] / deep, factor * weak / thin)
    if max(ratios) > 50.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "l_e/d may not pass 50.", "Use a larger section, or brace the column.")
    first = 0.822 * v["modulus_min"] / ratios[0] ** 2
    second = 0.822 * (v["modulus_min_weak"] or v["modulus_min"]) / ratios[1] ** 2 if ratios[1] > 0.0 else math.inf
    critical, strength = min(first, second), v["compressive_strength"]
    stability = nds_stability(critical / strength, NDS_COLUMN_C[v["material"]])
    stress = 1000.0 * v["force"] / area
    use = stress / (strength * stability)
    net = 0.0
    if v["net_area"] is not None:
        if v["net_area"] > area:
            raise scope_error(CALC_ID, "net_area is above the full area.", "Take the holes off the section.")
        net = 1000.0 * v["force"] / (v["net_area"] * strength)
    if max(use, net) > 1.0 + 1e-9:
        ctx.warn("overloaded", "The column is not strong enough.")
    capacity = strength * min(stability * area, v["net_area"] or math.inf)
    return {
        "utilization": max(use, net),
        "design_load": capacity / 1000.0,
        "design_strength": strength * stability,
        "stability_factor": stability,
        "stress": stress,
        "slenderness": max(ratios),
        "buckling_stress": critical,
        "net_utilization": net,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solid wood column (NDS)",
        version="1.0.0",
        summary="Design load of a rectangular or round wood column with the column stability factor for both directions, and the check of a reduced section.",
        keywords=(
            "column stability factor",
            "CP",
            "column",
            "post",
            "stud",
            "buckling",
            "slenderness",
            "木柱",
            "柱稳定系数",
            "长细比",
            "墙骨柱",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "shape",
                "rectangle or circle.",
                kind="choice",
                choices=("rectangle", "circle"),
                required=False,
                default="rectangle",
                default_reason="a sawn post",
            ),
            Param(
                "depth",
                "Larger side d_1, or the diameter.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Smaller side d_2. Without it the column is square.",
                unit="mm",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_strong",
                "Length between supports for buckling in the direction of d_1.",
                unit="m",
                symbol="l_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_weak",
                "The same in the direction of d_2. Without it the same length; 0 if sheathing holds the column.",
                unit="m",
                symbol="l_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "ends",
                "Ends of the column, with the recommended factor. fixed_fixed 0.65, fixed_pinned 0.80, pinned 1.0, fixed_sway 1.2, cantilever 2.1, pinned_sway 2.4.",
                kind="choice",
                choices=("pinned", "fixed_fixed", "fixed_pinned", "fixed_sway", "cantilever", "pinned_sway"),
                required=False,
                default="pinned",
                default_reason="hinged ends",
            ),
            Param(
                "compressive_strength",
                "Compression design value along the grain with all factors but C_P.",
                unit="MPa",
                symbol="F_c*",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            NDS_E_MIN,
            Param(
                "modulus_min_weak",
                "E_min' for buckling about the other axis, if it differs, as in glulam.",
                unit="MPa",
                symbol="E_min2'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material",
                "sawn: sawn lumber. round_pole: round poles and piles. glulam: glulam, structural composite lumber and CLT.",
                kind="choice",
                choices=("sawn", "round_pole", "glulam"),
                required=False,
                default="sawn",
                default_reason="sawn lumber",
            ),
            Param("force", "Axial load, by ASD or LRFD.", unit="kN", symbol="P", hard_min=0.0),
            Param(
                "net_area",
                "Net area at holes, where the column cannot buckle.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("design_load", "Load the column can carry.", "kN", "P_r"),
            Output("design_strength", "Adjusted compression design value.", "MPa", "F_c'"),
            Output("stability_factor", "Column stability factor.", "1", "C_P"),
            Output("stress", "Compression stress in the full section.", "MPa", "f_c"),
            Output("slenderness", "Larger slenderness ratio of both directions.", "1", "l_e/d"),
            Output("buckling_stress", "Critical buckling design value.", "MPa", "F_cE"),
            Output("net_utilization", "Utilization of the net area, 0 without one.", "1", "U_n"),
        ),
        formulas=(
            "f_c = P/A ≤ F_c' = F_c*·C_P",
            "C_P = (1 + F_cE/F_c*)/(2·c) - √(((1 + F_cE/F_c*)/(2·c))² - (F_cE/F_c*)/c)",
            "F_cE = 0.822·E_min'/(l_e/d)²",
            "c = 0.8 (sawn), 0.85 (round poles), 0.9 (glulam)",
            "l_e = K_e·l, l_e/d ≤ 50",
            "circle: d = √(π)/2 times the diameter",
        ),
        assumptions=(
            "The load is central.",
            "The same end conditions hold in both directions; if not, give effective lengths with pinned ends.",
        ),
        limitations=(
            NDS_SCOPE,
            "Holes in the part that buckles take their area off the section there: give the net depth or width.",
            "During construction the slenderness may reach 75; that case is not here.",
        ),
        sources=(
            nds2024(
                "3.6.3, 3.7.1, 3.7.3, Appendix G",
                "Column stability factor, slenderness, round columns and effective lengths.",
            ),
        ),
        related=(
            "mechanical/J-5203",
            "mechanical/J-6704",
            "mechanical/J-6706",
            "mechanical/J-6403",
        ),
        formula=_formula,
    )
)
