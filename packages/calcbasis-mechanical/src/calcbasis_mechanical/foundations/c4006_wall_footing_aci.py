"""mechanical/C-4006 — Reinforced strip footing below a wall (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import PSI, YIELD_STRENGTH, aci318, bending_steel, check_range, root_psi, slab_minimum_steel
from ._codes import SCOPE_CODES as SCOPE
from ._gb import not_negative, positive

CALC_ID = "mechanical/C-4006"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("aci318_95", f, fy, CALC_ID)
    b, wall, h = v["width"], v["wall_width"], v["height"]
    d = h - v["steel_cover"]
    if wall >= b or d <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: wall_width must be below width, and steel_cover below height.",
            hint="width and wall_width are in m, height and steel_cover in mm unless you give other units.",
        )
    dead, live = v["dead_load"], v["live_load"]
    service = (dead + live) / b
    factored = (1.4 * dead + 1.7 * live) / b
    out = (b - wall) / 2.0
    arm = out + (wall / 4.0 if v["wall"] == "masonry" else 0.0)
    shear = factored * max(out - d / 1000.0, 0.0)
    capacity = 0.85 * 2.0 * root_psi(f) * PSI * d
    use = 100.0 * shear / capacity
    moment = factored * arm**2 / 2.0
    by_moment = bending_steel("aci318_95", f, fy, moment * 1e6, 1000.0, d, CALC_ID)
    least = slab_minimum_steel("aci318_95", f, fy, 1000.0, d, h)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_exceeded", f"The shear force uses {use:.4g} % of the capacity: make the footing thicker.")
    if d < 152.4 * (1.0 - 1e-9):
        ctx.warn("too_thin", "The footing needs at least 152 mm (6 in) above its bottom steel (15.7).")
    if by_moment < least:
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides, not the moment.")
    result = {
        "shear_utilization": use,
        "required_steel": max(by_moment, least),
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "largest_spacing": min(3.0 * h, 457.2),
        "service_pressure": service,
        "factored_pressure": factored,
        "shear_force": shear,
        "shear_capacity": capacity,
        "moment": moment,
        "overhang": out,
        "effective_depth": d,
    }
    allowed = v["net_allowable_pressure"]
    if allowed is not None:
        result["needed_width"] = (dead + live) / allowed
        result["soil_utilization"] = 100.0 * service / allowed
        if service > allowed * (1.0 + 1e-9):
            ctx.warn("soil_pressure_exceeded", f"The footing must be at least {(dead + live) / allowed:.4g} m wide.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced strip footing below a wall (ACI 318-95)",
        version="1.0.0",
        summary="Width, shear, moment and steel for one metre of a strip footing below a concrete or masonry wall, from dead and live load, to ACI 318-95, chapter 15.",
        keywords=(
            "wall footing",
            "strip footing",
            "ACI 318",
            "one-way shear",
            "footing reinforcement",
            "美标条形基础",
            "墙下条形基础",
            "条形基础配筋",
            "美标基础",
        ),
        inputs=(
            not_negative("dead_load", "Dead load of the wall on one metre, without load factor.", "kN/m", "D"),
            not_negative("live_load", "Live load of the wall on one metre, without load factor.", "kN/m", "L"),
            positive("width", "Width of the footing.", "m", "b"),
            positive("wall_width", "Thickness of the wall at the footing.", "m", "b_w"),
            Param(
                "wall",
                "Material of the wall. Below masonry the section for the moment lies halfway between the middle and the face.",
                kind="choice",
                choices=("concrete", "masonry"),
                default="concrete",
                default_reason="section at the face of the wall",
            ),
            positive("height", "Height of the footing.", "mm", "h"),
            positive("steel_cover", "Distance from the bottom to the centre of the main steel.", "mm", "a_s"),
            positive("concrete_strength", "Specified cylinder strength of the concrete.", "MPa", "f_c"),
            YIELD_STRENGTH,
            positive(
                "net_allowable_pressure",
                "Allowable soil pressure less the weight of the footing and the soil on it.",
                "kPa",
                "q_a",
                False,
            ),
        ),
        outputs=(
            Output("shear_utilization", "Shear force over shear capacity.", "percent", "η"),
            Output("required_steel", "Main steel across the wall per metre.", "mm**2/m", "A_s"),
            Output("steel_by_moment", "Steel for the moment.", "mm**2/m", "A_s1"),
            Output("minimum_steel", "Smallest steel, for shrinkage and temperature.", "mm**2/m", "A_smin"),
            Output("largest_spacing", "Largest spacing of the main bars.", "mm", "s_max"),
            Output("service_pressure", "Net soil pressure without load factors.", "kPa", "q_s"),
            Output("factored_pressure", "Net soil pressure with load factors.", "kPa", "q_u"),
            Output("shear_force", "Shear force per metre at the distance d from the wall.", "kN/m", "V_u"),
            Output("shear_capacity", "Shear capacity per metre.", "kN/m", "V_c"),
            Output("moment", "Moment per metre with load factors.", "kN*m/m", "M_u"),
            Output("overhang", "Overhang from the wall face.", "m", "b_1"),
            Output("effective_depth", "Effective depth of the footing.", "mm", "d"),
            Output("needed_width", "Width that the soil needs.", "m", "b_req"),
            Output("soil_utilization", "Service pressure over the allowable net pressure.", "percent", "η_s"),
        ),
        formulas=(
            "q_s = (D + L)/b, b_req = (D + L)/q_a, η_s = q_s/q_a",
            "q_u = (1.4·D + 1.7·L)/b, b_1 = (b − b_w)/2, d = h − a_s",
            "V_u = q_u·(b_1 − d), V_c = 0.85·2·√f_c·d in psi, η = V_u/V_c",
            "M_u = q_u·b_1²/2, for masonry (b_1 + b_w/4) in place of b_1",
            "A_s1 from 0.9·A_s1·f_y·(d − x_a/2) = M_u, x_a = A_s1·f_y/(0.85·f_c)",
            "A_smin = 0.0018·h for bars of 414 MPa, 0.0020·h for weaker ones",
            "A_s = max(A_s1, A_smin), s_max = min(3·h, 457 mm)",
        ),
        assumptions=(
            "The wall stands in the middle of the footing and the load is centred.",
            "The weight of the footing and of the soil on it causes no shear and no moment.",
        ),
        limitations=(
            SCOPE,
            "Wind and earthquake need the further load combinations of 9.2.",
            "Bars must reach far enough past the section, see mechanical/C-1412. Concrete against soil needs 76 mm (3 in) of cover.",
            "Steel along the wall follows the smallest steel too.",
        ),
        sources=(
            aci318(
                "7.7.1, 7.12.2, 9.2.1, 9.3.2, 10.5.4, 11.3.1.1, 11.12.1.1, 15.2, 15.4, 15.5 and 15.7",
                "Design of footings.",
            ),
        ),
        related=(
            "mechanical/C-4005",
            "mechanical/C-1404",
            "mechanical/C-1407",
            "mechanical/C-1412",
        ),
        formula=_formula,
    )
)
