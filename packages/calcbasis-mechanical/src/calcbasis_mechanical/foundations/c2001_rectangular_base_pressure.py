"""mechanical/C-2001 — soil pressure under a rectangular footing with a moment about one axis."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import SCOPE, base_pressure, gb50007, positive, zero

CALC_ID = "mechanical/C-2001"


def _formula(v, ctx):
    b, length = v["width"], v["length"]
    load = v["column_load"] + v["footing_weight"]
    p = base_pressure(load, v["moment"], b, length, CALC_ID)
    if p["contact"] < b * (1.0 - 1e-9):
        ctx.warn(
            "partial_contact",
            f"The resultant lies outside the middle third: only {p['contact']:.4g} m of the {b:g} m base presses on the soil.",
        )
    return {
        "mean_pressure": p["mean"],
        "maximum_pressure": p["max"],
        "minimum_pressure": p["min"],
        "eccentricity": p["e"],
        "eccentricity_ratio": p["e"] / b,
        "contact_length": p["contact"],
        "contact_share": 100.0 * p["contact"] / b,
        "total_load": load,
        "base_area": b * length,
        "section_modulus": length * b**2 / 6.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Soil pressure under a rectangular footing with a moment about one axis (GB 50007)",
        version="1.0.0",
        summary=(
            "Mean, largest and smallest soil pressure under a rectangular footing with a centred load or a moment about one "
            "axis, with the contact length where one edge lifts off, to GB 50007-2011, 5.2.2."
        ),
        keywords=(
            "base pressure",
            "eccentric footing",
            "soil contact pressure",
            "kern",
            "partial contact",
            "基底压力",
            "偏心受压基础",
            "大偏心",
            "独立基础",
            "GB 50007",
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
            positive("width", "Side of the base in the direction in which the moment acts.", "m", "b"),
            positive("length", "Side of the base at right angles to it.", "m", "l"),
        ),
        outputs=(
            Output("mean_pressure", "Mean pressure.", "kPa", "p_k"),
            Output("maximum_pressure", "Largest pressure, at one edge.", "kPa", "p_kmax"),
            Output(
                "minimum_pressure", "Smallest pressure, at the other edge; 0 where the base lifts off.", "kPa", "p_kmin"
            ),
            Output("eccentricity", "Distance of the resultant from the centre.", "m", "e"),
            Output(
                "eccentricity_ratio", "Eccentricity over width; up to 1/6 the whole base is in contact.", "1", "e/b"
            ),
            Output("contact_length", "Length of the base that presses on the soil.", "m", "b_c"),
            Output("contact_share", "Part of the base in contact.", "percent", "κ"),
            Output("total_load", "Vertical load on the soil.", "kN", "N_k"),
            Output("base_area", "Area of the base.", "m**2", "A", intermediate=True),
            Output("section_modulus", "Section modulus of the base.", "m**3", "W", intermediate=True),
        ),
        formulas=(
            "p_k = N_k/A, N_k = F_k + G_k, A = b·l",
            "e = M_k/N_k, W = l·b²/6",
            "e ≤ b/6: p_kmax = p_k + M_k/W, p_kmin = p_k − M_k/W",
            "e > b/6: p_kmax = 2·N_k/(3·l·a), a = b/2 − e, b_c = 3·a, p_kmin = 0",
        ),
        assumptions=(
            "The footing is stiff, so the pressure changes linearly, and soil cannot pull.",
            "moment includes the horizontal force at the top of the footing times the footing height.",
        ),
        limitations=(
            SCOPE,
            "For a moment about one axis only.",
            "Compare the result with the bearing capacity in mechanical/C-2104.",
        ),
        sources=(gb50007("5.2.2, expressions (5.2.2-1) to (5.2.2-4)", "Pressure under centred and eccentric load."),),
        related=("mechanical/C-2104", "mechanical/C-2101", "mechanical/C-4103", "mechanical/C-2008"),
        formula=_formula,
    )
)
