"""mechanical/R-3501 — Stair slab: load, moment and steel (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ..loads._gb_live_sources import gb55001
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    limit_depth,
    one_side_steel,
    statics,
    stress_block,
)

CALC_ID = "mechanical/R-3501"


def _formula(v, ctx):
    grade, steel = v["concrete"], v["steel"]
    span, thick, rise, going = v["span"], v["thickness"], v["rise"], v["going"]
    h0 = thick - v["bar_edge"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: bar_edge must be below thickness.", hint="It is the cover and half a bar."
        )
    cosine = going / math.hypot(going, rise)
    weight = v["unit_weight"] * (thick / cosine + rise / 2.0) / 1e3
    finish = v["finish_load"] * (going + rise) / going
    dead = weight + finish + v["other_load"]
    design = v["dead_factor"] * dead + v["live_factor"] * v["live_load"]
    moment = design * span**2 / v["moment_divisor"]
    shear = 0.5 * design * span * cosine
    fc, ft = CONCRETE[grade][0], CONCRETE[grade][1]
    fy = STEEL[steel][1]
    found = one_side_steel(moment * 1e6, 1000.0, h0, stress_block(grade)[0] * fc, fy)
    if found is None or found[1] > limit_depth(grade, steel) * h0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the slab is too thin for this moment.", hint="Make it thicker.")
    lowest = 0.0015 if steel == "HRB500" else 0.0020
    least = max(lowest, 0.45 * ft / fy) * 1000.0 * thick
    needed = max(found[0], least)
    strength = 0.7 * ft * h0 * min((800.0 / max(h0, 800.0)) ** 0.25, 1.0)
    slender = span * 1e3 / thick
    if shear > strength * (1.0 + 1e-9):
        ctx.warn("shear", "The shear force is above the strength of a slab without stirrups. Make the slab thicker.")
    if slender > 30.0 * (1.0 + 1e-9):
        ctx.warn("slender", "The span is more than 30 times the thickness. GB/T 50010, 9.1.2 advises a thicker slab.")
    return {
        "moment": moment,
        "steel_needed": needed,
        "steel_by_moment": found[0],
        "least_steel": least,
        "design_load": design,
        "dead_load": dead,
        "own_weight": weight,
        "shear": shear,
        "shear_utilization": 100.0 * shear / strength,
        "top_steel": max(needed / 3.0, 1000.0 * math.pi * 16.0 / 200.0),
        "top_length": 0.25 * span,
        "cross_steel": max(0.15 * needed, 0.0015 * 1000.0 * thick),
        "angle": math.degrees(math.acos(cosine)),
        "slenderness": slender,
        "landing_load": 0.5 * design * span,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stair slab: load, moment and steel (GB/T 50010)",
        version="1.0.0",
        summary="Load per plan area, moment, bending steel and shear of a sloping stair slab between two landing beams, with cross bars and top bars, to GB/T 50010, 9.1 and the load factors of GB 55001.",
        keywords=(
            "stair",
            "staircase",
            "waist slab",
            "sloping slab",
            "stair flight",
            "GB/T 50010",
            "板式楼梯",
            "斜板",
            "梯段板",
            "楼梯配筋",
            "楼梯荷载",
        ),
        inputs=(
            positive(
                "span",
                "Plan length of the flight between the faces of the landing beams, plus a beam width if you want the axis span.",
                "m",
                "l_n",
            ),
            positive("rise", "Height of one step.", "mm", "r"),
            positive("going", "Plan depth of one step.", "mm", "g_s"),
            positive("thickness", "Thickness of the slab below the steps, at right angles to the slope.", "mm", "t"),
            CONCRETE_GRADE,
            BARS,
            not_negative("live_load", "Live load on the plan area.", "kPa", "q_k"),
            zero("finish_load", "Finish on treads and risers per area of its surface.", "kPa", "g_f", "no finish"),
            zero("other_load", "Plaster and railing per plan area.", "kPa", "g_o", "no other load"),
            Param(
                "bar_edge",
                "From the bottom face to the centre of the main bars.",
                unit="mm",
                symbol="a_s",
                default=25.0,
                default_reason="15 mm cover and a bar of 12 mm, rounded up",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_weight",
                "Unit weight of the slab.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment_divisor",
                "n in M = q·l²/n. 8 for free ends. Designers often use 10 where the slab is cast into the landing beams.",
                unit="1",
                symbol="n",
                default=8.0,
                default_reason="free ends, on the safe side",
                hard_min=8.0,
                hard_max=12.0,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "live_factor",
                "Partial factor of the live load.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("moment", "Design moment per metre of width.", "kN*m/m", "m"),
            Output("steel_needed", "Main bars that are needed.", "mm**2/m", "a_n"),
            Output("steel_by_moment", "Main bars from the moment alone.", "mm**2/m", "a_m"),
            Output("least_steel", "Least main bars.", "mm**2/m", "a_min"),
            Output("design_load", "Design load per plan area.", "kPa", "p"),
            Output("dead_load", "Dead load per plan area.", "kPa", "g_k"),
            Output("own_weight", "Weight of slab and steps per plan area.", "kPa", "g_w"),
            Output("shear", "Design shear force at the ends, at right angles to the slab.", "kN/m", "v"),
            Output("shear_utilization", "Shear force over the strength.", "percent", "η_v"),
            Output("top_steel", "Top bars at both ends if the slab is cast into the beams.", "mm**2/m", "a_e"),
            Output("top_length", "Plan length of these top bars into the span.", "m", "l_e"),
            Output("cross_steel", "Cross bars, at least one in each step.", "mm**2/m", "a_c"),
            Output("angle", "Slope of the flight.", "deg", "α"),
            Output("slenderness", "Span over thickness.", "1", "λ"),
            Output("landing_load", "Load of the flight on each landing beam.", "kN/m", "R"),
        ),
        formulas=(
            "cos α = g_s/√(g_s² + r²)",
            "g_w = γ·(t/cos α + r/2), g_k = g_w + g_f·(g_s + r)/g_s + g_o",
            "p = γ_G·g_k + γ_Q·q_k",
            "m = p·l_n²/n, v = p·l_n·cos α/2, R = p·l_n/2",
            "a_m = α_1·f_c·x/f_y with m = α_1·f_c·x·(h_0 − x/2), h_0 = t − a_s, x ≤ ξ_b·h_0",
            "a_min = max(0.20 %, 45·f_t/f_y %)·t, 0.15 % in place of 0.20 % with HRB500, a_n = max(a_m, a_min)",
            "η_v = v/(0.7·β_h·f_t·h_0), β_h = (800/h_0)^(1/4) for h_0 above 800 mm, else 1",
            "a_c = max(0.15·a_n, 0.15 %·t), a_e = max(a_n/3, bars of 8 mm at 200 mm), l_e = l_n/4",
            "λ = l_n/t",
        ),
        assumptions=(
            "The moment of a sloping slab under upright loads is that of a flat slab with the same plan length.",
            "The landings are not part of the span.",
        ),
        limitations=(
            SCOPE,
            "The axial force of the sloping slab is left out. It is small.",
            "In an earthquake a stair fixed at both ends works as a brace and needs its own check (GB/T 50011, 6.1.15).",
            "A flight that bends into its landing without a beam needs bars that cross at the inner corner.",
        ),
        sources=(
            gb50010("9.1.2, 9.1.6, 9.1.7", "Thickness, top bars and cross bars."),
            gb50010("6.2.10, 6.3.3, 8.5.1", "Bending, shear and least steel."),
            gb55001("3.1.13", "Partial factors 1.3 and 1.5."),
            statics,
        ),
        related=(
            "mechanical/R-3002",
            "mechanical/R-3001",
            "mechanical/R-3508",
        ),
        formula=_formula,
    )
)
