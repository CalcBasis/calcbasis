"""mechanical/C-9008 — Ring footing of a cooling tower or water tower (GB 50191)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50191, is11089, not_negative, positive, statics, zero
from ._shapes import pressure, ring

CALC_ID = "mechanical/C-9008"
SCOPE = "Follows GB 50191-2012 for the check in an earthquake. The ring forces are our own statics of a stiff ring."
FREE_ANGLE = 30.0  # degrees, 12.2.9


def _formula(v, ctx):
    line, inner, outer = v["shell_radius"], v["inner_radius"], v["outer_radius"]
    if not inner < line < outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the shell must stand on the ring (inner_radius < shell_radius < outer_radius).",
            hint="All three count from the axis of the tower.",
        )
    area = math.pi * (outer**2 - inner**2)
    own = v["footing_pressure"] * area
    load = 2.0 * math.pi * line * v["line_load"] + own
    moment = math.pi * line**2 * v["varying_line_load"] + v["push"] * v["push_height"]
    modulus = math.pi * (outer**4 - inner**4) / (4.0 * outer)
    p = pressure(load, moment, outer, modulus, lambda x: ring(outer, inner, x), CALC_ID)
    free = 0.0 if p["share"] >= 100.0 else 2.0 * math.degrees(math.acos((p["contact"] - outer) / outer))
    if free > FREE_ANGLE * (1.0 + 1e-9):
        ctx.warn(
            "lifts_off_too_far",
            f"The ring lifts off over {free:.4g}°. GB 50191 allows 30° for ring and inverted T footings.",
        )
    centre = 2.0 * (outer**3 - inner**3) / (3.0 * (outer**2 - inner**2))
    tension = v["thrust"] * line
    turn = v["line_load"] * line * (centre - line) - v["thrust"] * line * v["thrust_height"]
    result = {
        "total_load": load,
        "total_moment": moment,
        "mean_pressure": p["mean"],
        "maximum_pressure": p["max"],
        "minimum_pressure": p["min"],
        "free_angle": free,
        "even_pressure": p["mean"] + 0.5 * moment / modulus,
        "ring_tension": tension,
        "ring_moment": turn,
        "pressure_radius": centre,
    }
    if v["steel_strength"] is not None and tension > 0.0:
        result["tension_steel"] = 1000.0 * tension / v["steel_strength"]
    if v["seismic_capacity"] is not None:
        use = 100.0 * max(p["mean"], p["max"] / 1.2) / v["seismic_capacity"]
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The soil is used to {use:.4g} %.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ring footing of a cooling tower or water tower (GB 50191)",
        version="1.0.0",
        summary="Soil pressure below a ring footing from the line load of the shell, the angle over which the ring lifts off in an earthquake (GB 50191, 12.2.9), and the ring tension and ring moment from the sloping columns.",
        keywords=(
            "冷却塔的环基 地震脱开",
            "ring below a cooling tower",
            "cooling tower",
            "water tower",
            "ring footing",
            "ring foundation",
            "annular footing",
            "ring tension",
            "hoop force",
            "lift off",
            "zero pressure zone",
            "inclined columns",
            "冷却塔基础",
            "水塔基础",
            "环形基础",
            "环板基础",
            "倒T形基础",
            "环基",
            "斜支柱",
            "零应力区",
            "环向拉力",
            "GB 50191",
            "IS 11089",
        ),
        inputs=(
            positive(
                "shell_radius", "Radius of the line where the columns or the shell stand on the ring.", "m", "r_s"
            ),
            positive("inner_radius", "Inner radius of the footing.", "m", "r_1"),
            positive("outer_radius", "Outer radius of the footing.", "m", "r_2"),
            positive("line_load", "Even vertical load along the shell line, from the weight.", "kN/m", "q_0"),
            not_negative(
                "varying_line_load",
                "Largest part of the vertical line load that changes as the cosine around the ring, from wind or earthquake.",
                "kN/m",
                "q_1",
            ),
            zero(
                "push", "Horizontal load at the top of the footing.", "kN", "H", "its moment is part of the line load"
            ),
            zero(
                "push_height",
                "Height of the footing, from its base to the level where the horizontal load acts.",
                "m",
                "h_f",
                "the moment counts at the base already",
            ),
            zero(
                "footing_pressure",
                "Weight of the footing and of the soil on it, per area of the base.",
                "kPa",
                "g_f",
                "the weight is part of the line load",
            ),
            Param(
                "thrust",
                "Horizontal push of the sloping columns on the ring, positive outward.",
                unit="kN/m",
                symbol="t_0",
                default=0.0,
                default_reason="upright columns",
            ),
            zero(
                "thrust_height",
                "Height of that push above the middle of the section of the ring.",
                "m",
                "z_t",
                "the push acts at the middle of the ring",
            ),
            positive(
                "seismic_capacity",
                "Bearing capacity of the soil for this load, in an earthquake f_aE.",
                "kPa",
                "f_aE",
                False,
            ),
            positive("steel_strength", "Design strength of the ring bars.", "MPa", "f_y", False),
        ),
        outputs=(
            Output("maximum_pressure", "Largest pressure at the edge.", "kPa", "p_max"),
            Output("minimum_pressure", "Smallest pressure at the edge.", "kPa", "p_min"),
            Output("mean_pressure", "Mean pressure on the whole base.", "kPa", "p_m"),
            Output("free_angle", "Angle at the centre over which the outer edge lifts off.", "deg", "θ_0"),
            Output("utilization", "Larger of p_m/f_aE and p_max/(1.2·f_aE).", "percent", "η"),
            Output(
                "ring_tension", "Tension in the ring from the push of the columns, negative for compression.", "kN", "T"
            ),
            Output("tension_steel", "Ring bars for this tension.", "mm**2", "A_s"),
            Output("ring_moment", "Moment in the ring section, positive with tension at the bottom.", "kN*m", "M_r"),
            Output("even_pressure", "Even pressure p_m + 0.5·Δp for the bending of the slab.", "kPa", "p_e"),
            Output("total_load", "Load on the soil.", "kN", "N"),
            Output("total_moment", "Moment at the base.", "kN*m", "M"),
            Output("pressure_radius", "Radius where the even soil pressure of a sector acts.", "m", "r_p"),
        ),
        formulas=(
            "N = 2·π·r_s·q_0 + g_f·π·(r_2² − r_1²), M = π·r_s²·q_1 + H·h_f",
            "p_max, p_min = N/A ± M/W, W = π·(r_2⁴ − r_1⁴)/(4·r_2); without tension when the ring lifts off",
            "θ_0 ≤ 30° (GB 50191, 12.2.9)",
            "p_e = N/A + 0.5·M/W (IS 11089, 5.1.2)",
            "T = t_0·r_s",
            "M_r = q_0·r_s·(r_p − r_s) − t_0·r_s·z_t, r_p = 2·(r_2³ − r_1³)/(3·(r_2² − r_1²))",
        ),
        assumptions=(
            "The ring and the shell are stiff together, so the soil pressure is linear.",
            "The ring moment comes from the even loads alone.",
            "The angle is taken at the outer edge, where it is largest.",
        ),
        limitations=(
            SCOPE,
            "GB 50191, 12.2.9, wants single footings of a cooling tower to have no part without pressure.",
            "For the check in an earthquake GB 50191, 12.2.7, adds 0.25 times the wind and 0.6 times the temperature. Enter loads with these shares.",
            "Local bending between the columns and the change of the push around the ring need their own check.",
            "The slab beside the shell bends as in C-4602. Take the even pressure p_e there.",
        ),
        sources=(
            gb50191("4.2.4, 12.2.7 and 12.2.9", "Soil pressure, combination and the angle without pressure."),
            is11089("5.1.2", "Even pressure for the bending of the ring slab."),
            statics,
        ),
        related=(
            "mechanical/C-2004",
            "mechanical/C-4602",
            "mechanical/C-9005",
        ),
        formula=_formula,
    )
)
