"""mechanical/X-1207 — activity constants from an azeotrope or one equilibrium point."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._activity import ACTIVITY
from ._common import inner_fraction, positive

CALC_ID = "mechanical/X-1207"


def _formula(v, ctx):
    x, y = v["liquid_fraction"], v["vapor_fraction"]
    y, rest = x if y is None else y, 1.0 - x
    g1 = y * v["pressure"] / (x * v["vapor_pressure_1"])
    g2 = (1.0 - y) * v["pressure"] / (rest * v["vapor_pressure_2"])
    log1, log2 = math.log(g1), math.log(g2)
    out = {
        "gamma_1": g1,
        "gamma_2": g2,
        "margules_12": (rest - x) * log1 / rest**2 + 2.0 * log2 / x,
        "margules_21": (x - rest) * log2 / x**2 + 2.0 * log1 / rest,
    }
    if log1 * log2 > 0.0:
        a12 = log1 * (1.0 + rest * log2 / (x * log1)) ** 2
        a21 = log2 * (1.0 + x * log1 / (rest * log2)) ** 2
        out.update(van_laar_12=a12, van_laar_21=a21)
        if max(a12, a21) < 100.0:
            out.update(van_laar_gamma_1=math.exp(a12), van_laar_gamma_2=math.exp(a21))
    else:
        ctx.warn("no_van_laar", "One coefficient is above and one below 1: van Laar cannot describe this point.")
    if min(x, rest) < 0.05:
        ctx.warn("near_pure", "The point lies close to a pure component: one constant is uncertain.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Van Laar and Margules constants from an azeotrope or one equilibrium point",
        version="1.0.0",
        summary=(
            "Constants of the van Laar and Margules equations from the composition of an azeotrope, or from one "
            "measured pair of liquid and vapour, with the vapour pressures at that temperature."
        ),
        keywords=(
            "van Laar constants from azeotrope",
            "Margules parameters from azeotropic data",
            "activity coefficients from one VLE point",
            "estimate activity constants",
            "由共沸点求活度系数",
            "范拉尔常数",
            "马居尔常数",
            "共沸数据回归",
            "由汽液平衡数据求活度系数",
        ),
        inputs=(
            inner_fraction(
                "liquid_fraction", "Mole fraction of component 1 in the liquid; that of the azeotrope.", "x_1"
            ),
            inner_fraction(
                "vapor_fraction",
                "Mole fraction of component 1 in the vapour; leave it out for an azeotrope.",
                "y_1",
                required=False,
            ),
            positive("pressure", "Absolute pressure of the point.", "kPa", "P"),
            positive(
                "vapor_pressure_1", "Vapour pressure of pure component 1 at the temperature of the point.", "kPa", "p_1"
            ),
            positive(
                "vapor_pressure_2", "Vapour pressure of pure component 2 at the temperature of the point.", "kPa", "p_2"
            ),
        ),
        outputs=(
            Output("gamma_1", "Activity coefficient of component 1.", "1", "γ_1"),
            Output("gamma_2", "Activity coefficient of component 2.", "1", "γ_2"),
            Output("van_laar_12", "Constant A_12 of van Laar.", "1", "A_L12"),
            Output("van_laar_21", "Constant A_21 of van Laar.", "1", "A_L21"),
            Output("margules_12", "Constant A_12 of Margules.", "1", "A_M12"),
            Output("margules_21", "Constant A_21 of Margules.", "1", "A_M21"),
            Output("van_laar_gamma_1", "Coefficient of component 1 at infinite dilution after van Laar.", "1", "γ_1d"),
            Output("van_laar_gamma_2", "Coefficient of component 2 at infinite dilution after van Laar.", "1", "γ_2d"),
        ),
        formulas=(
            "γ_1 = y_1·P/(x_1·p_1), γ_2 = (1 − y_1)·P/[(1 − x_1)·p_2]; y_1 = x_1 at an azeotrope",
            "A_L12 = ln γ_1·[1 + x_2·ln γ_2/(x_1·ln γ_1)]², A_L21 = ln γ_2·[1 + x_1·ln γ_1/(x_2·ln γ_2)]²",
            "A_M12 = (x_2 − x_1)·ln γ_1/x_2² + 2·ln γ_2/x_1",
            "A_M21 = (x_1 − x_2)·ln γ_2/x_1² + 2·ln γ_1/x_2",
            "γ_1d = exp A_L12, γ_2d = exp A_L21",
        ),
        assumptions=(
            "Ideal gas as vapour and no effect of the pressure on the liquid.",
            "Both equations go exactly through the one point.",
        ),
        limitations=(
            (
                "A point near a pure component fixes one of the constants poorly: a small error of the composition "
                "changes it a lot."
            ),
            (
                "The two equations differ away from the point. If they give quite different values, more data are "
                "needed."
            ),
            "Wilson constants cannot be found uniquely from one point.",
        ),
        sources=(ACTIVITY,),
        related=(
            "mechanical/X-1203",
            "mechanical/X-1213",
            "mechanical/X-2301",
        ),
        formula=_formula,
    )
)
