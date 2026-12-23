"""mechanical/C-1006 — column loads moved to the centre of the base."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive, zero

CALC_ID = "mechanical/C-1006"


def _signed(name, text, unit, symbol, reason):
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason=reason)


def _formula(v, ctx):
    column, height = v["column_load"], v["height"]
    load = column + v["footing_weight"]
    if load <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vertical load on the base is {load:.4g} kN. The footing is pulled out of the ground.",
            hint="Check the uplift with mechanical/C-2407, or add weight.",
        )
    mx = v["moment_x"] + v["shear_x"] * height + column * v["offset_x"]
    my = v["moment_y"] + v["shear_y"] * height + column * v["offset_y"]
    return {
        "base_load": load,
        "base_moment_x": mx,
        "base_moment_y": my,
        "base_shear": math.hypot(v["shear_x"], v["shear_y"]),
        "base_moment": math.hypot(mx, my),
        "eccentricity_x": mx / load,
        "eccentricity_y": my / load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column loads moved to the centre of the footing base",
        version="1.0.0",
        summary=(
            "Vertical load, shear and moments at the centre of a footing base from the loads at the foot of a column that "
            "may stand off the centre, with both eccentricities of the resultant."
        ),
        keywords=(
            "load transfer to base",
            "column base reactions",
            "eccentric column",
            "moment at underside of footing",
            "荷载换算",
            "基底中心",
            "柱底内力",
            "偏心柱",
        ),
        inputs=(
            Param("column_load", "Vertical load of the column, downwards positive.", unit="kN", symbol="F"),
            positive(
                "height", "Height from the point where shear acts down to the underside of the footing.", "m", "h"
            ),
            _signed("shear_x", "Horizontal force of the column along x.", "kN", "H_x", "no shear along x"),
            _signed("shear_y", "Horizontal force of the column along y.", "kN", "H_y", "no shear along y"),
            _signed(
                "moment_x", "Moment of the column that presses on the +x edge.", "kN*m", "M_x", "no moment along x"
            ),
            _signed(
                "moment_y", "Moment of the column that presses on the +y edge.", "kN*m", "M_y", "no moment along y"
            ),
            _signed(
                "offset_x",
                "Distance of the column from the centre of the base along x.",
                "m",
                "a_x",
                "column in the middle",
            ),
            _signed(
                "offset_y",
                "Distance of the column from the centre of the base along y.",
                "m",
                "a_y",
                "column in the middle",
            ),
            zero(
                "footing_weight",
                "Weight of the footing and of the soil on it, less buoyancy.",
                "kN",
                "G",
                "weight not given",
            ),
        ),
        outputs=(
            Output("base_load", "Vertical load at the base.", "kN", "N"),
            Output("base_moment_x", "Moment at the base that presses on the +x edge.", "kN*m", "M_bx"),
            Output("base_moment_y", "Moment at the base that presses on the +y edge.", "kN*m", "M_by"),
            Output("base_shear", "Resultant horizontal force.", "kN", "H"),
            Output("base_moment", "Resultant moment, for round bases.", "kN*m", "M_b"),
            Output("eccentricity_x", "Distance of the resultant from the centre along x.", "m", "e_x"),
            Output("eccentricity_y", "Distance of the resultant from the centre along y.", "m", "e_y"),
        ),
        formulas=(
            "N = F + G, H = √(H_x² + H_y²)",
            "M_bx = M_x + H_x·h + F·a_x, M_by = M_y + H_y·h + F·a_y, M_b = √(M_bx² + M_by²)",
            "e_x = M_bx/N, e_y = M_by/N",
        ),
        assumptions=(
            "Moments are named after the direction in which they tilt the footing, not after their axis.",
            "A positive force along x and a positive offset along x both press on the +x edge.",
            "The weight of the footing and of the soil acts in the centre of the base.",
        ),
        limitations=(
            SCOPE,
            "Soil pressure on the side of the footing is left out, which is on the safe side for the base.",
        ),
        sources=(
            gb50007(
                "5.2.2", "The moment for the soil pressure acts at the underside of the footing. The rest is statics."
            ),
        ),
        related=("mechanical/C-1005", "mechanical/C-2001", "mechanical/C-2003", "mechanical/C-2007"),
        formula=_formula,
    )
)
