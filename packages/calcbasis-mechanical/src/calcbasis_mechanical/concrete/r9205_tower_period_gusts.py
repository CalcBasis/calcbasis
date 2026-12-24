"""mechanical/R-9205 — Tower shaft: natural period and gust forces (GB 50342)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    modulus_of_concrete,
    statics,
)
from ._prestress import (
    interpolate,
)
from .r9201_tower_shaft_section import gb50342

CALC_ID = "mechanical/R-9205"
# factor for the growth of the wind gusts by ε = T·V0/1200, concrete towers (Table 5.2.6)
GROWTH = ((0.01, 1.22), (0.03, 1.42), (0.05, 1.55), (0.10, 1.80), (0.15, 1.97), (0.20, 2.10))
# factor for gusts that do not hit the whole tower at once, by height in m, for three values of ε (Table 5.2.7)
HEIGHTS = (60.0, 120.0, 150.0, 300.0, 450.0)
GRAVITY = 9.80665
SPREAD = (
    (0.05, (0.60, 0.55, 0.50, 0.40, 0.35)),
    (0.10, (0.70, 0.60, 0.55, 0.45, 0.35)),
    (0.20, (0.75, 0.70, 0.65, 0.55, 0.45)),
)
STEPS = 400


def first_mode(masses, stiffness, step, tip):
    """Square of the first circular frequency and the shape, 1 at the top, for slices of a mast.

    masses in t at the middle of each slice, stiffness in N·mm², step in mm. tip: mass at the top in t.
    """
    count = len(masses)
    shape = [((i + 0.5) / count) ** 2 for i in range(count)]
    top, square = 1.0, 0.0
    for _ in range(200):
        push = tip * top
        turn = 0.0
        bend = [0.0] * count
        for i in reversed(range(count)):
            force = masses[i] * shape[i]
            bend[i] = (turn + push * step / 2.0 + force * step / 8.0) / stiffness[i]
            turn += (push + force / 2.0) * step
            push += force
        slope = move = 0.0
        places = []
        for value in bend:
            places.append(move + slope * step / 2.0 + value * step**2 / 8.0)
            move += slope * step + value * step**2 / 2.0
            slope += value * step
        found = top / move
        shape, top = [place / move for place in places], 1.0
        if abs(found - square) <= 1e-13 * found:
            break
        square = found
    return found, shape


def _formula(v, ctx):
    if v["base_wall"] >= v["base_diameter"] / 2.0 or v["top_wall"] >= v["top_diameter"] / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the radius.",
            hint="Diameters and walls are both in mm.",
        )
    height = v["height"]
    step = height * 1000.0 / STEPS
    modulus = 0.85 * modulus_of_concrete(v["concrete"])
    masses, stiffness, wind, gust = [], [], [], []
    for i in range(STEPS):
        part = (i + 0.5) / STEPS
        outer = v["base_diameter"] + (v["top_diameter"] - v["base_diameter"]) * part
        inner = outer - 2.0 * (v["base_wall"] + (v["top_wall"] - v["base_wall"]) * part)
        stiffness.append(modulus * math.pi / 64.0 * (outer**4 - inner**4))
        masses.append(
            (v["unit_weight"] * math.pi / 4.0e6 * (outer**2 - inner**2) + v["extra_weight"]) * step / 1000.0 / GRAVITY
        )
        wind.append((v["base_wind"] + (v["top_wind"] - v["base_wind"]) * part) * step / 1000.0)
        gust.append(v["base_gust"] + (v["top_gust"] - v["base_gust"]) * part)
    tip = v["top_weight"] / GRAVITY
    square, shape = first_mode(masses, stiffness, step, tip)
    period = 2.0 * math.pi / math.sqrt(square)
    speed = math.sqrt(1600.0 * v["basic_pressure"])
    scale = period * speed / 1200.0
    if scale > 0.20 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: T·V0/1200 is {scale:.3g}, and Table 5.2.6 ends at 0.20.",
            hint="The tower is too soft for this table. Make a wind study.",
        )
    if scale < 0.01:
        ctx.warn("very_stiff", "The tower is stiffer than Table 5.2.6. The page takes its first value.")
    growth = interpolate(GROWTH, scale)
    spread = interpolate([(e, interpolate(tuple(zip(HEIGHTS, row, strict=True)), height)) for e, row in SPREAD], scale)
    joined = math.fsum(y * w * m for y, w, m in zip(shape, wind, gust, strict=True)) + v["top_force"] * v["top_gust"]
    part = joined / (math.fsum(m * y**2 for m, y in zip(masses, shape, strict=True)) + tip)
    rate = spread * growth * part
    moves = [m * y * rate for m, y in zip(masses, shape, strict=True)]
    levels = [(i + 0.5) / STEPS * height for i in range(STEPS)]
    still = math.fsum(w * z for w, z in zip(wind, levels, strict=True)) + v["top_force"] * height
    live = math.fsum(f * z for f, z in zip(moves, levels, strict=True)) + tip * rate * height
    return {
        "period": period,
        "scale_number": scale,
        "growth_factor": growth,
        "spread_factor": spread,
        "still_shear": math.fsum(wind) + v["top_force"],
        "gust_shear": math.fsum(moves) + tip * rate,
        "still_moment": still,
        "gust_moment": live,
        "total_moment": still + live,
        "gust_ratio": (still + live) / still if still > 0.0 else 1.0,
        "top_acceleration": rate,
        "top_movement": 1000.0 * rate / square,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tower shaft: natural period and gust forces (GB 50342)",
        version="1.0.0",
        summary="First natural period of a round concrete tower shaft with a tower head, and the wind forces with the gusts in this mode, to GB 50342, 5.2 and 7.2.2.",
        keywords=(
            "tower",
            "television tower",
            "chimney",
            "natural period",
            "gust factor",
            "dynamic wind",
            "first mode",
            "GB 50342",
            "电视塔",
            "塔筒",
            "自振周期",
            "风振系数",
            "脉动增大系数",
            "空间相关系数",
        ),
        inputs=(
            CONCRETE_GRADE,
            positive("height", "Height of the shaft above the foundation.", "m", "H"),
            positive("base_diameter", "Outer diameter at the foot.", "mm", "d_1"),
            positive("top_diameter", "Outer diameter at the top.", "mm", "d_2"),
            positive("base_wall", "Wall at the foot.", "mm", "t_1"),
            positive("top_wall", "Wall at the top.", "mm", "t_2"),
            not_negative("top_weight", "Weight at the top, such as a tower head and mast.", "kN", "G_t"),
            Param(
                "unit_weight",
                "Unit weight of the concrete with its bars.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "extra_weight",
                "Weight of stairs, lifts and platforms for each metre.",
                unit="kN/m",
                symbol="g_e",
                default=0.0,
                default_reason="no fittings",
                hard_min=0.0,
            ),
            Param(
                "basic_pressure",
                "Basic wind pressure, at least 0.35 kPa.",
                unit="kPa",
                symbol="w_0",
                hard_min=0.3,
                hard_max=2.0,
            ),
            not_negative(
                "base_wind", "Wind load without gusts for each metre at the foot, μ_s·μ_z·w_0·d.", "kN/m", "w_1"
            ),
            positive("top_wind", "The same at the top.", "kN/m", "w_2"),
            Param(
                "top_force",
                "Wind force without gusts on the tower head.",
                unit="kN",
                symbol="F_t",
                default=0.0,
                default_reason="no tower head",
                hard_min=0.0,
            ),
            Param(
                "base_gust",
                "Gust number of Table 5.2.8 near the foot.",
                unit="1",
                symbol="m_1",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "top_gust", "Gust number of Table 5.2.8 at the top.", unit="1", symbol="m_2", hard_min=0.0, hard_max=2.0
            ),
        ),
        outputs=(
            Output("period", "First natural period.", "s", "T"),
            Output("scale_number", "Number that opens the tables.", "1", "ε"),
            Output("growth_factor", "Growth of the gusts by the movement of the tower.", "1", "ξ"),
            Output("spread_factor", "Factor for gusts that do not hit the whole tower at once.", "1", "ν"),
            Output("still_shear", "Wind force at the foot without gusts.", "kN", "V_s"),
            Output("gust_shear", "Part of the gusts.", "kN", "V_d"),
            Output("still_moment", "Moment at the foot without gusts.", "kN*m", "M_s"),
            Output("gust_moment", "Part of the gusts.", "kN*m", "M_d"),
            Output("total_moment", "Moment at the foot with gusts.", "kN*m", "M"),
            Output("gust_ratio", "Moment with gusts over the moment without.", "1", "β"),
            Output("top_acceleration", "Acceleration of the top from the gusts.", "m/s**2", "a_t"),
            Output("top_movement", "Movement of the top from the gusts alone.", "mm", "Y_d"),
        ),
        formulas=(
            "B = 0.85·E_c·I",
            "ω²·m·Y = (B·Y'')'', T = 2·π/ω",
            "V_0 = √(1600·w_0), ε = T·V_0/1200",
            "ξ from Table 5.2.6 and ν from Table 5.2.7, by straight lines between the values",
            "η = Σ(Y_i·w_i·m_i)/Σ(M_i·Y_i²)",
            "F_i = M_i·Y_i·ν·ξ·η",
            "M = M_s + ΣF_i·z_i, β = M/M_s",
            "a_t = ν·ξ·η, Y_d = a_t/ω²",
        ),
        assumptions=(
            "The diameter, the wall, the wind load and the gust number change in a straight line from the foot to the top.",
            "The foundation does not turn. The page cuts the shaft into 400 slices.",
            "Only the first mode counts. The shape is 1 at the top.",
        ),
        limitations=(
            SCOPE,
            "Follows GB 50342-2003 for concrete television towers. No newer edition was found in December 2026; check before use.",
            "Tall towers need more modes. Table 5.2.8 gives the gust number by height and kind of ground; enter its values.",
            "GB 55008-2021 replaces some clauses of this code, such as the least basic pressure.",
            "A soft ground makes the period longer.",
            "Movement across the wind is not covered.",
        ),
        sources=(
            gb50342("5.2.1 to 5.2.8 and 7.2.2", "Stiffness, growth and spread of the gusts."),
            statics,
        ),
        related=(
            "mechanical/R-9202",
            "mechanical/R-9201",
        ),
        formula=_formula,
    )
)
