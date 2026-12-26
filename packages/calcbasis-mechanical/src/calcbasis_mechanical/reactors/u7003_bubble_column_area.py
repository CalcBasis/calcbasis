"""mechanical/U-7003 — interfacial area in a bubble column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._bubbles import BUBBLE_REVIEW, Liquid
from ._common import missing, own, positive

CALC_ID = "mechanical/U-7003"


def _formula(v, ctx):
    e, size = v["holdup"], v["bubble_diameter"]
    if size is None:
        names = ("column_diameter", "liquid_density", "liquid_viscosity", "surface_tension")
        if any(v[n] is None for n in names):
            raise missing(
                CALC_ID,
                "without the bubble diameter the correlation needs the column and the liquid.",
                f"Give {', '.join(names)}.",
            )
        d, fluid = v["column_diameter"], Liquid(v)
        area = math.sqrt(fluid.bond(d)) * fluid.galilei(d) ** 0.1 * e**1.13 / (3.0 * d)
        size = 6000.0 * e / area
        if e > 0.14:
            ctx.warn("outside_tests", "The correlation was measured up to a holdup of 0.14.")
    else:
        area = 6000.0 * e / size
    out = {
        "area": area,
        "area_liquid": area / (1.0 - e),
        "bubble_diameter_result": size,
        "bubble_number": 0.006 * e / (math.pi * (size / 1000.0) ** 3),
    }
    if v["aerated_volume"] is not None:
        out["total_area"] = area * v["aerated_volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Interfacial area and bubble diameter in a bubble column",
        version="1.0.0",
        summary=(
            "Area between gas and liquid per volume of a bubble column from the holdup and the size of the "
            "bubbles, or by the correlation of Akita and Yoshida from the liquid, the column and the holdup."
        ),
        keywords=(
            "bubble column interfacial area",
            "specific interfacial area",
            "Sauter diameter bubbles",
            "gas liquid area per volume",
            "鼓泡塔相界面积",
            "比相界面积",
            "气泡直径",
            "索特直径",
            "气液接触面积",
        ),
        inputs=(
            Param(
                "holdup",
                "Gas holdup (see U-7001).",
                unit="1",
                symbol="ε_G",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.7,
            ),
            positive(
                "bubble_diameter",
                "Mean diameter of the bubbles, volume over surface. Leave out to use the correlation.",
                "mm",
                "d_b",
                required=False,
            ),
            positive(
                "column_diameter", "Inner diameter of the column, for the correlation.", "m", "d_c", required=False
            ),
            positive("liquid_density", "Density of the liquid, for the correlation.", "kg/m**3", "ρ_L", required=False),
            positive(
                "liquid_viscosity", "Viscosity of the liquid, for the correlation.", "mPa*s", "μ_L", required=False
            ),
            positive(
                "surface_tension", "Surface tension of the liquid, for the correlation.", "mN/m", "σ_L", required=False
            ),
            positive("aerated_volume", "Volume of liquid and gas, for the whole area.", "m**3", "V_g", required=False),
        ),
        outputs=(
            Output("area", "Interfacial area per volume of liquid and gas.", "m**2/m**3", "a_G"),
            Output("area_liquid", "Interfacial area per volume of liquid.", "m**2/m**3", "a_L"),
            Output("bubble_diameter_result", "Mean diameter of the bubbles.", "mm", "d_s"),
            Output("total_area", "Whole interfacial area.", "m**2", "A_G"),
            Output("bubble_number", "Bubbles per litre of liquid and gas, if all had this size.", "1", "n_B"),
        ),
        formulas=(
            "a_G = 6·ε_G/d_b, a_L = a_G/(1 − ε_G), A_G = a_G·V_g",
            "correlation: a_G = (1/(3·d_c))·Bo^0.5·Ga^0.1·ε_G^1.13, d_s = 6·ε_G/a_G",
            "Bo = g·d_c²·ρ_L/σ_L, Ga = g·d_c³·ρ_L²/μ_L², n_B = 0.001·6·ε_G/(π·d_s³)",
        ),
        assumptions=("Bubbles as spheres of the same volume over surface; coarse sparger for the correlation.",),
        limitations=(
            "The correlation was measured up to a holdup of 0.14.",
            "Bubble sizes read from photographs at the wall are often too small.",
            "In churning flow large bubbles carry most of the gas but little of the area.",
        ),
        sources=(
            BUBBLE_REVIEW,
            own("Spheres in a volume", "Surface over volume of a sphere times the holdup."),
        ),
        related=(
            "mechanical/U-7001",
            "mechanical/U-7004",
            "mechanical/S-7009",
        ),
        formula=_formula,
    )
)
