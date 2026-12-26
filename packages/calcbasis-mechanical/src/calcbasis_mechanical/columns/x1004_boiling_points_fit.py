"""mechanical/X-1004 — vapour pressure through two or three boiling points."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._antoine import Antoine
from ._common import R_GAS, ZERO, one_of, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-1004"


FIT = own(
    "Antoine equation through given points",
    "Two points: the integrated Clausius-Clapeyron equation with a constant heat of vaporization. Three points: the "
    "Antoine equation is linear in A, C and A·C − B.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "temperature", "pressure")
    if (v["temperature_3"] is None) != (v["pressure_3"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a third point needs temperature_3 and pressure_3.", hint="Give both or none."
        )
    points = [(v[f"temperature_{i}"], v[f"pressure_{i}"]) for i in (1, 2, 3) if v[f"temperature_{i}"] is not None]
    points.sort()
    for (t1, p1), (t2, p2) in zip(points, points[1:], strict=False):
        if t2 - t1 < 1e-6 or p2 <= p1:
            raise value_error(
                CALC_ID, "the vapour pressure must rise from point to point.", "Check temperatures and pressures."
            )
    (t1, y1), (t2, y2) = ((t, math.log10(p)) for t, p in points[:2])
    if len(points) == 2:
        c = ZERO
    else:
        t3, y3 = points[2][0], math.log10(points[2][1])
        rise, further = (y2 - y1) / (t2 - t1), (y3 - y1) / (t3 - t1)
        if rise - further <= 1e-9 * rise:
            raise scope_error(
                CALC_ID, "lg p over t does not bend downwards.", "A vapour pressure does; check the three points."
            )
        c = (further * t3 - rise * t2) / (rise - further)
    if t1 + c <= 0.0:
        raise scope_error(CALC_ID, "the points give a pole above the lowest temperature.", "Check the three points.")
    b = (y2 - y1) / (1.0 / (t1 + c) - 1.0 / (t2 + c))
    fluid = Antoine(CALC_ID, y1 + b / (t1 + c), b, c, 1.0, math.log(10.0), 0.0)
    if name == "temperature":
        t, p = v["temperature"], fluid.pressure(v["temperature"])
    else:
        t, p = fluid.temperature(v["pressure"]), v["pressure"]
    if not points[0][0] - 1e-9 <= t <= points[-1][0] + 1e-9:
        ctx.warn("extrapolated", "The state lies outside the given points: the result is an extrapolation.")
    return {
        "vapor_pressure": p,
        "boiling_temperature": t,
        "constant_a": fluid.a,
        "constant_b": b,
        "constant_c": c,
        "heat_of_vaporization": R_GAS * (t + ZERO) ** 2 * fluid.slope(t) / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vapour pressure curve through two or three known boiling points",
        version="1.0.0",
        summary=(
            "Antoine constants through two or three known pairs of temperature and vapour pressure, and with them "
            "the boiling point at another pressure, the vapour pressure at another temperature and the heat of "
            "vaporization."
        ),
        keywords=(
            "fit Antoine constants",
            "boiling point correction for pressure",
            "Clausius-Clapeyron equation",
            "boiling point under vacuum from atmospheric",
            "vapour pressure from two points",
            "pressure temperature nomograph",
            "由两点求蒸气压",
            "克劳修斯克拉佩龙方程",
            "沸点随压力变化",
            "减压蒸馏沸点换算",
            "安托因常数拟合",
            "常压沸点换算",
        ),
        inputs=(
            temperature("temperature_1", "First temperature.", "t_1"),
            positive("pressure_1", "Vapour pressure at the first temperature.", "kPa", "p_1"),
            temperature("temperature_2", "Second temperature.", "t_2"),
            positive("pressure_2", "Vapour pressure at the second temperature.", "kPa", "p_2"),
            temperature(
                "temperature_3",
                "Third temperature; without it C is 273.15 °C (Clausius-Clapeyron).",
                "t_3",
                required=False,
            ),
            positive("pressure_3", "Vapour pressure at the third temperature.", "kPa", "p_3", required=False),
            temperature("temperature", "Temperature at which the vapour pressure is wanted.", "t", required=False),
            positive("pressure", "Absolute pressure at which the boiling point is wanted.", "kPa", "p", required=False),
        ),
        outputs=(
            Output("vapor_pressure", "Vapour pressure at the given temperature, or the given pressure.", "kPa", "p_s"),
            Output(
                "boiling_temperature", "Boiling point at the given pressure, or the given temperature.", "degC", "t_s"
            ),
            Output("constant_a", "Antoine constant A for log10, kPa and °C.", "1", "A"),
            Output("constant_b", "Antoine constant B for log10, kPa and °C.", "1", "B"),
            Output("constant_c", "Antoine constant C for log10, kPa and °C.", "1", "C"),
            Output(
                "heat_of_vaporization",
                "Molar heat of vaporization at this point, for an ideal vapour.",
                "kJ/mol",
                "H_v",
            ),
        ),
        formulas=(
            "y_i = lg(p_i/kPa)",
            "two points: C = 273.15, B = (y_2 − y_1)/[1/(t_1 + C) − 1/(t_2 + C)]",
            "three points: y_i·t_i = A·t_i − C·y_i + (A·C − B), solved for A, B and C",
            "A = y_1 + B/(t_1 + C)",
            "p_s = 10^[A − B/(t + C)] kPa, t_s = B/(A − lg p) − C",
            "H_v = R·T²·B·ln 10/(t + C)²",
        ),
        assumptions=(
            "With two points the heat of vaporization is constant and the vapour an ideal gas.",
            "The curve goes through the points exactly, so an error of a point goes into the result.",
        ),
        limitations=(
            "Points that lie close together give poor constants; take them on both sides of the wanted state.",
            "Far outside the points the curve can be wrong by a lot. The calculation warns outside of them.",
        ),
        sources=(FIT,),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1401",
            "mechanical/X-2307",
        ),
        formula=_formula,
    )
)
