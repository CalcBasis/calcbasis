"""mechanical/C-2005 — Soil pressure under an eight-sided footing with a moment."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, gb50135, positive, zero
from ._shapes import INERTIA, octagon, pressure

CALC_ID = "mechanical/C-2005"


def _formula(v, ctx):
    load = v["column_load"] + v["footing_weight"]
    b = v["width"]
    corner = v["direction"] == "corner"
    edge = b / 2.0 / (math.cos(math.pi / 8.0) if corner else 1.0)
    modulus = INERTIA * b**4 / edge
    p = pressure(load, v["moment"], edge, modulus, lambda x: octagon(b, corner, x), CALC_ID)
    if p["share"] < 75.0 * (1.0 - 1e-9):
        ctx.warn(
            "large_lift_off",
            f"Only {p['share']:.3g} % of the base presses on the soil. GB 50135 wants at least 75 % (7.2.3).",
        )
    elif p["share"] < 100.0:
        ctx.warn("partial_contact", f"One edge lifts off: {p['share']:.3g} % of the base presses on the soil.")
    return {
        "mean_pressure": p["mean"],
        "maximum_pressure": p["max"],
        "minimum_pressure": p["min"],
        "eccentricity": p["e"],
        "kern_radius": p["kern"],
        "contact_width": p["contact"],
        "contact_share": p["share"],
        "total_load": load,
        "base_area": p["area"],
        "section_modulus": modulus,
        "edge_distance": edge,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Soil pressure under an eight-sided footing with a moment",
        version="1.0.0",
        summary=(
            "Mean, largest and smallest soil pressure under a regular eight-sided footing, as used below process towers, with the moment towards a side or towards a corner, also where one side lifts off."
        ),
        keywords=(
            "octagonal footing",
            "tower foundation",
            "vertical vessel foundation",
            "base pressure",
            "partial contact",
            "八边形基础",
            "塔器基础",
            "基底压力",
            "基底脱开",
        ),
        inputs=(
            positive("column_load", "Vertical load on top of the footing, characteristic combination.", "kN", "F_k"),
            zero(
                "footing_weight",
                "Weight of the footing and of the soil on it, less buoyancy.",
                "kN",
                "G_k",
                "weight not given: column_load is then the whole load on the base",
            ),
            zero("moment", "Moment at the underside of the footing.", "kN*m", "M_k", "centred load"),
            positive("width", "Distance between two parallel sides.", "m", "b"),
            Param(
                "direction",
                "Where the moment presses: on a corner or on a flat side.",
                kind="choice",
                choices=("corner", "side"),
                default="corner",
                default_reason="gives the larger pressure as long as the whole base is in contact; wind can blow from anywhere",
            ),
        ),
        outputs=(
            Output("mean_pressure", "Mean pressure over the whole base.", "kPa", "p_k"),
            Output("maximum_pressure", "Largest pressure, at one edge.", "kPa", "p_kmax"),
            Output("minimum_pressure", "Smallest pressure; 0 where the base lifts off.", "kPa", "p_kmin"),
            Output("eccentricity", "Distance of the resultant from the centre.", "m", "e"),
            Output("kern_radius", "Largest eccentricity with the whole base in contact.", "m", "e_0"),
            Output("contact_width", "Width of the base that presses on the soil, from the loaded edge.", "m", "a_c"),
            Output("contact_share", "Part of the base area in contact.", "percent", "κ"),
            Output("total_load", "Vertical load on the soil.", "kN", "N_k"),
            Output("base_area", "Area of the base.", "m**2", "A", intermediate=True),
            Output("section_modulus", "Section modulus of the base.", "m**3", "W", intermediate=True),
            Output("edge_distance", "Distance from the centre to the pressed corner or side.", "m", "c"),
        ),
        formulas=(
            "N_k = F_k + G_k, A = 0.8284·b², I = 0.05474·b⁴ about every axis",
            "c = b/2 for a side, c = 0.5412·b for a corner, W = I/c",
            "e = M_k/N_k, e_0 = W/A, p_k = N_k/A",
            "e ≤ e_0: p_kmax = p_k + M_k/W, p_kmin = p_k − M_k/W",
            "e > e_0: p_kmin = 0; p_kmax and a_c from the equilibrium of load and moment",
        ),
        assumptions=(
            "The footing is stiff, so the pressure changes linearly, and soil cannot pull.",
            "moment includes the horizontal force at the top of the footing times the footing height.",
        ),
        limitations=(
            SCOPE,
            "No code gives this shape. The limits for lift-off are those for round bases of high structures.",
            "Compare the result with the bearing capacity in mechanical/C-2104.",
        ),
        sources=(
            gb50135("7.2.2 and 7.2.3", "Rules for linear pressure and for lift-off, used here for eight sides."),
            gb50007("5.2.2", "Pressure under centred and eccentric load."),
        ),
        related=("mechanical/C-2003", "mechanical/C-2009", "mechanical/C-2104", "mechanical/C-1006"),
        formula=_formula,
    )
)
