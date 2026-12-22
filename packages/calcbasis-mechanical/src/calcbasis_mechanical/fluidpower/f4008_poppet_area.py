"""mechanical/F-4008 — flow area of a cone, ball or disc valve over its lift."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-4008"

MATHWORKS_POPPET = Source(
    title="Poppet Valve (IL) block, reference page",
    publisher="MathWorks",
    license_status="method_cited",
    url="https://au.mathworks.com/help/hydro/ref/poppetvalveil.html",
    note="Read for the opening area of a ball on a sharp-edged seat, and for the limit set by the area of the seat bore.",
)
FRUSTUM = Source(
    title="CalcBasis geometry: ring area square to the cone or the ball",
    license_status="own_derivation",
    note="The shortest way from the edge of the seat to the closing body forms a cut cone; its side is the area.",
)


def _formula(v, ctx):
    shape, d, h = v["poppet_shape"], v["seat_diameter"], v["lift"]
    if shape == "cone":
        if v["cone_angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cone needs cone_angle.",
                hint="Give the full angle of the cone, such as 90 deg.",
            )
        half = math.radians(v["cone_angle"]) / 2.0
        slant = h * math.sin(half)
        area = math.pi * slant * (d - slant * math.cos(half))
        largest = d / (2.0 * math.sin(half) * math.cos(half))  # lift at which the formula stops growing
        area = area if h < largest else math.inf
    elif shape == "ball":
        if v["ball_diameter"] is None or v["ball_diameter"] <= d:
            raise CalcError(
                "missing_input" if v["ball_diameter"] is None else "out_of_scope",
                f"{CALC_ID}: a ball needs ball_diameter, larger than the seat.",
                hint="A ball that is not larger than the seat bore would fall through.",
            )
        r, radius = d / 2.0, v["ball_diameter"] / 2.0
        distance = math.hypot(math.sqrt(radius**2 - r**2) + h, r)
        area = math.pi * r * (distance**2 - radius**2) / distance
    else:
        area = math.pi * d * h
    bore = math.pi * d**2 / 4.0
    if area >= bore:
        ctx.warn(
            "fully_open", "The ring is larger than the bore of the seat: more lift does not open the valve further."
        )
        area = bore
    out = {
        "flow_area": area,
        "seat_area": bore,
        "open_share": area / bore,
        "equivalent_diameter": math.sqrt(4.0 * area / math.pi),
    }
    if v["pressure_difference"] is not None:
        out["flow"] = (
            0.06 * v["discharge_coefficient"] * area * math.sqrt(2e5 * v["pressure_difference"] / v["density"])
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Poppet valve flow area and flow: cone, ball or flat disc",
        version="1.0.0",
        summary=(
            "Free area between a sharp-edged seat and a cone, a ball or a flat disc at a given lift, limited by the bore "
            "of the seat, and the oil flow at a given pressure difference."
        ),
        keywords=(
            "poppet valve",
            "seat valve",
            "cone valve",
            "ball check valve",
            "curtain area",
            "valve lift",
            "opening area",
            "锥阀",
            "球阀芯",
            "座阀",
            "阀芯升程",
            "过流面积",
            "单向阀开度",
        ),
        inputs=(
            Param(
                "poppet_shape",
                "cone: a cone that dips into the seat. ball: a ball on the edge of the seat. disc: a flat plate.",
                kind="choice",
                choices=("cone", "ball", "disc"),
            ),
            positive("seat_diameter", "Diameter of the sharp edge of the seat.", "mm", "d"),
            Param("lift", "Lift from the closed position.", unit="mm", symbol="h", hard_min=0.0),
            Param(
                "cone_angle",
                "Full angle of the cone.",
                unit="deg",
                symbol="2α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=179.0,
            ),
            positive("ball_diameter", "Diameter of the ball.", "mm", "d_b", required=False),
            pressure("pressure_difference", "Pressure difference over the valve.", "Δp", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the opening.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge in turbulent flow",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("flow_area", "Free flow area.", "mm**2", "A"),
            Output("open_share", "That area over the bore of the seat.", "1", "x_A"),
            Output("equivalent_diameter", "Diameter of a round orifice of the same area.", "mm", "d_e"),
            Output("flow", "Flow at the given pressure difference.", "L/min", "Q"),
            Output("seat_area", "Area of the bore of the seat.", "mm**2", "A_s", intermediate=True),
        ),
        formulas=(
            "cone: A = π·h·sin α·(d − h·sin α·cos α)",
            "ball: L = √{[√(r_b² − r²) + h]² + r²}, A = π·r·(L² − r_b²)/L",
            "disc: A = π·d·h",
            "A ≤ A_s = π·d²/4, x_A = A/A_s",
            "d_e = √(4·A/π)",
            "Q = C_d·A·√(2·Δp/ρ)",
        ),
        assumptions=("Sharp-edged seat; the closing body stays centred.",),
        limitations=(
            "With a wide conical seat the gap between the two cones is longer and lets less oil through.",
            "Flow forces push the body towards the seat, see mechanical/F-4303.",
        ),
        sources=(FRUSTUM, MATHWORKS_POPPET, UFL_ORIFICE),
        related=("mechanical/F-4101", "mechanical/F-4006", "mechanical/F-1401", "mechanical/F-4303"),
        formula=_formula,
    )
)
