"""mechanical/X-3208 — tray efficiency from measured compositions."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import fraction, one_of, own, positive, scope_error, value_error
from ._stages import liquid, vapor

CALC_ID = "mechanical/X-3208"


MURPHREE = own(
    "Definition of the Murphree efficiency",
    "The efficiency is a definition; that of a section is derived from it for straight lines (known after Lewis).",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "relative_volatility", "equilibrium_slope")
    x, below, above = v["liquid_out"], v["vapor_in"], v["vapor_out"]
    if name == "relative_volatility":
        a = v[name]
        ye, xe, slope = vapor(a, x), liquid(a, above), a / (1.0 + (a - 1.0) * x) ** 2
    else:
        ye, xe, slope = v[name] * x, above / v[name], v[name]
        if ye > 1.0:
            raise scope_error(CALC_ID, "the equilibrium vapour has more than 100 %.", "Check the slope.")
    if abs(ye - below) < 1e-9:
        raise scope_error(CALC_ID, "vapour from below and liquid are in equilibrium already.", "Check the samples.")
    best = (above - below) / (ye - below)
    if best < 0.0:
        raise value_error(CALC_ID, "the vapour moves away from equilibrium.", "Check which samples belong together.")
    out = {"vapor_efficiency": best, "equilibrium_vapor": ye, "equilibrium_liquid": xe}
    if v["liquid_in"] is not None:
        if abs(v["liquid_in"] - xe) < 1e-9:
            raise scope_error(CALC_ID, "liquid from above and vapour are in equilibrium already.", "Check the samples.")
        out["liquid_efficiency"] = (v["liquid_in"] - x) / (v["liquid_in"] - xe)
    if v["vapor_liquid_ratio"] is not None:
        s = slope * v["vapor_liquid_ratio"]
        out["stripping_factor"] = s
        inside = best * (s - 1.0)
        if inside <= -1.0:
            raise scope_error(CALC_ID, "the efficiency of a section has no solution.", "Leave out vapor_liquid_ratio.")
        out["section_efficiency"] = best if abs(s - 1.0) < 1e-9 else math.log1p(inside) / math.log(s)
    if best > 1.0:
        ctx.warn("above_one", "The efficiency is above 1: possible on a large tray, but check the samples first.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Murphree efficiency of a tray from measured compositions",
        version="1.0.0",
        summary=(
            "Murphree efficiency of a tray, for the vapour and for the liquid, from samples above and below it "
            "and the equilibrium, with the section efficiency that belongs to it."
        ),
        keywords=(
            "Murphree efficiency from measured data",
            "tray efficiency test",
            "vapour phase efficiency of a tray",
            "liquid phase Murphree efficiency",
            "overall efficiency from Murphree efficiency",
            "evaluate tray samples",
            "默弗里效率",
            "单板效率测定",
            "气相单板效率",
            "液相单板效率",
            "塔板效率实验",
            "由组成求板效率",
        ),
        inputs=(
            fraction("vapor_in", "Mole fraction in the vapour that enters from below.", "y_i"),
            fraction("vapor_out", "Mole fraction in the vapour that leaves the tray.", "y_o"),
            fraction("liquid_out", "Mole fraction in the liquid that leaves the tray.", "x_o"),
            fraction(
                "liquid_in",
                "Mole fraction in the liquid that comes from above, for the liquid efficiency.",
                "x_i",
                required=False,
            ),
            positive(
                "relative_volatility",
                "Relative volatility of the component against the other one.",
                "1",
                "α",
                required=False,
            ),
            positive("equilibrium_slope", "Slope m of a straight equilibrium line y = m·x.", "1", "m", required=False),
            positive(
                "vapor_liquid_ratio",
                "Moles of vapour per mole of liquid, for the section efficiency.",
                "1",
                "r_V",
                required=False,
            ),
        ),
        outputs=(
            Output("vapor_efficiency", "Murphree efficiency of the vapour.", "1", "E_V"),
            Output("liquid_efficiency", "Murphree efficiency of the liquid.", "1", "E_L"),
            Output(
                "equilibrium_vapor",
                "Mole fraction in vapour that is in equilibrium with the liquid that leaves.",
                "1",
                "y_e",
            ),
            Output(
                "equilibrium_liquid",
                "Mole fraction in liquid that is in equilibrium with the vapour that leaves.",
                "1",
                "x_e",
            ),
            Output("stripping_factor", "Slope of the equilibrium line at the tray times vapour over liquid.", "1", "S"),
            Output("section_efficiency", "Ideal stages over real trays for a section of such trays.", "1", "E_o"),
        ),
        formulas=(
            "y_e = α·x_o/[1 + (α − 1)·x_o] or m·x_o",
            "x_e = y_o/[α − (α − 1)·y_o] or y_o/m",
            "E_V = (y_o − y_i)/(y_e − y_i)",
            "E_L = (x_i − x_o)/(x_i − x_e)",
            "S = r_V·dy_e/dx_o",
            "E_o = ln[1 + E_V·(S − 1)]/ln S, E_o = E_V for S = 1",
        ),
        assumptions=(
            "Two components, or one component that is thin in both phases.",
            "The samples are mean values over the tray at a steady state.",
            "The section efficiency takes the equilibrium line and the operating line as straight.",
        ),
        limitations=(
            (
                "Small differences of composition are the result: errors of analysis weigh heavily when the steps are "
                "short."
            ),
            "On a large tray the liquid is not mixed, and the Murphree efficiency can be above 1.",
            "Vapour samples with droplets give a wrong value.",
        ),
        sources=(MURPHREE,),
        related=(
            "mechanical/S-4010",
            "mechanical/X-7301",
            "mechanical/X-2012",
            "mechanical/S-4012",
        ),
        formula=_formula,
    )
)
