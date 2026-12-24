"""mechanical/A-3404 — shear in flat webs (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, MODULUS, SHEAR_YIELD, STRUCTURE, TEMPER, aa1967, allowable, compare
from ._en1999 import load, positive

CALC_ID = "mechanical/A-3404"


def _formula(v, ctx):
    height, t = v["height"], v["thickness"]
    if v["spacing"] is None:
        rule, size = "20", height
    else:
        short, long = sorted((height, v["spacing"]))
        rule, size = "21", short / sqrt(1.0 + 0.7 * (short / long) ** 2)
    stress, s1, s2 = allowable(rule, size / t, v, v["shear_yield"], welded=v["welded_shear_yield"])
    out = {
        "allowable_stress": stress,
        "ratio": size / t,
        "limit_second": s2,
        "allowable_force": stress * height * t / 1.0e3,
    }
    if v["spacing"] is not None:
        out["equivalent_width"] = size
    if s1 is not None:
        out["limit_first"] = s1
    if v["shear_force"] is not None:
        compare(ctx, out, v["shear_force"], out["allowable_force"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable shear in aluminium webs (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Allowable shear stress and force of flat aluminium webs with and without upright stiffeners, "
            "by the 1967 US specification."
        ),
        keywords=(
            "aluminum web shear allowable stress h/t",
            "stiffened aluminum web shear buckling 1967",
            "aluminum beam shear 6061-T6 12 ksi",
            "铝合金 美标 腹板 受剪 许用应力",
            "铝合金 有加劲腹板 剪切 美标",
        ),
        inputs=(
            positive("height", "Clear height of the web.", "mm", "h"),
            positive("thickness", "Thickness of the web.", "mm", "t"),
            positive(
                "spacing",
                ("Clear spacing of upright stiffeners (A-5302). Leave it out for a web without stiffeners."),
                "mm",
                "s",
                required=False,
            ),
            SHEAR_YIELD,
            TEMPER,
            MODULUS,
            STRUCTURE,
            positive(
                "welded_shear_yield",
                "Shear yield strength within 1 inch (25.4 mm) of a weld, only for such metal.",
                "MPa",
                "F_syw",
                required=False,
            ),
            load("shear_force", "Shear force.", "kN", "V", required=False),
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress.", "MPa", "F"),
            Output("allowable_force", "Allowable shear force on the clear web.", "kN", "V_a"),
            Output("utilization", "Force over allowable force; at most 1.", "1", "U"),
            Output("equivalent_width", "Equivalent width of a panel.", "mm", "a_e"),
            Output("ratio", "h/t, or a_e/t with stiffeners.", "1", "s_w"),
            Output(
                "limit_first",
                (
                    "Slenderness limit S_1. Up to it the allowable stress is constant. No value if the last formula "
                    "follows directly."
                ),
                "1",
                "S_1",
            ),
            Output("limit_second", "Slenderness limit S_2, where the last formula starts.", "1", "S_2"),
        ),
        formulas=(
            "no stiffeners: s_w = h/t, n = n_y",
            "stiffeners: s_w = a_e/t, a_e = a_1/√(1 + 0.7·(a_1/a_2)²), n = n_a",
            "s_w ≤ S_1: F = F_sy/n_y",
            "S_1 < s_w < S_2: F = (B_s − 1.25·D_s·s_w)/n ≤ F_sy/n_y",
            "s_w ≥ S_2: F = π²·E/(n·(1.25·s_w)²) ≤ F_sy/n_y",
            "V_a = F·h·t",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The shear stress is taken as even over the clear web.",
            "a_1 is the shorter side of the panel and a_2 the longer one.",
        ),
        limitations=(
            AA_NOTE,
            ("A stiffened web may show buckles at this stress, because it keeps carrying load after it buckles."),
            "Upright stiffeners need the stiffness of A-5302.",
            "The compressive stress of bending needs its own check (A-3204, A-4202).",
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Sections 3.4.20 and 3.4.21", "Shear in webs."),),
        related=(
            "mechanical/A-5302",
            "mechanical/A-4202",
            "mechanical/A-3406",
            "mechanical/A-3401",
        ),
        formula=_formula,
    )
)
