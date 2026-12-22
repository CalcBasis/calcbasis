"""mechanical/L-4405 — wind load on horizontal vessels and exchangers, GB 51006-2014 7.4.6, 7.4.9 and 7.4.14."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4405"


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"] * v["gust_factor"]
    diameter = v["outside_diameter"] + 2.0 * v["insulation"] / 1000.0 + 0.45
    tiers, row = int(v["tiers"]), int(v["row"])
    side, end = diameter * v["length"], math.pi * diameter**2 / 4.0
    shape = 1.2 if tiers > 1 else 0.7
    one = shape * pressure * side * tiers
    if row > 3:
        ctx.warn("row_limit", "The force across an even row is limited to three times that of the largest stack.")
    return {
        "transverse_force": one * min(row, 3),
        "transverse_force_one": one,
        "longitudinal_force_one": 1.3 * pressure * end * tiers,
        "transverse_shape_coefficient": shape,
        "effective_diameter": diameter,
        "design_pressure": pressure / (v["height_factor"] * v["gust_factor"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on horizontal vessels and heat exchangers (GB 51006)",
        version="1.0.0",
        summary="Wind force across and along horizontal vessels, single or stacked, and across a row of them on a frame, to GB 51006-2014.",
        keywords=(
            "GB 51006",
            "horizontal vessel wind load",
            "heat exchanger",
            "stacked exchangers",
            "row of vessels",
            "卧式容器风荷载",
            "换热器风荷载",
            "重叠布置",
            "卧式设备",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure of the site (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor of the wind pressure at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "condition",
                "Load condition; the water test uses 0.15 and work with an outdoor crane 0.30 kN/m² instead of the site pressure.",
                kind="choice",
                choices=CONDITIONS,
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "gust_factor",
                "Along-wind vibration factor at the level (mechanical/L-4201).",
                symbol="β_z",
                default=1.0,
                default_reason="Stiff structure, no vibration factor.",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the shell.",
                unit="m",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "insulation",
                "Thickness of the insulation.",
                unit="mm",
                symbol="t_i",
                default=0.0,
                default_reason="Not insulated.",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "length",
                "Length of the vessel.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "tiers",
                "Number of vessels on top of each other.",
                symbol="n_t",
                whole=True,
                default=1,
                default_reason="Single vessel.",
                hard_min=1,
                hard_max=4,
            ),
            Param(
                "row",
                "Number of equal vessels or stacks side by side, evenly spaced on a frame level.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="One vessel.",
                hard_min=1,
                hard_max=100,
            ),
        ),
        outputs=(
            Output("transverse_force", "Wind force across the whole row.", "kN", "F_t"),
            Output("transverse_force_one", "Wind force across one vessel or stack.", "kN", "F_1"),
            Output("longitudinal_force_one", "Wind force along one vessel or stack.", "kN", "F_l"),
            Output("transverse_shape_coefficient", "Shape coefficient across the vessel.", "1", "μ_s"),
            Output("effective_diameter", "Diameter in the wind area.", "m", "D_e"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
        ),
        formulas=(
            "D_e = D_o + 2 t_i + 0.45 m",
            "F_1 = μ_s β_z μ_z w_d D_e L n_t, μ_s = 0.7 for one vessel, 1.2 for stacked vessels",
            "F_t = min(n, 3) F_1",
            "F_l = 1.3 β_z μ_z w_d (π/4) D_e² n_t",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=(
            "The added 0.45 m covers ladders, valves and pipes up to 200 mm.",
            "The coefficient 1.2 is applied to the area of each stacked vessel.",
        ),
        limitations=(
            "Supports and pipes above 200 mm are added on their own.",
            "The limit of three vessels is for even rows on a frame level.",
            "The end area is taken as a circle with the effective diameter.",
        ),
        sources=(
            gb51006(
                "7.4.6, 7.4.9, 7.4.14", "Shape coefficients 0.7, 1.2 and 1.3, added 0.45 m and the limit for a row."
            ),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4404",
            "mechanical/L-4401",
        ),
        formula=_formula,
    )
)
