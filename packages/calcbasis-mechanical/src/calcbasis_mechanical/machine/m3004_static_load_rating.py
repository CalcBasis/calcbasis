"""mechanical/M-3004 — basic static load rating of a rolling bearing from its inner geometry (ISO 76)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._rolling import (
    ANGLE,
    ELEMENT,
    ELEMENTS,
    PITCH,
    ROLLER_LENGTH,
    ROWS,
    ball_loads,
    elements_fit,
    geometry_ratio,
)
from ._strength import need, optional

CALC_ID = "mechanical/M-3004"
ISO_76 = Source(
    title="ISO 76:1987, Rolling bearings - Static load ratings",
    publisher="ISO; read as the identical Indian Standard IS 3823:1988",
    license_status="method_cited",
    section="3.2, 4.1, 5.1, 6.1, 7.1 and the footnote of table 1",
    url="https://law.resource.org/pub/in/bis/S01/is.3823.1988.pdf",
    note="Contact pressures of 4600, 4200 and 4000 MPa, load sharing 5/(Z·cos α) and 1/(Z·sin α), roller formulas with 44 "
    "and 220. ISO 76:2006 replaced this edition and was not read.",
)
HERTZ_F0 = Source(
    title="Factor f_0 worked out from the contact of ball and groove",
    license_status="own_derivation",
    note="The load at which ball and groove reach the pressure follows from the exact Hertz solution with E = 2.07·10⁵ MPa and "
    "ν = 0.3, the values of the standard. It meets the f_0 of table 1 of ISO 76 within 1 % (γ = 0 to 0.4).",
)
# type -> (pressure, inner groove, outer groove)
BALLS = {
    "radial_ball": (4200.0, 0.52, 0.53),
    "self_aligning_ball": (4600.0, 0.53, None),
    "thrust_ball": (4200.0, 0.54, 0.54),
}


def _formula(v, ctx):
    kind, angle, size, rows, count = (
        v["bearing_type"],
        v["contact_angle"],
        v["element_diameter"],
        v["rows"],
        v["elements"],
    )
    thrust = kind.startswith("thrust")
    if thrust and angle < 45.0 - 1e-9 or not thrust and angle > 45.0 + 1e-9:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: a contact angle of {angle:g}° does not go with {kind}.",
            hint="Radial bearings have up to 45°, thrust bearings 45° to 90°.",
        )
    gamma = geometry_ratio(CALC_ID, v) if angle < 90.0 else 0.0
    elements_fit(CALC_ID, v)
    direction = math.sin(math.radians(angle)) if thrust else math.cos(math.radians(angle))
    # the most loaded element of a radial bearing takes five times the mean load
    share = 1.0 if thrust else 5.0
    out = {"gamma": gamma}
    if kind in BALLS:
        pressure, inner, outer = BALLS[kind]
        ball = min(ball_loads(pressure, size, gamma, inner, outer))
        rating = ball * rows * count * direction / share
        out.update(static_factor=ball / (share * size**2), element_load=ball / 1e3, contact_pressure=pressure)
    else:
        need(CALC_ID, v, "a roller bearing", "roller_length")
        constant = 220.0 if thrust else 44.0
        rating = constant * (1.0 - gamma) * rows * count * v["roller_length"] * size * direction
        out.update(element_load=share * rating / (rows * count * direction) / 1e3, contact_pressure=4000.0)
    out["static_rating"] = rating / 1e3
    if v["static_load"] is not None:
        out["static_safety"] = out["static_rating"] / v["static_load"]
        power = 3.0 if kind in BALLS else 2.0
        out["pressure_at_load"] = out["contact_pressure"] * (1.0 / out["static_safety"]) ** (1.0 / power)
        if out["static_safety"] < 1.0 - 1e-9:
            ctx.warn(
                "above_rating",
                "The load is above the static rating: lasting dents over 0.0001·D_w form in the raceway.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Static load rating of a rolling bearing from its geometry",
        version="1.0.0",
        summary="Basic static load rating C0 of ball and roller bearings from number, size and contact angle of the rolling "
        "elements after ISO 76, with the factor f0 from the Hertz contact.",
        keywords=(
            "static load rating from geometry",
            "static capacity ball bearing",
            "f0 factor",
            "ISO 76 calculation",
            "4200 MPa contact stress",
            "额定静载荷计算",
            "由几何算额定静载荷",
            "钢球直径算静载荷",
            "接触应力4200",
        ),
        inputs=(
            Param(
                "bearing_type",
                "radial_ball: deep groove and angular contact. self_aligning_ball: spherical outer raceway. radial_roller, "
                "thrust_ball and thrust_roller (45° to 90°).",
                kind="choice",
                choices=("radial_ball", "self_aligning_ball", "radial_roller", "thrust_ball", "thrust_roller"),
            ),
            ELEMENT,
            PITCH,
            ELEMENTS,
            ROWS,
            ANGLE,
            ROLLER_LENGTH,
            optional("static_load", "Static equivalent load, for the static safety.", "kN", "P_0"),
        ),
        outputs=(
            Output("static_rating", "Basic static load rating; radial, or axial for thrust bearings.", "kN", "C_0"),
            Output("static_factor", "Factor f_0 of ISO 76 (ball bearings).", "1", "f_0"),
            Output("gamma", "Size of the rolling elements over the pitch circle.", "1", "γ"),
            Output("element_load", "Load on the most loaded rolling element at C_0.", "kN", "Q_max"),
            Output("contact_pressure", "Contact pressure behind the rating.", "MPa", "p_0"),
            Output("static_safety", "Static rating over load.", "1", "S_0"),
            Output("pressure_at_load", "Largest contact pressure at the given load.", "MPa", "p_max"),
        ),
        formulas=(
            "γ = D_w·cos α/d_m",
            "radial ball: C_0 = f_0·i·Z·D_w²·cos α; thrust ball: C_0 = f_0·Z·D_w²·sin α",
            "f_0 = Q(p_0)/(5·D_w²), thrust Q(p_0)/D_w²; Q(p_0) = smaller Hertz load of both raceways",
            "Σρ_i = [4 − 1/f_i + 2·γ/(1 − γ)]/D_w, Σρ_o = [4 − 1/f_o − 2·γ/(1 + γ)]/D_w",
            "radial roller: C_0 = 44·(1 − γ)·i·Z·L_we·D_w·cos α",
            "thrust roller: C_0 = 220·(1 − γ)·Z·L_we·D_w·sin α",
            "S_0 = C_0/P_0, p_max = p_0·(P_0/C_0)^(1/3) for balls, p_0·(P_0/C_0)^(1/2) for rollers",
        ),
        assumptions=(
            "Groove radii of 0.52·D_w and 0.53·D_w at the inner and outer ring, 0.54·D_w in thrust ball bearings, 0.53·D_w at the "
            "inner ring of self-aligning bearings.",
            "The most loaded element of a radial bearing takes 5/(Z·cos α) of the load; in thrust bearings all carry alike.",
            "The rings stay round.",
        ),
        limitations=(
            "Use the rating of the maker where there is one. Wider grooves lower the rating.",
            "At C_0 the raceway keeps a dent of about 0.0001·D_w, which quiet bearings do not allow; there S_0 has to be larger.",
            "In thrust ball bearings with several rows each row has to carry its share.",
        ),
        sources=(ISO_76, HERTZ_F0),
        related=("mechanical/M-3003", "mechanical/M-3007", "mechanical/M-1403"),
        formula=_formula,
    )
)
