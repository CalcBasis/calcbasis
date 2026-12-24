"""mechanical/R-9701 — Formwork panel, joists, walers and ties under concrete pressure (GB 50666)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)
from ._prestress import gb50666

CALC_ID = "mechanical/R-9701"
# largest moment and deflection under an even load, over q·l² and q·l⁴/(E·I)
SPANS = {"three_or_more": (0.100, 0.0069), "one": (0.125, 5.0 / 384.0)}


def _formula(v, ctx):
    side = v["form"] == "side"
    kind = 0.9 if side else 1.0
    design = (
        v["importance"]
        * v["reuse_factor"]
        * (1.35 * kind * v["dead_pressure"] + 1.4 * v["live_factor"] * v["live_pressure"])
    )
    lasting = v["dead_pressure"]
    limit = 400.0 if v["visible"] == "yes" else 250.0
    moment, sag = SPANS[v["spans"]]
    joist, waler, tie = v["joist_spacing"], v["waler_spacing"], v["tie_spacing"]
    thick = v["panel_thickness"]
    parts = {
        # line load per kPa in N/mm, span, section modulus, moment of inertia, strength, modulus
        "panel": (
            1.0,
            joist,
            1000.0 * thick**2 / 6.0,
            1000.0 * thick**3 / 12.0,
            v["panel_strength"],
            v["panel_modulus"],
        ),
        "joist": (
            joist / 1000.0,
            waler,
            v["joist_section"],
            v["joist_inertia"],
            v["joist_strength"],
            v["joist_modulus"],
        ),
        "waler": (waler / 1000.0, tie, v["waler_section"], v["waler_inertia"], v["waler_strength"], v["waler_modulus"]),
    }
    result, checks = {}, {}
    for name, (line, span, section, inertia, strength, modulus) in parts.items():
        stress = moment * design * line * span**2 / section
        move = sag * lasting * line * span**4 / (modulus * inertia)
        result[f"{name}_stress"] = stress
        result[f"{name}_deflection"] = move
        checks[f"{name}_stress"] = 100.0 * stress / strength
        checks[f"{name}_deflection"] = 100.0 * move * limit / span
        result[f"{name}_utilization"] = max(checks[f"{name}_stress"], checks[f"{name}_deflection"])
    force = design * waler * tie / 1e6
    result["design_pressure"] = design
    result["tie_force"] = force
    uses = [result["panel_utilization"], result["joist_utilization"], result["waler_utilization"]]
    if v["tie_strength"] is not None:
        result["tie_utilization"] = 100.0 * force / v["tie_strength"]
        uses.append(result["tie_utilization"])
        if result["tie_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("tie_too_weak", "The tie or prop is too weak. Put them closer or take a stronger one.")
    for name in ("panel", "joist", "waler"):
        if checks[f"{name}_stress"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(f"{name}_too_weak", f"The {name} is too weak in bending. Shorten its span or take a stronger one.")
        if checks[f"{name}_deflection"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(f"{name}_bends_too_much", f"The {name} bends too much. Shorten its span or take a stiffer one.")
    result["utilization"] = max(uses)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Formwork panel, joists, walers and ties under concrete pressure (GB 50666)",
        version="1.0.0",
        summary="Bending and deflection of the panel, the joists and the walers of formwork, and the force on each tie or prop, with the load combination of GB 50666.",
        keywords=(
            "formwork",
            "shuttering",
            "plywood",
            "joist",
            "waler",
            "form tie",
            "concrete pressure",
            "GB 50666",
            "模板",
            "面板",
            "次楞",
            "主楞",
            "对拉螺栓",
            "侧压力",
            "挠度",
        ),
        inputs=(
            Param(
                "form",
                "side form of a wall, column or beam, or bottom form of a slab or beam.",
                kind="choice",
                choices=("side", "bottom"),
            ),
            positive(
                "dead_pressure",
                "Side form: pressure of the fresh concrete (mechanical/L-9202). Bottom form: weight of form, fresh concrete and bars. Characteristic value.",
                "kN/m**2",
                "G_k",
            ),
            Param(
                "live_pressure",
                "Side form: load from pouring. Bottom form: load of people and tools. Characteristic value.",
                unit="kN/m**2",
                symbol="Q_k",
                default=2.0,
                default_reason="common value for pouring by pump",
                hard_min=0.0,
            ),
            Param(
                "importance",
                "Importance factor: 0.9 for normal forms and 1.0 for important ones.",
                unit="1",
                symbol="γ_0",
                default=1.0,
                default_reason="the safe value",
                hard_min=0.9,
            ),
            Param(
                "reuse_factor",
                "Factor for parts that were used before.",
                unit="1",
                symbol="γ_R",
                default=1.0,
                default_reason="new parts",
                hard_min=1.0,
            ),
            Param(
                "live_factor",
                "Factor of the live load in the combination.",
                unit="1",
                symbol="ψ_c",
                default=0.9,
                default_reason="least value of the code",
                hard_min=0.9,
                hard_max=1.0,
            ),
            Param(
                "visible",
                "The concrete face stays in sight. The deflection is then held to 1/400 of the span, else to 1/250.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the stricter limit",
            ),
            Param(
                "spans",
                "Supports of each part: three equal spans or more, or a single span.",
                kind="choice",
                choices=("three_or_more", "one"),
                default="three_or_more",
                default_reason="long panels and beams",
            ),
            positive("panel_thickness", "Thickness of the panel.", "mm", "t"),
            positive("panel_strength", "Design bending strength of the panel.", "MPa", "f_p"),
            positive("panel_modulus", "Modulus of the panel.", "MPa", "E_p"),
            positive("joist_spacing", "Spacing of the joists, the span of the panel.", "mm", "l_1"),
            positive("joist_section", "Section modulus of one joist.", "mm**3", "W_j"),
            positive("joist_inertia", "Moment of inertia of one joist.", "mm**4", "I_j"),
            positive("joist_strength", "Design bending strength of the joist.", "MPa", "f_j"),
            positive("joist_modulus", "Modulus of the joist.", "MPa", "E_j"),
            positive("waler_spacing", "Spacing of the walers, the span of the joists.", "mm", "l_2"),
            positive("waler_section", "Section modulus of one waler, both tubes if it is a pair.", "mm**3", "W_w"),
            positive("waler_inertia", "Moment of inertia of one waler, both tubes if it is a pair.", "mm**4", "I_w"),
            positive("waler_strength", "Design strength of the waler.", "MPa", "f_w"),
            Param(
                "waler_modulus",
                "Modulus of the waler.",
                unit="MPa",
                symbol="E_w",
                default=206000.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("tie_spacing", "Spacing of the ties or props along the waler, its span.", "mm", "l_3"),
            positive("tie_strength", "Design strength of one tie or prop.", "kN", "F_u", False),
        ),
        outputs=(
            Output("utilization", "Largest of all checks.", "percent", "η"),
            Output("design_pressure", "Design pressure, with the factors for importance and reuse.", "kN/m**2", "p"),
            Output("panel_stress", "Bending stress in the panel.", "MPa", "σ_p"),
            Output("panel_deflection", "Deflection of the panel.", "mm", "w_p"),
            Output("panel_utilization", "Check of the panel.", "percent", "η_p"),
            Output("joist_stress", "Bending stress in the joist.", "MPa", "σ_j"),
            Output("joist_deflection", "Deflection of the joist.", "mm", "w_j"),
            Output("joist_utilization", "Check of the joist.", "percent", "η_j"),
            Output("waler_stress", "Bending stress in the waler.", "MPa", "σ_w"),
            Output("waler_deflection", "Deflection of the waler.", "mm", "w_w"),
            Output("waler_utilization", "Check of the waler.", "percent", "η_w"),
            Output("tie_force", "Design force of one tie or prop.", "kN", "F"),
            Output("tie_utilization", "Check of the tie. Only with tie_strength.", "percent", "η_t"),
        ),
        formulas=(
            "p = γ_0·γ_R·(1.35·α·G_k + 1.4·ψ_c·Q_k), α = 0.9 for side forms and 1 for bottom forms",
            "M = 0.1·q·l² for three spans or more, 0.125·q·l² for one, σ = M/W",
            "w = 0.0069·g·l⁴/(E·I) for three spans or more, 5·g·l⁴/(384·E·I) for one, with g from G_k alone",
            "Panel: q = p per unit width, l = l_1. Joist: q = p·l_1, l = l_2. Waler: q = p·l_2, l = l_3",
            "F = p·l_2·l_3",
        ),
        assumptions=(
            "The joists load the walers evenly. This is close when there are three joists or more in one span of the waler.",
            "All spans of one part are equal.",
        ),
        limitations=(
            "Follows GB 50666-2011. The strengths of timber, plywood and steel come from their own codes.",
            "Shear in the panel, joists and walers is not checked.",
            "An inner support of three spans takes 10 % more than F. Allow for that if the ties are used to the full.",
            "The props of a bottom form also need the check of mechanical/R-9702.",
        ),
        sources=(
            gb50666("4.3.5 to 4.3.9", "Load combination, loads that count and limits of deflection."),
            statics,
        ),
        related=(
            "mechanical/R-9702",
            "mechanical/L-9202",
        ),
        formula=_formula,
    )
)
