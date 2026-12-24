"""mechanical/C-4601 — Bending of a round footing slab below a ring wall (GB 50051)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb50051, gb50135, positive
from ._round_slab import (
    EVEN,
    LOADS,
    OUTER,
    WALL_IN,
    WALL_OUT,
    WEDGES,
    bars_wanted,
    cantilever,
    lifting,
    net_pressure,
    radii,
    steel,
)

CALC_ID = "mechanical/C-4601"
SCOPE = "Follows GB 50051-2013, 12.4, for a slab below one ring-shaped wall."


def _formula(v, ctx):
    r1, r2, r3, rz = radii(v, 0.0, CALC_ID)
    p, least = net_pressure(v, 0.0, CALC_ID)
    mesh = v["bar_layout"] == "mesh"
    wide = r1 / rz > 1.8 * (1.0 + 1e-9)
    if wide:
        ctx.warn(
            "wide_overhang",
            f"r_1/r_z is {r1 / rz:.3g}. Above 1.8 the shape does not work well and is not advised (12.4.6).",
        )
    if mesh:
        radial = hoop = p * cantilever(r1, r2) / r1
        top = p * (rz**2 / 6.0 - cantilever(r1, rz) / r1)
    else:
        if wide:
            radial = (
                p / (12.0 * r2) * (2.0 * r2**3 + 3.0 * r1**2 * r3 + r1**2 * r2 - 3.0 * r1 * r2**2 - 3.0 * r1 * r2 * r3)
            )
            hoop = p / 12.0 * (4.0 * r1**2 - 3.0 * r1 * r2 - 3.0 * r1 * r3)
        else:
            radial = 2.0 * p * cantilever(r1, r2) / (r1 + r2)
            hoop = radial / 2.0
        top = p * (rz**2 / 6.0 - 2.0 * cantilever(r1, rz) / (r1 + rz))
    if top <= 0.0:
        ctx.warn(
            "no_steel_on_top",
            "The moment inside the wall does not pull at the top. Leave out the top steel, unless one edge gets less than the weight of footing and soil or hot gas passes (12.4.8).",
        )
    result = {
        "radial_moment": radial,
        "hoop_moment": hoop,
        "inside_moment": top,
        "pressure": p,
        "radius_ratio": r1 / rz,
        **lifting(v, least, ctx),
    }
    if bars_wanted(v, CALC_ID):
        result.update(radial_steel=steel(v, radial), hoop_steel=steel(v, hoop), inside_steel=steel(v, top))
    if v["bar_diameter"] is not None:
        if not mesh:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bottom steel can only be cut back here for bar_layout mesh.",
                hint="For radial bars the code gives the radius as a curve (Figure 12.4.11-2). Leave bar_diameter out.",
            )
        result["free_radius"] = max(r3 + r2 - r1 - 35.0 * v["bar_diameter"] / 1000.0, 0.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a round footing slab below a ring wall (GB 50051)",
        version="1.0.0",
        summary="Radial and hoop moments at the bottom and the moments at the top of a round slab below a chimney or a tower, with radial and hoop bars or with a square mesh, to GB 50051-2013, 12.4.",
        keywords=(
            "round footing",
            "circular foundation slab",
            "chimney foundation",
            "tower foundation",
            "radial moment",
            "hoop moment",
            "圆形基础",
            "板式基础",
            "径向弯矩",
            "环向弯矩",
            "方格网配筋",
            "烟囱基础",
            "GB 50051",
        ),
        inputs=(
            OUTER,
            WALL_OUT,
            WALL_IN,
            *LOADS,
            Param(
                "bar_layout",
                "radial: bars from the wall outwards and hoops at the bottom, a square mesh at the top. mesh: a square mesh at both faces.",
                kind="choice",
                choices=("radial", "mesh"),
            ),
            positive(
                "effective_depth", "Effective depth of the slab at the outer face of the wall.", "mm", "h_0", False
            ),
            positive("steel_strength", "Design strength of the bars.", "MPa", "f_y", False),
            positive(
                "bar_diameter",
                "Diameter of the bars of a bottom mesh, to see how far it can be left out in the middle.",
                "mm",
                "d",
                False,
            ),
        ),
        outputs=(
            Output(
                "radial_moment",
                "Radial moment at the bottom, at the outer face of the wall, per metre. For a mesh the moment in both directions.",
                "kN*m/m",
                "M_R",
            ),
            Output("hoop_moment", "Hoop moment at the bottom per metre. For a mesh the same as M_R.", "kN*m/m", "M_θ"),
            Output(
                "inside_moment",
                "Moment at the top inside the wall, in both directions, per metre. Negative means no pull at the top.",
                "kN*m/m",
                "M_T",
            ),
            Output("pressure", "Even net pressure that the slab is calculated for.", "kPa", "p"),
            Output(
                "radius_ratio",
                "Outer radius over the mean radius of the wall. About 1.5 is a good shape.",
                "1",
                "r_1/r_z",
            ),
            Output("top_pressure", "Load from above on the overhang at the edge that lifts.", "kPa", "q"),
            Output("top_moment", "Moment at the top of the outer overhang from it, per metre.", "kN*m/m", "M_q"),
            Output("radial_steel", "Bars for the radial moment, per metre.", "mm**2/m", "A_R"),
            Output("hoop_steel", "Hoops for the hoop moment, per metre.", "mm**2/m", "A_θ"),
            Output("inside_steel", "Bars at the top inside the wall, per metre, in both directions.", "mm**2/m", "A_T"),
            Output("free_radius", "Radius in the middle that needs no bottom mesh.", "m", "r_d"),
        ),
        formulas=(
            "r_z = (r_2 + r_3)/2",
            "p = N/A + M·(r_1 + r_2)/(2·I), or p_n",
            "M_R = p·(2·r_1³ − 3·r_1²·r_2 + r_2³)/(3·(r_1 + r_2)), M_θ = M_R/2 (r_1/r_z ≤ 1.8)",
            "M_R = p·(2r_2³+3r_1²r_3+r_1²r_2−3r_1r_2²−3r_1r_2r_3)/(12·r_2) (> 1.8)",
            "M_θ = p·(4·r_1² − 3·r_1·r_2 − 3·r_1·r_3)/12 (> 1.8)",
            "M_T = p/6·(r_z² − (4·r_1³ − 6·r_1²·r_z + 2·r_z³)/(r_1 + r_z))",
            "mesh: M_R = M_θ = p·(2·r_1³ − 3·r_1²·r_2 + r_2³)/(6·r_1)",
            "mesh: M_T = p/6·(r_z² − 2·r_1² + 3·r_1·r_z − r_z³/r_1)",
            "q = M·r_1/I − N/A ≥ 0, M_q = q·(r_1 − r_2)²/2",
            "A_s = M_i/(0.9·f_y·h_0)",
            "r_d = r_3 + r_2 − r_1 − 35·d (mesh)",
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
            gb50051("12.4.2 and 12.4.5 to 12.4.11", "Pressure, moments, top steel and the part without bottom steel."),
            gb50135("7.3.5", "The same pressure for towers, also when part of the base lifts off."),
            gb50007("8.2.12", "Bars from the moment with a lever arm of 0.9·h_0."),
        ),
        related=(
            "mechanical/C-4602",
            "mechanical/C-4603",
            "mechanical/C-2003",
            "mechanical/C-3010",
        ),
        formula=_formula,
    )
)
