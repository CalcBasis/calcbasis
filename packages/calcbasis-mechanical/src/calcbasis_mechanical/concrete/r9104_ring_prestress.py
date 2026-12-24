"""mechanical/R-9104 — Ring prestress of a round tank (shell theory)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    statics,
)
from ._tank_wall import RoundWall, highest

CALC_ID = "mechanical/R-9104"


def _formula(v, ctx):
    height, radius, thick = v["height"], v["radius"], v["thickness"] / 1000.0
    if thick > 0.1 * radius * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is thicker than a tenth of the radius.",
            hint="Thin shell theory does not hold there.",
        )
    extra = v["residual_stress"] * 1000.0 * thick / radius
    ring = v["tendon_area"] * v["effective_stress"] / 1000.0
    low, high = (v["liquid_weight"] * height + extra) * radius, extra * radius
    full = RoundWall(height, radius, thick, 0.0, v["poisson"], v["base"], extra)
    empty = RoundWall(height, radius, thick, v["liquid_weight"], v["poisson"], v["base"], extra)
    reach, wanted = 0.0, high * (1.0 - 1e-9)
    if full.hoop(0.0) < wanted:
        below, step = 0.0, height / 400.0
        while below < height and full.hoop(below + step) < wanted:
            below += step
        above = min(below + step, height)
        for _ in range(60):
            reach = (below + above) / 2.0
            below, above = (reach, above) if full.hoop(reach) < wanted else (below, reach)
    place, most = highest(empty.hoop, 0.0, height)
    inner_place, inner = highest(empty.moment, 0.0, height)
    if v["base"] == "sliding":
        inner_place = inner = 0.0
    result = {
        "base_ring_force": low,
        "top_ring_force": high,
        "tendon_force": ring,
        "base_spacing": 1000.0 * ring / low,
        "tendon_count": float(math.ceil((low + high) / 2.0 * height / ring - 1e-9)),
        "full_reach": reach,
        "empty_hoop_stress": most / thick / 1000.0,
        "empty_hoop_height": place,
        "empty_base_moment": max(-empty.moment(0.0), 0.0),
        "empty_inner_moment": inner,
        "empty_inner_height": inner_place,
        "full_base_moment": max(-full.moment(0.0), 0.0),
    }
    if high > 0.0:
        result["top_spacing"] = 1000.0 * ring / high
    if v["allowed_compression"] is not None:
        result["utilization"] = 100.0 * result["empty_hoop_stress"] / v["allowed_compression"]
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressed_too_hard", "The empty wall is pressed above the allowed stress. Use a thicker wall.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ring prestress of a round tank (shell theory)",
        version="1.0.0",
        summary="Ring tendons that keep the wall of a round tank pressed when it is full, their number and spacing, and the hoop stress and vertical moments when the tank is empty.",
        keywords=(
            "ring tendon",
            "circular prestress",
            "hoop prestress",
            "round tank",
            "residual compression",
            "digester",
            "water tank",
            "shell theory",
            "环向预应力",
            "圆形水池",
            "预应力水池",
            "绕丝",
            "剩余压应力",
            "池壁",
        ),
        inputs=(
            positive("height", "Depth of the liquid. It reaches the top of the wall.", "m", "H"),
            positive("radius", "Radius to the middle of the wall.", "m", "r"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            Param(
                "base",
                "fixed: the wall is cast to the base. hinged: it can turn. sliding: it moves freely on a pad.",
                kind="choice",
                choices=("sliding", "hinged", "fixed"),
            ),
            Param(
                "liquid_weight",
                "Unit weight of the liquid.",
                unit="kN/m**3",
                symbol="γ",
                default=10.0,
                default_reason="water",
                hard_min=0.0,
            ),
            not_negative(
                "residual_stress",
                "Hoop pressure that must stay in the wall when the tank is full, away from the base.",
                "MPa",
                "σ_r",
            ),
            positive("tendon_area", "Area of one ring tendon.", "mm**2", "A_1"),
            positive("effective_stress", "Stress of the tendon after all losses.", "MPa", "σ_pe"),
            Param(
                "poisson",
                "Poisson ratio of the concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="concrete",
                hard_min=0.0,
                hard_max=0.3,
            ),
            positive("allowed_compression", "Allowed hoop pressure in the concrete.", "MPa", "σ_c", False),
        ),
        outputs=(
            Output("base_ring_force", "Ring force of the tendons at the base for each metre of height.", "kN/m", "T_b"),
            Output("top_ring_force", "The same at the top.", "kN/m", "T_t"),
            Output("tendon_force", "Force of one tendon.", "kN", "P_1"),
            Output("base_spacing", "Spacing of the tendons at the base.", "mm", "s_b"),
            Output("top_spacing", "Spacing at the top by strength alone.", "mm", "s_t"),
            Output("tendon_count", "Number of ring tendons over the height.", "1", "n"),
            Output(
                "full_reach",
                "Height above the base from which the full wall has the whole residual pressure.",
                "m",
                "x_f",
            ),
            Output("empty_hoop_stress", "Highest hoop pressure in the empty wall.", "MPa", "σ_e"),
            Output("empty_hoop_height", "Height of this place above the base.", "m", "x_e"),
            Output(
                "empty_base_moment",
                "Vertical moment at the base of the empty wall, with pull on the outer face.",
                "kN*m/m",
                "M_b",
            ),
            Output(
                "empty_inner_moment",
                "Largest vertical moment of the empty wall with pull on the inner face.",
                "kN*m/m",
                "M_i",
            ),
            Output("empty_inner_height", "Height of this place above the base.", "m", "x_i"),
            Output(
                "full_base_moment",
                "Vertical moment at the base of the full wall, with pull on the outer face.",
                "kN*m/m",
                "M_f",
            ),
            Output("utilization", "Needed strength over the design strength.", "percent", "η"),
        ),
        formulas=(
            "T(x) = γ·(H − x)·r + σ_r·t",
            "P_1 = A_1·σ_pe, s = P_1/T, n = ∫T dx/P_1",
            "tendons press on the wall with p(x) = T(x)/r",
            "N'''' + 4·λ⁴·N = 4·λ⁴·p·r, λ⁴ = 3·(1 − ν²)/(r²·t²)",
            "M = N''/(4·λ⁴·r)",
            "full: p = σ_r·t/r, empty: p = γ·(H − x) + σ_r·t/r",
        ),
        assumptions=(
            "The tendons follow the pressure of the liquid, plus an even part. So the full wall only feels the even part.",
            "The base already has its final form when the tendons are stressed. If the wall slides while you stress it, take sliding for the empty tank.",
            "The friction along the ring is part of the losses. The tendons lie in the middle of the wall.",
        ),
        limitations=(
            "Elastic theory for thin walls, not a code rule. Take the residual stress and the allowed stress from your code.",
            "A fixed or hinged base holds back the ring near the base, so the residual pressure falls to zero there. The page gives the height from which it is full.",
            "The vertical moments need vertical tendons or bars on both faces.",
            "Temperature, shrinkage and earthquake come on top (mechanical/R-9103).",
            "Spacing at the top follows from the force alone. Codes also have a largest spacing.",
        ),
        sources=(
            Source(
                title="Own solution of the theory of thin elastic shells",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Exact solution of the equation of a round wall with four end conditions; no coefficient of a code or table is used.",
            ),
            statics,
        ),
        related=(
            "mechanical/R-9101",
            "mechanical/R-9103",
            "mechanical/R-7006",
        ),
        formula=_formula,
    )
)
