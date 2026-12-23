"""mechanical/C-2003 — Soil pressure under a round footing with a moment (GB 50135)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._gb import SCOPE, gb50007, gb50135, positive, zero
from ._shapes import disc, pressure

CALC_ID = "mechanical/C-2003"


def _formula(v, ctx):
    load = v["column_load"] + v["footing_weight"]
    radius = v["diameter"] / 2.0
    modulus = math.pi * radius**3 / 4.0
    p = pressure(load, v["moment"], radius, modulus, lambda x: disc(radius, x), CALC_ID)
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
        "pressure_factor": load / (p["max"] * radius**2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Soil pressure under a round footing with a moment (GB 50135)",
        version="1.0.0",
        summary=(
            "Mean, largest and smallest soil pressure under a round footing with a centred or eccentric load, also where one side lifts off, to GB 50135-2019, 7.2.2 and 7.2.3."
        ),
        keywords=(
            "circular footing",
            "round foundation pressure",
            "base pressure",
            "partial contact",
            "lift off",
            "圆形基础",
            "基底压力",
            "基底脱开",
            "高耸结构",
            "GB 50135",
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
            positive("diameter", "Diameter of the base.", "m", "d"),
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
            Output("pressure_factor", "Factor ξ of GB 50135, Table H.0.1: load over p_kmax·r_1².", "1", "ξ"),
        ),
        formulas=(
            "N_k = F_k + G_k, r_1 = d/2, A = π·r_1², W = π·r_1³/4",
            "e = M_k/N_k, e_0 = W/A = d/8, p_k = N_k/A",
            "e ≤ e_0: p_kmax = p_k + M_k/W, p_kmin = p_k − M_k/W",
            "e > e_0: p_kmax = N_k/(ξ·r_1²), p_kmin = 0; ξ and a_c from the equilibrium of load and moment",
        ),
        assumptions=(
            "The footing is stiff, so the pressure changes linearly, and soil cannot pull.",
            "moment includes the horizontal force at the top of the footing times the footing height.",
        ),
        limitations=(
            SCOPE,
            "Compare the result with the bearing capacity in mechanical/C-2104.",
        ),
        sources=(
            gb50135(
                "7.2.2, 7.2.3 and Appendix H",
                "Pressure under round and ring-shaped bases; Table H.0.1 was used for checks.",
            ),
            gb50007("5.2.2", "Pressure under centred and eccentric load."),
        ),
        related=(
            "mechanical/C-2004",
            "mechanical/C-2005",
            "mechanical/C-2009",
            "mechanical/C-2104",
            "mechanical/C-1006",
        ),
        formula=_formula,
    )
)
