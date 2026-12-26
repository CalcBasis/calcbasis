"""mechanical/Y-5308 — tube hydroforming: axial and closing force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HYDROFORM_FORCES, ring_inertia, round_area, scope_error

CALC_ID = "mechanical/Y-5308"


def _formula(v, ctx):
    wall, outer = v["thickness"], v["outer_diameter"]
    if wall > outer / 10.0:
        raise scope_error(CALC_ID, "the wall is thicker than a tenth of the diameter.", "Use a thick-wall model.")
    inner, area = outer - 2.0 * wall, math.pi * (outer - wall) * wall
    seal = v["pressure"] * round_area(inner)
    rub = v["friction"] * v["pressure"] * math.pi * inner * v["guide_length"]
    push = v["axial_stress"] * area
    out = {
        "seal_force": seal / 1000.0,
        "friction_force": rub / 1000.0,
        "wall_force": push / 1000.0,
        "axial_force": (seal + rub + push) / 1000.0,
        "closing_force": v["safety"] * v["pressure"] * v["part_length"] * v["part_width"] / 1000.0,
    }
    if push > 0.0:
        # Euler, both ends clamped, steel: π²·E·I/(l/2)²
        out["buckling_length"] = 2.0 * math.pi * math.sqrt(206000.0 * ring_inertia(outer, inner) / push)
    if rub > push + seal:
        ctx.warn(
            "mostly_friction",
            "Most of the force goes into friction: the metal will not reach the die; shorten the guide.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube hydroforming: axial and closing force",
        version="1.0.0",
        summary="Force of the axial cylinders of a hydroforming press from the seal against the pressure, the friction in the guides and the push on the wall, and the force that keeps the die closed.",
        keywords=(
            "tube hydroforming",
            "axial feed",
            "closing force",
            "sealing force",
            "press tonnage",
            "内高压成形",
            "轴向进给力",
            "合模力",
            "密封力",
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
            Param("thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("pressure", "Pressure in the tube.", unit="MPa", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "guide_length",
                "Length of the guide that the tube slides through at one end.",
                unit="mm",
                symbol="l_g",
                hard_min=0.0,
            ),
            Param("friction", "Friction coefficient in the guide.", symbol="μ", hard_min=0.0, hard_max=1.0),
            Param(
                "axial_stress",
                "Axial stress put on the wall to feed it, at most its flow stress.",
                unit="MPa",
                symbol="σ_a",
                hard_min=0.0,
            ),
            Param(
                "part_length",
                "Length of the part along the die.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "part_width",
                "Mean width of the part seen along the closing stroke, inside the wall.",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "safety",
                "Factor on the closing force.",
                symbol="S",
                required=False,
                default=1.0,
                default_reason="no margin",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("seal_force", "Force that the pressure puts on the plunger.", "kN", "F_s"),
            Output("friction_force", "Friction in the guide.", "kN", "F_r"),
            Output("wall_force", "Force that pushes the wall.", "kN", "F_w"),
            Output("axial_force", "Force of one axial cylinder.", "kN", "F_a"),
            Output("closing_force", "Force that keeps the die closed.", "kN", "F_c"),
            Output(
                "buckling_length",
                "Free length at which the empty tube would buckle elastically under the wall force, clamped at both ends.",
                "mm",
                "l_k",
            ),
        ),
        formulas=(
            "F_s = p·π·(D − 2·t)²/4",
            "F_r = μ·p·π·(D − 2·t)·l_g",
            "F_w = σ_a·π·(D − t)·t",
            "F_a = F_s + F_r + F_w, F_c = S·p·L·w",
        ),
        assumptions=(
            "The pressure presses the tube fully against the guide; friction is in proportion to it.",
            "The buckling length holds for steel.",
        ),
        limitations=(
            "Tubes with a plastic axial load buckle and wrinkle at much shorter lengths than the elastic one given here.",
            "At the end of forming the feed stops, so the highest pressure and the highest axial stress need not act together.",
        ),
        sources=(HYDROFORM_FORCES,),
        related=(
            "mechanical/Y-5306",
            "mechanical/Y-5506",
            "mechanical/Y-7105",
        ),
        formula=_formula,
    )
)
