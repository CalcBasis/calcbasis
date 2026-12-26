"""mechanical/X-4202 — spray nozzles above a packing or in a spray tower."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive

CALC_ID = "mechanical/X-4202"


CONES = own(
    "Circles covered by spray cones",
    "Geometry of a cone. Circles in a triangular pattern cover a plane without gaps when their area is 2·π/27^(1/2) = "
    "1.209 times that of the plane.",
)


def _formula(v, ctx):
    opening = 2.0 * math.tan(math.radians(v["spray_angle"]) / 2.0)
    circle, d = v["height"] * opening, v["column_diameter"]
    needed = math.ceil(v["coverage"] * (d / circle) ** 2 - 1e-9)
    used = v["nozzles"] if v["nozzles"] is not None else needed
    covered = used * (circle / d) ** 2
    out = {
        "circle_diameter": circle,
        "needed_nozzles": needed,
        "actual_coverage": covered,
        "needed_height": d * math.sqrt(v["coverage"] / used) / opening,
    }
    if v["liquid_flow"] is not None:
        out["nozzle_flow"] = v["liquid_flow"] / used
        out["liquid_load"] = v["liquid_flow"] / (math.pi / 4.0 * d**2)
    if used < needed:
        ctx.warn("gaps", "The nozzles do not reach the wanted coverage: raise them, or take more or wider ones.")
    if circle > d:
        ctx.warn("wall", "The circle of a nozzle is wider than the column: much of the liquid hits the wall.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spray nozzles in a column: number, circle covered and height",
        version="1.0.0",
        summary=(
            "Circle that a full cone nozzle covers at a distance, the number of nozzles for the cross section of "
            "a column, the flow of each, and the height that a given number of nozzles needs."
        ),
        keywords=(
            "spray nozzle distributor packed column",
            "number of spray nozzles",
            "spray cone coverage",
            "spray tower nozzle layout",
            "nozzle height above packing",
            "full cone nozzle spacing",
            "喷嘴个数",
            "喷淋覆盖率",
            "喷雾锥角",
            "喷嘴布置",
            "喷淋塔喷嘴",
            "喷头分布器",
        ),
        inputs=(
            positive("column_diameter", "Inner diameter of the column.", "m", "D"),
            Param(
                "spray_angle",
                "Full angle of the spray cone at the operating pressure.",
                unit="deg",
                symbol="θ",
                hard_min=5.0,
                hard_max=170.0,
            ),
            positive("height", "Height of the nozzles above the level that they shall cover.", "m", "h"),
            positive(
                "coverage",
                "Sum of the circles over the cross section of the column.",
                "1",
                "f_c",
                default=1.21,
                default_reason="least for circles without gaps, 2·π/27^(1/2)",
                hard_max=20.0,
            ),
            positive("liquid_flow", "Volume flow of the liquid.", "m**3/h", "L", required=False),
            positive(
                "nozzles",
                "Number of nozzles to be checked; without it the needed number is used.",
                "1",
                "n_g",
                required=False,
                whole=True,
                hard_max=1e5,
            ),
        ),
        outputs=(
            Output("circle_diameter", "Diameter of the circle that one nozzle covers.", "m", "d_c"),
            Output("needed_nozzles", "Number of nozzles for the coverage.", "1", "n"),
            Output("actual_coverage", "Coverage with the number of nozzles used.", "1", "f_u"),
            Output("needed_height", "Least height for the coverage with the number of nozzles used.", "m", "h_n"),
            Output("nozzle_flow", "Flow of each nozzle.", "m**3/h", "L_1"),
            Output("liquid_load", "Liquid load of the cross section.", "m**3/(m**2*hour)", "u_L"),
        ),
        formulas=(
            "d_c = 2·h·tan(θ/2)",
            "n = f_c·D²/d_c², rounded up",
            "f_u = n_u·d_c²/D², n_u = n_g or n",
            "h_n = D·(f_c/n_u)^(1/2)/[2·tan(θ/2)]",
            "L_1 = L/n_u, u_L = 4·L/(π·D²)",
        ),
        assumptions=(
            "Full cones that point straight down, with straight edges.",
            "The area of the circles counts, also where they reach past the wall.",
        ),
        limitations=(
            "Nozzles at the edge wet the wall: what hits it runs down there and is lost for the packing.",
            (
                "Gravity and the gas flow draw the cone in; at a distance above about 1 m the circle is smaller than "
                "shown."
            ),
            (
                "Spray towers for absorption work with much more overlap; take the coverage from the supplier or from "
                "operation."
            ),
            "The angle changes with the pressure at the nozzle.",
        ),
        sources=(CONES,),
        related=(
            "mechanical/S-4109",
            "mechanical/S-4106",
            "mechanical/X-4208",
        ),
        formula=_formula,
    )
)
