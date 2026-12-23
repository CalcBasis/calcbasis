"""mechanical/L-1310 — hydrodynamic pressure of a reservoir on a dam or wall, IS 1893:1984 7.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._in_codes import indian

CALC_ID = "mechanical/L-1310"


def shape(ratio):
    """Bracket of the pressure coefficient of 7.2.1.1 for y/h; 2 at the bottom."""
    a = ratio * (2.0 - ratio)
    return a + a**0.5


def _formula(v, ctx):
    depth = v["water_depth"]
    y = v["section_depth"] if v["section_depth"] is not None else depth
    if y > depth:
        raise CalcError("invalid_value", f"{CALC_ID}: section_depth is below the bottom.", hint="It is measured from the water surface and is at most water_depth.")  # fmt: skip
    cs = v["pressure_coefficient"] / 2.0 * shape(y / depth)
    pressure = cs * v["seismic_coefficient"] * v["water_weight"] * depth
    shear, moment = 0.726 * pressure * y, 0.299 * pressure * y**2
    out = {"pressure": pressure, "shear": shear, "moment": moment, "coefficient": cs, "force_height": moment / shear}
    if v["face_angle"] > 0.0:
        out["vertical_force"] = shear * math.tan(math.radians(v["face_angle"]))
    if y < depth:
        ctx.warn(
            "approximate_resultants",
            "Shear and moment are the approximate values of the code; they are exact for the bottom only.",
        )
    ctx.warn("edition", "The rule comes from IS 1893:1984. Check which code applies to the dam or wall.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Earthquake water pressure on a dam or wall (IS 1893:1984)",
        version="1.0.0",
        summary="Hydrodynamic pressure, shear and moment that a reservoir puts on a rigid dam or wall in an earthquake, with the pressure curve of IS 1893:1984 for incompressible water.",
        keywords=(
            "hydrodynamic pressure",
            "earthquake water pressure",
            "Westergaard",
            "Zangar",
            "dam",
            "reservoir wall",
            "IS 1893:1984",
            "地震动水压力",
            "坝面动水压力",
            "韦斯特加德",
            "挡水墙",
        ),
        inputs=(
            Param(
                "water_depth",
                "Depth of the water in front of the dam or wall.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "seismic_coefficient",
                "Horizontal seismic coefficient, acceleration divided by g.",
                symbol="α_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "pressure_coefficient",
                "Greatest pressure coefficient for the slope of the face, read from Figure 10 of the code: about 0.73 for a vertical face, less for a sloping one.",
                symbol="C_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.75,
            ),
            Param(
                "section_depth",
                "Depth of the section below the water surface; the bottom if left out.",
                unit="m",
                symbol="y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_weight",
                "Unit weight of the water.",
                unit="kN/m^3",
                symbol="w",
                default=9.81,
                default_reason="Fresh water, 1000 kg/m³.",
                hard_min=9.0,
                hard_max=14.0,
            ),
            Param(
                "face_angle",
                "Slope of the face from the vertical when it is constant from the water surface down.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="Vertical face.",
                hard_min=0.0,
                hard_max=80.0,
            ),
        ),
        outputs=(
            Output("pressure", "Hydrodynamic pressure at the section.", "kN/m^2", "p"),
            Output("shear", "Horizontal force above the section, per metre of wall.", "kN/m", "V_h"),
            Output("moment", "Moment about the section, per metre of wall.", "kN*m/m", "M_h"),
            Output("coefficient", "Pressure coefficient at the depth.", "1", "C_s"),
            Output("force_height", "Height of the resultant above the section.", "m", "h_p"),
            Output("vertical_force", "Vertical part on a sloping face, per metre of wall.", "kN/m", "W_h"),
        ),
        formulas=(
            "C_s = (C_m / 2) [(y/h)(2 − y/h) + √((y/h)(2 − y/h))]",
            "p = C_s α_h w h",
            "V_h = 0.726 p y, M_h = 0.299 p y², h_p = M_h / V_h",
            "W_h = V_h tan θ",
        ),
        assumptions=(
            "The water is incompressible and the wall moves as a rigid body.",
            "The coefficient 0.726 is the integral of the pressure curve; 0.299 lies 2.5 % above the integral for the moment (0.292), on the safe side.",
            "The pressure adds to the hydrostatic pressure in one direction of shaking and is taken off in the other.",
        ),
        limitations=(
            "If the upstream face is vertical over half of its height or more, take it as vertical throughout; otherwise use the slope of the line from the water surface to the toe.",
            "High dams and walls that bend need a dynamic analysis with the water.",
            "The coefficient is read from a graph, so its accuracy is about two digits.",
        ),
        sources=(
            indian(
                "IS 1893:1984, Criteria for earthquake resistant design of structures",
                "7.2.1, 7.2.1.1 to 7.2.1.3, 7.2.2, Figure 10",
                "Pressure p = Cs αh w h, its variation with depth, and the resultants 0.726 p y and 0.299 p y². IS 1893 (Part 1):2016 has no rule for this; its foreword lists the part on dams as still to be written.",
            ),
        ),
        related=(
            "mechanical/L-1303",
            "mechanical/L-1309",
        ),
        formula=_formula,
    )
)
