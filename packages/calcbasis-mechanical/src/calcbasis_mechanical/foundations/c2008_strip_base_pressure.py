"""mechanical/C-2008 — soil pressure under a strip footing below a wall, for one metre of length."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, base_pressure, gb50007, positive, zero

CALC_ID = "mechanical/C-2008"


def _formula(v, ctx):
    b = v["width"]
    load = v["wall_load"] + v["footing_weight"]
    moment = v["moment"] + v["wall_load"] * v["wall_offset"] + v["horizontal_force"] * v["force_height"]
    p = base_pressure(load, moment, b, 1.0, CALC_ID)
    if p["contact"] < b * (1.0 - 1e-9):
        ctx.warn(
            "partial_contact",
            f"The resultant lies outside the middle third: only {p['contact']:.4g} m of the {b:g} m width presses on the soil.",
        )
    return {
        "mean_pressure": p["mean"],
        "maximum_pressure": p["max"],
        "minimum_pressure": p["min"],
        "eccentricity": moment / load,
        "contact_width": p["contact"],
        "contact_share": 100.0 * p["contact"] / b,
        "total_load": load,
        "total_moment": moment,
    }


def _signed(name, text, unit, symbol, reason):
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason=reason)


register(
    Calculation(
        id=CALC_ID,
        name="Soil pressure under a strip footing below a wall (GB 50007)",
        version="1.0.0",
        summary=(
            "Mean, largest and smallest soil pressure for one metre of a strip footing, with a wall that stands off centre, a "
            "moment and a horizontal force, to GB 50007-2011, 5.2.2."
        ),
        keywords=(
            "strip footing",
            "wall footing pressure",
            "continuous footing",
            "wall off centre",
            "条形基础",
            "墙下基础",
            "每延米基底压力",
            "基底压力",
            "GB 50007",
        ),
        inputs=(
            positive("wall_load", "Vertical load of the wall per metre, characteristic combination.", "kN/m", "F_k"),
            zero(
                "footing_weight",
                "Weight of the footing and of the soil on it per metre, less buoyancy.",
                "kN/m",
                "G_k",
                "weight not given: wall_load is then the whole load on the base",
            ),
            positive("width", "Width of the footing.", "m", "b"),
            _signed(
                "wall_offset", "Distance of the wall axis from the middle of the footing.", "m", "e_w", "centred wall"
            ),
            _signed("moment", "Moment at the foot of the wall per metre.", "kN*m/m", "M_0", "no moment"),
            _signed("horizontal_force", "Horizontal force per metre.", "kN/m", "H_k", "no horizontal force"),
            zero(
                "force_height", "Height of the horizontal force above the underside.", "m", "h_H", "no lever arm given"
            ),
        ),
        outputs=(
            Output("mean_pressure", "Mean pressure.", "kPa", "p_k"),
            Output("maximum_pressure", "Largest pressure, at one edge.", "kPa", "p_kmax"),
            Output(
                "minimum_pressure", "Smallest pressure, at the other edge; 0 where the base lifts off.", "kPa", "p_kmin"
            ),
            Output("eccentricity", "Distance of the resultant from the middle, with its sign.", "m", "e"),
            Output("contact_width", "Width that presses on the soil.", "m", "b_c"),
            Output("contact_share", "Part of the width in contact.", "percent", "κ"),
            Output("total_load", "Vertical load on the soil per metre.", "kN/m", "N_k"),
            Output("total_moment", "Moment about the middle of the base per metre.", "kN*m/m", "M_k"),
        ),
        formulas=(
            "N_k = F_k + G_k, M_k = M_0 + F_k·e_w + H_k·h_H, e = M_k/N_k",
            "p_k = N_k/b",
            "|e| ≤ b/6: p_kmax = p_k + 6·|M_k|/b², p_kmin = p_k − 6·|M_k|/b²",
            "|e| > b/6: p_kmax = 2·N_k/(3·a), a = b/2 − |e|, b_c = 3·a, p_kmin = 0",
        ),
        assumptions=(
            "The weight of the footing and of the soil acts in the middle of the base.",
            "Offset, moment and force are positive when they load the same edge; use a minus sign for the opposite direction.",
        ),
        limitations=(SCOPE, "One metre is looked at on its own: loads must not change much along the wall."),
        sources=(gb50007("5.2.2, expressions (5.2.2-1) to (5.2.2-4)", "Applied to a length of 1 m."),),
        related=("mechanical/C-2001", "mechanical/C-2104", "mechanical/C-4005", "mechanical/C-4001"),
        formula=_formula,
    )
)
