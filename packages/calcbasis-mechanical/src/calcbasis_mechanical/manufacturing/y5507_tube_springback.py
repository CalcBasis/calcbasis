"""mechanical/Y-5507 — springback of a bent tube."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TUBE_RELEASE, scope_error

CALC_ID = "mechanical/Y-5507"


def _disc(radius: float, elastic: float) -> tuple[float, float]:
    """Integrals of y² over the part of a disc inside |y| < elastic, and of |y| over the part outside it."""
    if elastic >= radius:
        return math.pi * radius**4 / 4.0, 0.0
    a = math.asin(elastic / radius)
    return radius**4 / 2.0 * (a - math.sin(4.0 * a) / 4.0), 4.0 / 3.0 * (radius**2 - elastic**2) ** 1.5


def _formula(v, ctx):
    outer = 0.5 * v["outer_diameter"]
    inner = outer - v["wall"]
    if inner < -1e-12 * outer:
        raise scope_error(CALC_ID, "the wall is thicker than half the tube.", "Check wall and outer_diameter.")
    inner = max(inner, 0.0)
    if v["bend_radius"] <= outer:
        raise scope_error(CALC_ID, "the radius is smaller than half the tube.", "Give the radius of the centre line.")
    e, y0, after = 1000.0 * v["elastic_modulus"], v["yield_strength"], v["hardening_modulus"]
    if after >= e:
        raise scope_error(
            CALC_ID, "the tube hardens as steeply as it stretches elastically.", "Check hardening_modulus."
        )
    radius = v["bend_radius"]
    elastic = y0 / e * radius
    core_o, rim_o = _disc(outer, elastic)
    core_i, rim_i = _disc(inner, elastic)
    second = math.pi * (outer**4 - inner**4) / 4.0
    core = core_o - core_i
    moment = e / radius * core + after / radius * (second - core) + (1.0 - after / e) * y0 * (rim_o - rim_i)
    lost = moment * radius / (e * second)
    if lost >= 1.0 - 1e-9:
        raise scope_error(
            CALC_ID, "the tube springs back fully; it is not bent past its yield point.", "Bend it tighter."
        )
    tool = v["bend_angle"] / (1.0 - lost)
    if tool - v["bend_angle"] > 0.2 * v["bend_angle"]:
        ctx.warn(
            "large_springback",
            "More than a fifth of the angle springs back: a small change in strength shows in the part.",
        )
    return {
        "moment": moment / 1000.0,
        "curvature_lost": 100.0 * lost,
        "tool_angle": tool,
        "springback": tool - v["bend_angle"],
        "released_radius": radius / (1.0 - lost),
        "edge_strain": 100.0 * outer / radius,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Springback of a bent tube",
        version="1.0.0",
        summary="Springback of a round tube after bending from the elastic and plastic strain over the section, the radius and angle after release, and the angle to bend to.",
        keywords=(
            "tube bending",
            "springback",
            "overbend",
            "bend angle",
            "弯管",
            "回弹角",
            "过弯角",
            "弯曲半径",
        ),
        inputs=(
            Param(
                "outer_diameter",
                "Outside diameter of the tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bend_radius",
                "Radius of the centre line in the tool.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_angle",
                "Bend angle wanted after release.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            Param(
                "yield_strength",
                "Yield strength of the tube.",
                unit="MPa",
                symbol="σ_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening_modulus",
                "Slope of the stress and strain curve after yield.",
                unit="MPa",
                symbol="E_t",
                required=False,
                default=0.0,
                default_reason="no hardening",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moment", "Bending moment at the end of the bend.", "N*m", "M"),
            Output("curvature_lost", "Share of the curvature that springs back.", "percent", "u"),
            Output("tool_angle", "Angle to bend to.", "deg", "θ_t"),
            Output("springback", "Extra angle.", "deg", "Δθ"),
            Output("released_radius", "Radius of the centre line after release.", "mm", "R_1"),
            Output("edge_strain", "Strain at the outside of the bend.", "percent", "ε"),
        ),
        formulas=(
            "σ(y) = E·y/R up to σ_y, then σ_y + E_t·(y/R − σ_y/E)",
            "M = ∫σ(y)·y dA",
            "1/R_1 = 1/R − M/(E·I)",
            "θ_t = θ·R_1/R, Δθ = θ_t − θ",
        ),
        assumptions=(
            "The section stays round and plane, and the neutral axis stays in the middle.",
            "The tube is released elastically and bent evenly along the arc.",
        ),
        limitations=(
            "The straight ends next to the bend spring back too, so a real bend shows a fixed extra angle on top, whatever its angle.",
            "Yield strength changes from batch to batch: bend two angles, measure, and correct with a straight line.",
        ),
        sources=(TUBE_RELEASE,),
        related=(
            "mechanical/Y-5505",
            "mechanical/Y-5506",
            "mechanical/Y-5504",
        ),
        formula=_formula,
    )
)
