"""mechanical/R-8304 — Braces for precast walls and columns during erection (GB 50666)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import not_negative, positive
from ..steel.g2302_gb_axial_stability import stability_factor
from ._beam import (
    statics,
)
from ._prestress import gb50666

CALC_ID = "mechanical/R-8304"


def _formula(v, ctx):
    height, place, angle = v["panel_height"], v["brace_height"], math.radians(v["brace_angle"])
    if place > height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the brace is fixed above the top of the panel.",
            hint="brace_height goes from the foot of the panel to the upper end of the brace.",
        )
    share = place / height
    if share < 0.5 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the brace holds the panel at {share:.3g} of its height. GB 50666, 9.5.5 asks for one half at least.",
            hint="Fix the braces higher, best at two thirds of the height.",
        )
    if share < 2.0 / 3.0 * (1.0 - 1e-9):
        ctx.warn("low_brace", "The brace should be fixed at two thirds of the height or higher (9.5.5).")
    if v["braces"] < 2:
        ctx.warn("one_brace", "Each member should have two braces at least (9.5.5).")
    wind = v["load_factor"] * v["wind_pressure"] * v["panel_width"] * height
    tilt = v["load_factor"] * v["side_share"] / 100.0 * v["weight"]
    side = (wind + tilt) * height / 2.0 / place
    foot = wind + tilt - side
    force = side / math.cos(angle) / v["braces"]
    result = {
        "brace_force": force,
        "anchor_pull": force * math.sin(angle),
        "anchor_shear": force * math.cos(angle),
        "foot_force": foot,
        "side_load": wind + tilt,
        "height_share": share,
        "brace_length": place / math.sin(angle),
        "panel_moment": max((wind + tilt) / height * (height - place) ** 2 / 2.0, 0.0),
    }
    given = [v["tube_diameter"], v["tube_wall"]]
    if (given[0] is None) != (given[1] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the tube needs tube_diameter and tube_wall.",
            hint="Give both, or leave both out.",
        )
    if given[0] is not None:
        inner = given[0] - 2.0 * given[1]
        if inner <= 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the wall is too thick for the tube.", hint="Both sizes are in mm."
            )
        area = math.pi * (given[0] ** 2 - inner**2) / 4.0
        radius = math.sqrt(given[0] ** 2 + inner**2) / 4.0
        slim = 1000.0 * result["brace_length"] / radius
        if slim > 200.0 * (1.0 + 1e-9):
            ctx.warn(
                "too_slender", "The slenderness of the brace is above 200. Take a larger tube or hold it in the middle."
            )
        factor = stability_factor(slim / math.pi * math.sqrt(v["yield_strength"] / 206000.0), "b")
        use = 1e5 * force / (factor * area * v["tube_strength"])
        result.update({"slenderness": slim, "stability_factor": factor, "utilization": use})
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("brace_too_weak", "The brace buckles under this force. Take a larger tube or more braces.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Braces for precast walls and columns during erection (GB 50666)",
        version="1.0.0",
        summary="Forces in the slanted braces that hold a precast wall panel or column until the joint is cast, the reactions at its foot, the pull on the floor anchors, the stability of the tube, and the height rule of GB 50666.",
        keywords=(
            "precast wall",
            "temporary brace",
            "erection",
            "tilt-up",
            "wind load",
            "floor anchor",
            "临时斜撑",
            "预制墙板",
            "斜支撑",
            "吊装",
            "地脚拉力",
            "装配式施工",
            "GB 50666",
        ),
        inputs=(
            positive("panel_height", "Height of the panel or column.", "m", "H"),
            positive("panel_width", "Width of the panel, for the wind.", "m", "b"),
            positive("weight", "Weight of the panel.", "kN", "G"),
            not_negative(
                "wind_pressure",
                "Wind pressure on the panel during erection, characteristic value, with the shape factor.",
                "kPa",
                "w_k",
            ),
            Param(
                "side_share",
                "Side load as a part of the weight, for a panel that leans or is bumped.",
                unit="percent",
                symbol="k_s",
                default=2.0,
                default_reason="a usual choice, not a value of the code",
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param("braces", "Number of braces that share the load.", whole=True, unit="1", symbol="n", hard_min=1),
            positive("brace_height", "Height of the upper end of the brace above the foot of the panel.", "m", "h_b"),
            Param(
                "brace_angle",
                "Angle between the brace and the floor.",
                unit="deg",
                symbol="α",
                default=50.0,
                default_reason="usual range 45 to 60 degrees",
                hard_min=20.0,
                hard_max=75.0,
            ),
            Param(
                "load_factor",
                "Partial factor of the side loads.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive("tube_diameter", "Outer diameter of the tube of the brace.", "mm", "D", False),
            positive("tube_wall", "Thickness of the tube.", "mm", "t", False),
            Param(
                "tube_strength",
                "Design strength of the tube.",
                unit="MPa",
                symbol="f",
                default=205.0,
                default_reason="Q235 tube of scaffolds",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the tube.",
                unit="MPa",
                symbol="f_y",
                default=235.0,
                default_reason="Q235",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("brace_force", "Force in each brace, push or pull.", "kN", "N"),
            Output("utilization", "Stability of the tube.", "percent", "η"),
            Output("anchor_pull", "Pull or push on the floor anchor at right angles to the floor.", "kN", "N_v"),
            Output("anchor_shear", "Shear force on the floor anchor.", "kN", "N_h"),
            Output(
                "foot_force", "Side force at the foot of the panel. Below zero it acts against the wind.", "kN", "R_f"
            ),
            Output("side_load", "Whole side load, design value.", "kN", "F"),
            Output("height_share", "Height of the brace over the height of the panel.", "1", "k_h"),
            Output("brace_length", "Length of the brace.", "m", "l_b"),
            Output("panel_moment", "Moment of the panel part above the brace.", "kN*m", "M_t"),
            Output("slenderness", "Slenderness of the brace.", "1", "λ"),
            Output("stability_factor", "Stability factor, class b.", "1", "φ"),
        ),
        formulas=(
            "F = γ_Q·(w_k·b·H + k_s·G)",
            "N = F·H/(2·h_b·n·cos(α)), R_f = F − F·H/(2·h_b)",
            "N_v = N·sin(α), N_h = N·cos(α)",
            "k_h = h_b/H ≥ 1/2, better ≥ 2/3; n ≥ 2",
            "η = N/(φ·A·f), λ = l_b/i ≤ 200, l_b = h_b/sin(α)",
            "M_t = F/H·(H − h_b)²/2",
        ),
        assumptions=(
            "The panel stands on its foot as on a hinge. The side load is even over its height.",
            "All braces take the same part. They are hinged at both ends, and their own weight is left out.",
        ),
        limitations=(
            "Follows GB 50666-2011 for the place and number of the braces. The forces come from statics.",
            "The code gives no side load for a leaning panel. Check side_share against your own rules.",
            "Check the anchors in the floor with the strength that the concrete has at that time.",
            "Wind can come from both sides, so the brace must carry the force as a push and as a pull.",
            "Short braces at the foot, which many panels also have, are not counted.",
        ),
        sources=(
            gb50666("9.5.5", "Number and place of temporary braces."),
            Source(
                title="GB 50017-2017, Standard for design of steel structures",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                license_status="method_cited",
                year=2017,
                section="7.2.1, 7.4.6, appendix D",
                note="Stability of the tube and slenderness.",
            ),
            statics,
        ),
        related=(
            "mechanical/R-8301",
            "mechanical/R-8303",
            "mechanical/R-9702",
        ),
        formula=_formula,
    )
)
