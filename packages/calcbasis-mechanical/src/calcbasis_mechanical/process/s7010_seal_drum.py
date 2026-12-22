"""mechanical/S-7010 — liquid seal of a drum or pot."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import MECHANICS, G, positive

CALC_ID = "mechanical/S-7010"


def _formula(v, ctx):
    leg, rho = v["leg_diameter"] / 1000.0, v["liquid_density"]
    head = v["seal_pressure"] * 1000.0 / (rho * G)
    ratio = 0.0 if v["drum_diameter"] is None else (leg / (v["drum_diameter"] / 1000.0)) ** 2
    if ratio >= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the dip leg must be narrower than the drum.",
            hint="Check whether the two diameters were swapped.",
        )
    depth = head * (1.0 - ratio)
    out = {"submergence": depth * 1000.0, "seal_head": head * 1000.0}
    if v["drum_diameter"] is not None:
        out["level_rise"] = (head - depth) * 1000.0
    if v["vacuum"] is not None:
        rise = v["vacuum"] * 1000.0 / (rho * G)
        out["vacuum_rise"] = rise * 1000.0
        out["minimum_leg_height"] = (rise * (1.0 - ratio) + depth) * 1000.0
        out["minimum_drum_diameter"] = max(leg * math.sqrt(rise / depth), leg) * 1000.0
        if v["drum_diameter"] is not None:
            out["level_drop"] = rise * ratio * 1000.0
            if rise * ratio > depth:
                ctx.warn("seal_lost", "The leg sucks the drum down to its lower end: air gets in. Widen the drum.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid seal drum: submergence and diameter",
        version="1.0.0",
        summary=(
            "Depth to which a dip leg must stand in liquid so that gas passes only above a set pressure. For "
            "vacuum in the leg it gives the rise of the liquid and the smallest diameter that keeps the seal."
        ),
        keywords=(
            "liquid seal drum",
            "water seal height",
            "seal pot",
            "dip leg submergence",
            "flare seal drum",
            "vacuum seal leg",
            "barometric seal",
            "水封高度",
            "液封罐",
            "水封罐",
            "插入深度",
            "液封",
            "火炬水封",
        ),
        inputs=(
            positive("seal_pressure", "Gauge pressure in the leg at which gas starts to bubble through.", "kPa", "p_s"),
            positive("leg_diameter", "Inside diameter of the dip leg.", "mm", "d"),
            positive(
                "liquid_density",
                "Density of the seal liquid.",
                "kg/m**3",
                "ρ",
                required=False,
                default=1000.0,
                default_reason="water",
            ),
            positive(
                "drum_diameter",
                "Inside diameter of the upright drum. Left out, the drum counts as very wide.",
                "mm",
                "D",
                required=False,
            ),
            positive("vacuum", "Largest vacuum in the leg, as a positive number.", "kPa", "p_v", required=False),
        ),
        outputs=(
            Output("submergence", "Depth of the end of the leg below the liquid at rest.", "mm", "h_s"),
            Output("seal_head", "Difference of the levels when gas starts to pass.", "mm", "H_s"),
            Output("level_rise", "Rise in the drum when the leg is blown empty.", "mm", "y"),
            Output("vacuum_rise", "Difference of the levels under vacuum.", "mm", "H_v"),
            Output("level_drop", "Fall in the drum under vacuum.", "mm", "x"),
            Output("minimum_leg_height", "Height of the leg above its lower end that the liquid reaches.", "mm", "H_l"),
            Output(
                "minimum_drum_diameter",
                "Smallest drum that keeps the end of the leg covered under vacuum.",
                "mm",
                "D_min",
            ),
        ),
        formulas=(
            "H_s = p_s/(ρ·g)",
            "h_s = H_s·(1 − d²/D²), y = H_s − h_s",
            "H_v = p_v/(ρ·g), x = H_v·d²/D²",
            "H_l = h_s + H_v·(1 − d²/D²)",
            "D_min = d·√(H_v/h_s), at least d",
        ),
        assumptions=(
            ("Liquid at rest and an upright drum; the wall of the leg is thin."),
            ("The drum itself is at atmospheric pressure, or both pressures count from the pressure in the drum."),
        ),
        limitations=(
            (
                "Gas that flows adds the loss of the line and of the bubbles; the drum also needs room for the "
                "gas and for sloshing."
            ),
            ("Keep the level topped up and protect it from frost."),
            ("For flare seal drums follow the standard of the plant for depths and sizes."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-3004",
            "mechanical/S-1003",
        ),
        formula=_formula,
    )
)
