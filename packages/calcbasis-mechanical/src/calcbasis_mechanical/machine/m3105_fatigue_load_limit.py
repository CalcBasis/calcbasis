"""mechanical/M-3105 — fatigue load limit of a rolling bearing from its inner geometry or its static rating."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._rolling import (
    ANGLE,
    ELEMENT,
    MORALES,
    PITCH,
    ROLLER_LENGTH,
    ROWS,
    ball_loads,
    elements_fit,
    geometry_ratio,
    groove,
    roller_loads,
)
from ._strength import need, optional

CALC_ID = "mechanical/M-3105"
LIMIT = Source(
    title="Load at which the most loaded contact reaches the fatigue limit pressure",
    license_status="own_derivation",
    note="Hertz contact of the ball or roller with both rings, E = 2.07·10⁵ MPa, ν = 0.3. The most loaded element takes "
    "5/(Z·cos α) of the load, as in ISO 76. From a static rating the limit follows with the pressures alone, since the load "
    "goes with the cube (balls) or the square (rollers) of the pressure.",
)


def _formula(v, ctx):
    ball = v["bearing_type"] == "ball"
    pressure, mean = v["limit_pressure"], v["pitch_diameter"]
    geometry = [name for name in ("element_diameter", "elements") if v[name] is not None]
    if v["static_rating"] is not None:
        if geometry:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: both the static rating and {geometry[0]} are given.",
                hint="Give static_rating, or the size and number of the rolling elements, not both.",
            )
        base = v["static_rating"] * ((pressure / 4200.0) ** 3 if ball else (pressure / 4000.0) ** 2)
        out = {}
    else:
        need(CALC_ID, v, "the calculation from the geometry", "element_diameter", "elements")
        gamma = geometry_ratio(CALC_ID, v)
        elements_fit(CALC_ID, v)
        if ball:
            loads = ball_loads(pressure, v["element_diameter"], gamma, v["inner_groove"], v["outer_groove"])
        else:
            need(CALC_ID, v, "a roller bearing", "roller_length")
            loads = roller_loads(pressure, v["element_diameter"], gamma, v["roller_length"])
        lean = math.cos(math.radians(v["contact_angle"]))
        base = min(loads) * v["rows"] * v["elements"] * lean / 5e3
        out = {"inner_load": loads[0], "outer_load": loads[1]}
    size = min(1.0, (100.0 / mean) ** (0.5 if ball else 0.3))
    limit = base * size
    out.update(fatigue_limit=limit, size_factor=size)
    if v["equivalent_load"] is not None:
        out["load_ratio"] = limit / v["equivalent_load"]
        if out["load_ratio"] >= 1.0:
            ctx.warn(
                "below_limit",
                "The load is below the fatigue limit. With clean oil and a full film the life is then not set by fatigue.",
            )
    if pressure > 1500.0 + 1e-9:
        ctx.warn(
            "high_limit_pressure",
            "ISO 281 goes with about 1500 MPa for good bearing steel. A higher value needs proof.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue load limit of a rolling bearing",
        version="1.0.0",
        summary="Estimate of the fatigue load limit C_u from the size and number of the rolling elements or from the static load "
        "rating, for the modified life of a rolling bearing.",
        keywords=(
            "fatigue load limit",
            "Cu bearing",
            "Pu bearing",
            "fatigue limit load rolling bearing",
            "1500 MPa contact pressure",
            "endurance limit bearing",
            "疲劳载荷极限",
            "疲劳负荷极限",
            "轴承Cu",
            "轴承Pu",
        ),
        inputs=(
            Param("bearing_type", "Balls or rollers.", kind="choice", choices=("ball", "roller")),
            PITCH,
            optional("static_rating", "Static load rating of the bearing, instead of the geometry.", "kN", "C_0"),
            optional("element_diameter", ELEMENT.description, "mm", "D_w"),
            Param(
                "elements",
                "Number of rolling elements in one row.",
                symbol="Z",
                required=False,
                hard_min=3.0,
                whole=True,
            ),
            ROWS,
            Param(
                "contact_angle",
                ANGLE.description.split(",")[0] + ".",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="radial contact",
                hard_min=0.0,
                hard_max=45.0,
            ),
            ROLLER_LENGTH,
            groove("inner_groove", "Groove radius of the inner ring over the ball diameter.", "f_i", 0.52, "ISO 76"),
            groove("outer_groove", "Groove radius of the outer ring over the ball diameter.", "f_o", 0.53, "ISO 76"),
            Param(
                "limit_pressure",
                "Contact pressure at which fatigue just does not start.",
                unit="MPa",
                symbol="p_u",
                default=1500.0,
                default_reason="ISO 281 for good through-hardened bearing steel",
                hard_min=500.0,
                hard_max=2500.0,
            ),
            optional("equivalent_load", "Dynamic equivalent load, for the ratio C_u/P.", "kN", "P"),
        ),
        outputs=(
            Output("fatigue_limit", "Fatigue load limit.", "kN", "C_u"),
            Output("size_factor", "Reduction for bearings above 100 mm mean diameter.", "1", "k_d"),
            Output("inner_load", "Load on one element at the limit pressure, inner ring.", "N", "Q_ui"),
            Output("outer_load", "The same at the outer ring.", "N", "Q_uo"),
            Output("load_ratio", "Fatigue load limit over load.", "1", "C_u/P"),
        ),
        formulas=(
            "C_u = min(Q_ui, Q_uo)·i·Z·cos α/5·k_d",
            "rollers: Q_u = 2·π·L_we·p_u²/(E'·Σρ), Σρ = 2/[D_w·(1 ∓ γ)], E' = E/(1 − ν²)",
            "balls: Q_u from the Hertz ellipse at p_u, γ = D_w·cos α/d_m",
            "from the static rating: C_u = C_0·(p_u/4200)³·k_d for balls, C_0·(p_u/4000)²·k_d for rollers",
            "k_d = 1 up to d_m = 100 mm, then (100/d_m)^0.5 for balls and (100/d_m)^0.3 for rollers",
        ),
        assumptions=(
            "Good through-hardened bearing steel. The fatigue limit goes with a contact pressure of 1500 MPa.",
            "The most loaded element takes 5/(Z·cos α) of the radial load.",
            "Rollers with a profile that leaves no edge stress.",
        ),
        limitations=(
            "Use the value of the maker where there is one. For the bearings 6205, 7308 and NU 408 this gives 0.36, 1.51 and "
            "12.9 kN; the article compared names 0.36, 1.36 and 11.5 kN after ISO 281, so up to 12 % less.",
            "Radial bearings only. Hoop stress from a tight fit, dents and case-hardened rings change the limit.",
        ),
        sources=(LIMIT, MORALES),
        related=("mechanical/M-3102", "mechanical/M-3004", "mechanical/M-1403"),
        formula=_formula,
    )
)
