"""mechanical/M-3003 — basic dynamic load rating of a rolling bearing from its inner geometry."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._film import rp1255
from ._rolling import (
    ANGLE,
    ELEMENT,
    ELEMENTS,
    PITCH,
    ROLLER_LENGTH,
    ROWS,
    ZARETSKY,
    elements_fit,
    geometry_ratio,
    groove,
)
from ._strength import need

CALC_ID = "mechanical/M-3003"
DG03 = Source(
    title="Harris, T.; Rumbarger, J. H.; Butterfield, C. P.: Wind Turbine Design Guideline DG03 (NREL/TP-500-42362)",
    publisher="National Renewable Energy Laboratory, 2009",
    license_status="public_domain",
    section="4.3, table 1",
    url="https://digital.library.unt.edu/ark:/67531/metadc929141/",
    note="Values of f_cm for thrust ball bearings with 45° and 60°, used to find their constant.",
)
FITTED = Source(
    title="Constants of f_cm found from the published tables",
    license_status="own_derivation",
    note="RP-1255 gives the shape of f_c over γ. With the constants 49.66 (radial ball), 189.8 (radial roller) and 92.3·(1 − sin α/3) "
    "(thrust ball) it meets all values of the tables of NASA/TP-2013-215305 and DG03 within 0.5 %. For rollers the "
    "exponents 143/108 and 1/4 and the factor 1.04 fit the table within 0.05 %; those printed in RP-1255 do not.",
)
BALL, ROLLER, THRUST = 49.66, 189.8, 92.3


def ball_factor(gamma: float, inner: float, outer: float, radial: bool) -> float:
    """γ, groove and reliability part of f_cm for ball bearings (RP-1255, table 24-10)."""
    inside = 2.0 * inner / (2.0 * inner - 1.0)
    outside = 2.0 * outer / (2.0 * outer - 1.0)
    ratio = (1.04 if radial else 1.0) * ((1.0 - gamma) / (1.0 + gamma)) ** 1.72 * (inside / outside) ** 0.41
    shape = gamma**0.3 * (1.0 - gamma) ** 1.39 / (1.0 + gamma) ** (1.0 / 3.0)
    return shape * inside**0.41 * (1.0 + ratio ** (10.0 / 3.0)) ** -0.3


def roller_factor(gamma: float) -> float:
    ratio = 1.04 * ((1.0 - gamma) / (1.0 + gamma)) ** (143.0 / 108.0)
    shape = gamma ** (2.0 / 9.0) * (1.0 - gamma) ** (29.0 / 27.0) / (1.0 + gamma) ** 0.25
    return shape * (1.0 + ratio**4.5) ** (-2.0 / 9.0)


def _coefficient(v, gamma: float, ctx) -> float:
    kind, angle = v["bearing_type"], v["contact_angle"]
    if v["geometry_factor"] is not None:
        return v["geometry_factor"]
    if kind == "radial_ball":
        limits, value = (0.05, 0.4), BALL * ball_factor(gamma, v["inner_groove"], v["outer_groove"], True)
    elif kind == "radial_roller":
        limits, value = (0.05, 0.28), ROLLER * roller_factor(gamma)
    elif kind == "thrust_ball" and angle < 90.0:
        limits = (0.002, 0.1)
        value = THRUST * (1.0 - math.sin(math.radians(angle)) / 3.0)
        value *= ball_factor(gamma, v["inner_groove"], v["outer_groove"], False)
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: geometry_factor is needed for this bearing type.",
            hint="Take f_cm (b_m·f_c of ISO 281) for D·cos α/d_m from the tables of ISO 281; no free table was found "
            "for thrust roller bearings and for thrust ball bearings with 90°.",
        )
    if not limits[0] * (1.0 - 1e-9) <= gamma <= limits[1] * (1.0 + 1e-9):
        ctx.warn(
            "outside_table",
            f"D·cos α/d_m is {gamma:.3g}. The constant was compared with published values from {limits[0]:g} to {limits[1]:g} only.",
        )
    return value


def _formula(v, ctx):
    kind, angle, size, rows = v["bearing_type"], v["contact_angle"], v["element_diameter"], v["rows"]
    thrust, ball = kind.startswith("thrust"), kind.endswith("ball")
    if thrust and angle < 45.0 - 1e-9 or not thrust and angle > 45.0 + 1e-9:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: a contact angle of {angle:g}° does not go with {kind}.",
            hint="Radial bearings have up to 45°, thrust bearings 45° to 90°.",
        )
    gamma = geometry_ratio(CALC_ID, v)
    elements_fit(CALC_ID, v)
    factor = _coefficient(v, gamma, ctx)
    lean = 1.0 if angle == 90.0 else math.cos(math.radians(angle))
    turn = math.tan(math.radians(angle)) if thrust and angle < 90.0 else 1.0
    if ball:
        scale = size**1.8 if size <= 25.4 else 3.647 * size**1.4
        rating = factor * (rows * lean) ** 0.7 * turn * v["elements"] ** (2.0 / 3.0) * scale
    else:
        need(CALC_ID, v, "a roller bearing", "roller_length")
        rating = factor * (rows * v["roller_length"] * lean) ** (7.0 / 9.0) * turn
        rating *= v["elements"] ** 0.75 * size ** (29.0 / 27.0)
    out = {"dynamic_rating": rating / 1e3, "geometry_factor_result": factor, "gamma": gamma}
    if v["equivalent_load"] is not None:
        power = 3.0 if ball else 10.0 / 3.0
        out["life"] = (out["dynamic_rating"] / v["equivalent_load"]) ** power
        if v["equivalent_load"] > 0.5 * out["dynamic_rating"]:
            ctx.warn(
                "heavy_load", "The load is above half of the dynamic rating; the life formula does not hold there."
            )
    if ball and v["geometry_factor"] is None and max(v["inner_groove"], v["outer_groove"]) > 0.53 + 1e-9:
        ctx.warn("open_groove", "The grooves are wider than 0.53·D_w. No published value was found to compare with.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic load rating of a rolling bearing from its geometry",
        version="1.0.0",
        summary="Basic dynamic load rating C of ball and roller bearings from number, size and contact angle of the rolling "
        "elements, with the geometry factor f_cm worked out or entered.",
        keywords=(
            "dynamic load rating from geometry",
            "basic dynamic capacity calculation",
            "bearing capacity from ball size",
            "lundberg palmgren capacity",
            "fcm factor",
            "unknown bearing rating",
            "额定动载荷计算",
            "由几何算额定动载荷",
            "钢球直径算动载荷",
            "轴承内部几何",
        ),
        inputs=(
            Param(
                "bearing_type",
                "radial_ball: deep groove and angular contact. radial_roller: cylindrical, tapered and needle. thrust_ball "
                "and thrust_roller: 45° to 90°.",
                kind="choice",
                choices=("radial_ball", "radial_roller", "thrust_ball", "thrust_roller"),
            ),
            ELEMENT,
            PITCH,
            ELEMENTS,
            ROWS,
            ANGLE,
            ROLLER_LENGTH,
            groove("inner_groove", "Groove radius of the inner ring over the ball diameter.", "f_i", 0.52, "ISO 281"),
            groove(
                "outer_groove", "Groove radius of the outer ring over the ball diameter.", "f_o", 0.52, "NASA table I"
            ),
            Param(
                "geometry_factor",
                "Factor f_cm = b_m·f_c for newtons and millimetres from a table. Leave out to have it worked out.",
                symbol="f_cm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "equivalent_load",
                "Dynamic equivalent load, for the life.",
                unit="kN",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("dynamic_rating", "Basic dynamic load rating; radial, or axial for thrust bearings.", "kN", "C"),
            Output("geometry_factor_result", "Geometry and material factor that was used.", "1", "f_cm,u"),
            Output("gamma", "Size of the rolling elements over the pitch circle, D_w·cos α/d_m.", "1", "γ"),
            Output("life", "Basic rating life in million turns.", "1", "L_10"),
        ),
        formulas=(
            "γ = D_w·cos α/d_m (α = 90°: D_w/d_m)",
            "ball: C = f_cm·(i·cos α)^0.7·Z^(2/3)·D_w^1.8, above 25.4 mm 3.647·D_w^1.4",
            "roller: C = f_cm·(i·L_we·cos α)^(7/9)·Z^(3/4)·D_w^(29/27)",
            "thrust bearings with α < 90°: times tan α; α = 90°: cos α and tan α left out",
            "f_cm = K·γ^0.3·(1 − γ)^1.39/(1 + γ)^(1/3)·[2·f_i/(2·f_i − 1)]^0.41·[1 + q^(10/3)]^(−0.3)",
            "q = k·[(1 − γ)/(1 + γ)]^1.72·{f_i·(2·f_o − 1)/[f_o·(2·f_i − 1)]}^0.41",
            "radial ball: K = 49.66, k = 1.04; thrust ball: K = 92.3·(1 − sin α/3), k = 1",
            "radial roller: f_cm = 189.8·γ^(2/9)·(1 − γ)^(29/27)/(1 + γ)^(1/4)·[1 + q_r^4.5]^(−2/9)",
            "q_r = 1.04·[(1 − γ)/(1 + γ)]^(143/108)",
            "L_10 = (C/P)^3 for balls, (C/P)^(10/3) for rollers",
        ),
        assumptions=(
            "Rings and rolling elements of good through-hardened bearing steel, at least 58 HRC, made to usual accuracy.",
            "The load spreads over about half of the circle in radial bearings and over all elements in thrust bearings.",
            "Rollers have crowned ends, so that no edge stress arises.",
        ),
        limitations=(
            "Use the rating of the maker where there is one. This is for bearings without a catalogue and for special designs.",
            "Self-aligning ball and spherical roller bearings have other factors; enter f_cm for them.",
            "In thrust bearings with several rows the rows are taken as equal.",
        ),
        sources=(ZARETSKY, rp1255("table 24-10", "Shape of f_c over γ and the groove radii."), DG03, FITTED),
        related=("mechanical/M-3004", "mechanical/M-3101", "mechanical/M-3107"),
        formula=_formula,
    )
)
