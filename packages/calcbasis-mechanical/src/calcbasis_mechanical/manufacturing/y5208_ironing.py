"""mechanical/Y-5208 — ironing of a cup wall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SLAB, bisect, scope_error, taper_pull

CALC_ID = "mechanical/Y-5208"


def _formula(v, ctx):
    start, end, slope = v["start_thickness"], v["end_thickness"], math.tan(math.radians(v["die_angle"]))
    if end >= start:
        raise scope_error(CALC_ID, "the wall does not get thinner.", "Give a smaller end_thickness.")
    friction = (v["die_friction"] - v["punch_friction"]) / slope
    if friction <= -1.0:
        raise scope_error(
            CALC_ID,
            "the punch would push the wall through without any pull.",
            "Take a steeper die or less punch friction.",
        )
    plane = 2.0 / math.sqrt(3.0) * v["flow_stress"]
    stress = plane * taper_pull(end / start, friction)
    # ∫(σ' − σ) dt over the bite, by Simpson's rule on the smooth curve
    steps = 200
    points = [start + (end - start) * i / steps for i in range(steps + 1)]
    values = [plane * (1.0 - taper_pull(t / start, friction)) for t in points]
    pressure = (
        (values[0] + values[-1] + 4.0 * sum(values[1:-1:2]) + 2.0 * sum(values[2:-1:2])) * (start - end) / steps / 3.0
    )
    wall = stress * math.pi * (v["punch_diameter"] + end) * end
    total = wall + v["punch_friction"] / slope * pressure * math.pi * v["punch_diameter"]
    limit = v["end_strength"] / plane
    # largest ln(t_0/t_1): the pull rises steadily with it
    best = bisect(lambda x: taper_pull(math.exp(-x), friction) - limit, 0.0, 20.0)
    if stress > v["end_strength"]:
        ctx.warn(
            "wall_tears", "The stress behind the die passes the strength of the wall: split the reduction into passes."
        )
    if stress > plane:
        ctx.warn("no_contact", "The pull alone would yield the wall inside the die; the model has left its range.")
    out = {
        "reduction": 100.0 * (1.0 - end / start),
        "wall_stress": stress,
        "wall_use": 100.0 * stress / v["end_strength"],
        "wall_force": wall / 1000.0,
        "punch_force": total / 1000.0,
        "largest_reduction": -100.0 * math.expm1(-best),
        "length_ratio": (v["punch_diameter"] + start) * start / ((v["punch_diameter"] + end) * end),
    }
    if v["speed"] is not None:
        out["power"] = total * v["speed"] / 60000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ironing of a cup wall",
        version="1.0.0",
        summary="Stress and force to iron the wall of a cup from its thickness before and after, the die angle and the friction at die and punch, the load on the finished wall, and the largest reduction in one pass.",
        keywords=(
            "ironing",
            "wall reduction",
            "cup",
            "can making",
            "变薄拉深",
            "减壁拉深",
            "变薄率",
            "易拉罐",
        ),
        inputs=(
            Param(
                "start_thickness",
                "Wall thickness before the pass.",
                unit="mm",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_thickness",
                "Wall thickness after the pass.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "punch_diameter",
                "Diameter of the punch.",
                unit="mm",
                symbol="d_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "die_angle",
                "Angle of the die to the axis.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param("die_friction", "Friction coefficient at the die.", symbol="μ_d", hard_min=0.0, hard_max=1.0),
            Param("punch_friction", "Friction coefficient at the punch.", symbol="μ_p", hard_min=0.0, hard_max=1.0),
            Param(
                "flow_stress",
                "Mean flow stress in the pass.",
                unit="MPa",
                symbol="σ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_strength",
                "Strength of the wall after the pass.",
                unit="MPa",
                symbol="σ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the punch, for the power.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("reduction", "Reduction of the wall thickness.", "percent", "r"),
            Output("wall_stress", "Stress in the wall behind the die.", "MPa", "σ_w"),
            Output("wall_use", "Stress over strength of the wall.", "percent", "u_w"),
            Output("wall_force", "Force carried by the wall.", "kN", "F_w"),
            Output("punch_force", "Force of the punch.", "kN", "F_p"),
            Output("largest_reduction", "Reduction at which the wall tears.", "percent", "r_x"),
            Output("length_ratio", "Length of the wall after over before.", "1", "λ"),
            Output("power", "Power of the punch.", "kW", "P"),
        ),
        formulas=(
            "B = (μ_d − μ_p)/tan α",
            "σ_w = (2/√3)·σ_m·((1 + B)/B)·(1 − (t_1/t_0)^B)",
            "F_w = σ_w·π·(d_p + t_1)·t_1",
            "F_p = F_w + μ_p·∫p·dA",
        ),
        assumptions=(
            "The wall is thin against the diameter, so it flows in plane strain, with constant flow stress and friction.",
            "The punch runs faster than the wall in the die, so its friction helps to push the wall through.",
        ),
        limitations=(
            "Small angle of the die; work of bending at the entry and exit is not included.",
            "The end strength is that of the ironed wall in simple tension; bottom corners may be weaker.",
        ),
        sources=(SLAB,),
        related=(
            "mechanical/Y-5203",
            "mechanical/Y-6206",
            "mechanical/Y-6209",
        ),
        formula=_formula,
    )
)
