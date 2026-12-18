"""mechanical/G-9405 — equipment on legs: leg forces, overturning and anchorage."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9405"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Forces in a ring of equally spaced supports under vertical load and overturning moment (statics; "
    "the same expression is used for bolt circles and leg-supported vessels in equipment design texts)",
    license_status="public_domain",
    note="For n ≥ 3 supports on a circle of diameter D, Σr² about any diameter is n·D²/8, so the support "
    "furthest from the axis carries W/n ± 4·M/(n·D). Tipping takes place about the line through two adjacent "
    "supports, at D/2·cos(π/n) from the centre.",
)


def _formula(v, ctx):
    n = round(v["legs"])
    weight = v["weight"]
    force = v["lateral_force"]
    diameter = v["leg_circle_diameter"]
    moment = force * v["force_height"]
    bending = 4.0 * moment / (n * diameter)
    least = weight / n - bending
    shear = force / n
    leg_moment = shear * v["leg_length"] * (0.5 if v["leg_base"] == "fixed" else 1.0)
    resisting = weight * diameter / 2.0 * math.cos(math.pi / n)
    if least < 0.0:
        ctx.warn(
            "uplift_at_leg",
            f"The windward leg is in tension by {-least:.3g} kN: it must be anchored for that force.",
        )
    out = {
        "max_leg_compression": weight / n + bending,
        "min_leg_force": least,
        "anchor_tension": max(0.0, -least),
        "leg_shear": shear,
        "leg_moment": leg_moment,
        "overturning_moment": moment,
        "resisting_moment": resisting,
    }
    if moment > 0.0:
        out["stability_ratio"] = resisting / moment
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equipment on legs: leg forces, overturning and anchorage",
        version="1.0.0",
        summary=(
            "Forces in the legs of equipment standing on three or more equally spaced legs under its weight "
            "and a lateral force from wind or earthquake: the largest leg compression, the smallest leg force "
            "and the anchor tension if it is negative, the shear and bending moment in each leg, and the ratio "
            "of resisting to overturning moment."
        ),
        keywords=(
            "equipment support legs",
            "leg supported vessel",
            "overturning check",
            "anchor uplift",
            "support frame",
            "leg axial force",
            "设备支架",
            "设备支腿",
            "倾覆验算",
            "锚栓拉力",
            "支腿轴力",
            "抗倾覆",
        ),
        inputs=(
            Param("weight", "Vertical load on the legs for the case checked.", unit="kN", symbol="W", **_POS),
            Param("lateral_force", "Horizontal force from wind or earthquake.", unit="kN", symbol="H", hard_min=0.0),
            Param(
                "force_height",
                "Height of the horizontal force above the leg bases.",
                unit="m",
                symbol="h_H",
                hard_min=0.0,
            ),
            Param("legs", "Number of equally spaced legs.", unit="1", symbol="n", whole=True, hard_min=3, hard_max=24),
            Param(
                "leg_circle_diameter", "Diameter of the circle through the leg centres.", unit="m", symbol="D", **_POS
            ),
            Param(
                "leg_length",
                "Free length of a leg from its base to the equipment or bracing.",
                unit="m",
                symbol="l",
                **_POS,
            ),
            Param(
                "leg_base",
                "Base condition of the legs for their bending moment; the top is taken as fixed to the equipment.",
                kind="choice",
                choices=("pinned", "fixed"),
            ),
        ),
        outputs=(
            Output("max_leg_compression", "Largest compression in a leg.", "kN", "N_max"),
            Output("min_leg_force", "Smallest leg force; negative means tension.", "kN", "N_min"),
            Output("anchor_tension", "Tension to anchor at one leg (zero if there is no uplift).", "kN", "T_a"),
            Output("leg_shear", "Horizontal shear in each leg.", "kN", "V"),
            Output("leg_moment", "Largest bending moment in each leg.", "kN*m", "M_l"),
            Output(
                "stability_ratio",
                "Resisting moment over overturning moment about the line through two adjacent legs. "
                "Omitted when there is no lateral force.",
                "1",
                "k",
            ),
            Output("overturning_moment", "Overturning moment at the leg bases.", "kN*m", "M", intermediate=True),
            Output(
                "resisting_moment", "Moment of the weight about the tipping line.", "kN*m", "M_R", intermediate=True
            ),
        ),
        formulas=(
            "M = H·h_H",
            "N_max = W/n + 4·M/(n·D)",
            "N_min = W/n − 4·M/(n·D)",
            "V = H/n",
            "M_l = V·l (pinned base) or V·l/2 (fixed base)",
            "k = W·(D/2)·cos(π/n)/M",
        ),
        assumptions=(
            "The equipment is rigid compared with the legs, the legs are identical, and the lateral force "
            "can act in any direction, so the worst leg position is used.",
            "The lateral force is shared equally between the legs.",
            "With a pinned base each leg is a cantilever from the equipment; with a fixed base it bends in "
            "double curvature.",
        ),
        limitations=(
            "Check the lightest weight (empty) case for uplift and overturning and the heaviest (operating "
            "or test) case for compression; this calculation handles one case at a time.",
            "Load factors, the required stability ratio and the design of legs, base plates and anchors "
            "depend on the design standard and are not included.",
            "Braced legs, skirts, saddles and lug supports are different load paths.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9307", "mechanical/G-9104"),
        formula=_formula,
    )
)
