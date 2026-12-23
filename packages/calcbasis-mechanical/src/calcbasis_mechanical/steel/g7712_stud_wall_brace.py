"""mechanical/G-7712 — diagonal brace that keeps a gravity-loaded stud wall frame stable, after TI 809-07."""

from __future__ import annotations

from math import hypot

from calcbasis import Calculation, Output, Param, register

from ._strap_panel import strap_manual

CALC_ID = "mechanical/G-7712"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    width, height = v["frame_width"], v["frame_height"]
    length = hypot(width, height)
    load = v["gravity_load"]
    factor = 4.0 if v["design_basis"] == "ASD" else 2.67
    force = 0.004 * load * length / width
    stiff = factor * load * 1e3 * length**3 / (v["elastic_modulus"] * height * width**2)
    total = force + v["lateral_force"] * length / width
    strong = total * 1e3 / v["brace_stress"]
    needed = max(stiff, strong)
    out = {
        "needed_area": needed,
        "stiffness_area": stiff,
        "strength_area": strong,
        "stability_force": force,
        "brace_force": total,
        "brace_length": length,
    }
    if v["brace_area"] is not None:
        out["use"] = needed / v["brace_area"]
        if out["use"] > 1.0:
            ctx.warn(
                "brace_too_small",
                "The brace is too small for the stability of the wall. Use a larger strap or a second braced bay.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diagonal brace for the stability of a steel stud wall: force and smallest area, TI 809-07",
        version="1.0.0",
        summary="Force and least cross-section of the flat strap that keeps the walls of a light steel storey from leaning over under gravity load, from strength and from stiffness.",
        keywords=(
            "stud wall stability bracing gravity load",
            "brace stiffness requirement light steel frame",
            "0.004 P brace force",
            "minimum strap area stability cold-formed wall",
            "轻钢墙 稳定支撑 最小截面",
            "竖向荷载 墙架 斜撑 刚度要求",
            "冷弯 墙体 支撑 刚度 稳定",
        ),
        inputs=(
            Param(
                "gravity_load",
                "Gravity load that this braced frame keeps stable, its share of the whole storey. Service load for ASD, factored for LRFD.",
                unit="kN",
                symbol="P",
                **_POS,
            ),
            Param("frame_width", "Width of the braced bay.", unit="mm", symbol="B", **_POS),
            Param("frame_height", "Height of the braced bay.", unit="mm", symbol="h", **_POS),
            Param("design_basis", "Design method.", kind="choice", choices=("ASD", "LRFD")),
            Param(
                "brace_stress",
                "Tension stress that the brace may carry: the allowable stress for ASD, the factored design strength for LRFD.",
                unit="MPa",
                symbol="f_d",
                **_POS,
            ),
            Param(
                "lateral_force",
                "Wind or other horizontal force on this bay, on the same design basis.",
                unit="kN",
                symbol="H",
                default=0.0,
                default_reason="Stability only.",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=203395.0,
                default_reason="Manual, 29,500 ksi.",
                **_POS,
            ),
            Param(
                "brace_area",
                "Area of the braces that work in one direction. Entered: it is checked.",
                unit="mm^2",
                symbol="A",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("needed_area", "Smallest area of the brace.", "mm^2", "A_r"),
            Output("use", "Needed area over the area of the brace. At most 1.", "1", "η"),
            Output("stiffness_area", "Area for the stiffness.", "mm^2", "A_b"),
            Output("strength_area", "Area for the strength.", "mm^2", "A_s"),
            Output("stability_force", "Brace force from the stability of the frame.", "kN", "F_br"),
            Output("brace_force", "Brace force with the horizontal load.", "kN", "F"),
            Output("brace_length", "Length of the brace.", "mm", "L", intermediate=True),
        ),
        formulas=(
            "L = √(B² + h²); F_br = 0.004·P·L/B",
            "A_b = C·P·L³/(E·h·B²); C = 4 (ASD) or 2.67 (LRFD)",
            "F = F_br + H·L/B",
            "A_s = F/f_d; A_r = max(A_b; A_s); η = A_r/A",
        ),
        assumptions=(
            "Only the brace in tension works.",
            "Studs and tracks are hinged and give no stiffness.",
        ),
        limitations=(
            "The stiffness of the brace alone counts. Loose straps and slip in the screws take some of it away.",
            "The addition of the stability force to the horizontal force is a safe choice made here. The manual gives the stability force alone.",
            "For earthquake loads see G-7705.",
            "The document dates from 1998 and is marked as cancelled. Compare the result with the current code and the data of the maker.",
        ),
        sources=(strap_manual("Chapter 2, paragraph 4i, equations 2-6 and 2-7, page 2-9"),),
        related=(
            "mechanical/G-7705",
            "mechanical/G-7138",
        ),
        formula=_formula,
    )
)
