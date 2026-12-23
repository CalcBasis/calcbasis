"""mechanical/C-4602 — Bending of a ring footing slab below a ring wall (GB 50051)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import gb50007, gb50051, gb50135, positive
from ._round_slab import (
    EVEN,
    HOLE,
    LOADS,
    OUTER,
    WALL_IN,
    WALL_OUT,
    WEDGES,
    bars_wanted,
    cantilever,
    inward,
    lifting,
    net_pressure,
    radii,
    steel,
)

CALC_ID = "mechanical/C-4602"
SCOPE = "Follows GB 50051-2013, 12.4, for a ring-shaped slab below one ring-shaped wall."


def _formula(v, ctx):
    hole = v["inner_radius"]
    r1, r2, _, rz = radii(v, hole, CALC_ID)
    p, least = net_pressure(v, hole, CALC_ID)
    radial = 2.0 * p * cantilever(r1, r2) / (r1 + r2)
    top = p * (inward(hole, rz) - 2.0 * rz * cantilever(r1, rz) / (r1 + rz)) / (rz - hole)
    if top <= 0.0:
        ctx.warn(
            "no_steel_on_top",
            "The inner overhang does not pull at the top. Leave out the top steel, unless one edge gets less than the weight of footing and soil or hot gas passes (12.4.8).",
        )
    result = {
        "radial_moment": radial,
        "hoop_moment": radial / 2.0,
        "inside_moment": top,
        "pressure": p,
        "radius_ratio": r1 / rz,
        **lifting(v, least, ctx),
    }
    if bars_wanted(v, CALC_ID):
        result.update(radial_steel=steel(v, radial), hoop_steel=steel(v, radial / 2.0), inside_steel=steel(v, top))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a ring footing slab below a ring wall (GB 50051)",
        version="1.0.0",
        summary="Radial and hoop moments at the bottom and the hoop moment at the top of the inner overhang of a ring-shaped slab below a chimney or a tower, to GB 50051-2013, 12.4.5.",
        keywords=(
            "ring footing",
            "annular foundation slab",
            "chimney foundation",
            "radial moment",
            "hoop moment",
            "inner overhang",
            "环形基础",
            "板式基础",
            "径向弯矩",
            "环向弯矩",
            "内悬挑",
            "烟囱基础",
            "GB 50051",
        ),
        inputs=(
            OUTER,
            WALL_OUT,
            WALL_IN,
            HOLE,
            *LOADS,
            positive(
                "effective_depth", "Effective depth of the slab at the outer face of the wall.", "mm", "h_0", False
            ),
            positive("steel_strength", "Design strength of the bars.", "MPa", "f_y", False),
        ),
        outputs=(
            Output(
                "radial_moment",
                "Radial moment at the bottom, at the outer face of the wall, per metre.",
                "kN*m/m",
                "M_R",
            ),
            Output("hoop_moment", "Hoop moment at the bottom per metre.", "kN*m/m", "M_θ"),
            Output(
                "inside_moment",
                "Hoop moment at the top of the inner overhang, per metre. Negative means no pull at the top.",
                "kN*m/m",
                "M_θT",
            ),
            Output("pressure", "Even net pressure that the slab is calculated for.", "kPa", "p"),
            Output("radius_ratio", "Outer radius over the mean radius of the wall.", "1", "r_1/r_z"),
            Output("top_pressure", "Load from above on the overhang at the edge that lifts.", "kPa", "q"),
            Output("top_moment", "Moment at the top of the outer overhang from it, per metre.", "kN*m/m", "M_q"),
            Output("radial_steel", "Bars for the radial moment, per metre.", "mm**2/m", "A_R"),
            Output("hoop_steel", "Hoops at the bottom, per metre.", "mm**2/m", "A_θ"),
            Output("inside_steel", "Hoops at the top of the inner overhang, per metre.", "mm**2/m", "A_T"),
        ),
        formulas=(
            "r_z = (r_2 + r_3)/2",
            "A = π·(r_1² − r_4²), I = π·(r_1⁴ − r_4⁴)/4",
            "p = N/A + M·(r_1 + r_2)/(2·I), or p_n",
            "M_R = p·(2·r_1³ − 3·r_1²·r_2 + r_2³)/(3·(r_1 + r_2)), M_θ = M_R/2",
            "m_i = (2·r_4³ − 3·r_4²·r_z + r_z³)/r_z",
            "m_o = (4·r_1³ − 6·r_1²·r_z + 2·r_z³)/(r_1 + r_z)",
            "M_θT = p·r_z·(m_i − m_o)/(6·(r_z − r_4))",
            "q = M·r_1/I − N/A ≥ 0, M_q = q·(r_1 − r_2)²/2",
            "A_s = M_i/(0.9·f_y·h_0)",
        ),
        assumptions=(
            EVEN,
            WEDGES,
        ),
        limitations=(
            SCOPE,
            "Flue gas that heats the footing needs its own check (12.4.12 to 12.4.14): add 15 % of steel when you leave out the stresses from heat.",
            "For a base that lifts off, take the pressure from the true distribution, less the weight of footing and soil, and give it as net_pressure.",
            "Punching and the outline of the slab are in mechanical/C-4603.",
        ),
        sources=(
            gb50051("12.4.2, 12.4.5, 12.4.8 and 12.4.9", "Pressure, moments and top steel."),
            gb50135("7.3.5", "The same pressure for towers, also when part of the base lifts off."),
            gb50007("8.2.12", "Bars from the moment with a lever arm of 0.9·h_0."),
        ),
        related=(
            "mechanical/C-4601",
            "mechanical/C-4603",
            "mechanical/C-2004",
            "mechanical/C-3010",
        ),
        formula=_formula,
    )
)
