"""mechanical/Z-3401 — horizontal curve of a belt conveyor: side forces, radius and belt shift."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SIDEWAYS_CURVE, G, bisect, scope_error

CALC_ID = "mechanical/Z-3401"


def _formula(v, ctx):
    width, middle = v["belt_width"], v["center_width"]
    side = (width - middle) / 2.0
    if side <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the middle roll is wider than the belt.", hint="Check center_width."
        )
    if abs(v["belt_shift"]) > side:
        raise scope_error(CALC_ID, "the belt has left one of the side rolls.", "Lower belt_shift.")
    trough, bank = math.radians(v["troughing_angle"]), math.radians(v["banking_angle"])
    weight = G * (v["belt_mass"] + v["material_mass"]) * v["idler_spacing"] * math.cos(math.radians(v["slope"]))
    if weight <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the belt has no mass.", hint="Give belt_mass.")
    if v["troughing_angle"] <= 0.0 and v["banking_angle"] <= 0.0 and v["friction_center"] <= 0.0:
        raise scope_error(CALC_ID, "nothing holds a flat, level belt in a curve.", "Trough or bank the idlers.")
    rub = v["friction_share"]

    def forces(shift):
        inner, outer = weight * (side + shift) / width, weight * (side - shift) / width
        flat = weight * middle / width
        up, down = math.sin(trough + bank), math.sin(trough - bank)
        own = (inner * up - outer * down) * math.cos(trough) + flat * math.sin(bank)
        first = rub * v["friction_inside"] * inner * math.cos(trough + bank) * math.cos(trough)
        last = rub * v["friction_outside"] * outer * math.cos(trough - bank) * math.cos(trough)
        pressed = flat * math.cos(bank) + (inner * up + outer * down) * math.sin(trough)
        mid = rub * v["friction_center"] * pressed
        return own, first, mid, last, own + first + mid - last

    own, first, mid, last, hold = forces(v["belt_shift"])
    pull = 1000.0 * v["tension"] * v["idler_spacing"]
    out = {
        "weight_force": own,
        "friction_inside_force": first,
        "friction_center_force": mid,
        "friction_outside_force": last,
        "holding_force": hold,
    }
    if hold > 1e-9 * weight:
        out["least_radius"] = pull / hold
    else:
        ctx.warn("nothing_holds", "At this position no force holds the belt: it moves inwards.")
    if v["radius"] is None:
        return out
    inward = pull / v["radius"]
    out["inward_force"] = inward
    out["safety"] = hold / inward
    if forces(side)[4] < inward:
        ctx.warn("belt_runs_off", "The belt leaves the outer roll before it settles: enlarge the radius or bank more.")
    elif forces(-side)[4] > inward:
        ctx.warn("belt_runs_out", "The belt is pushed off the inner roll: bank or tilt the rolls less.")
    else:
        out["settling_shift"] = bisect(lambda x: forces(x)[4] - inward, -side, side)
        if v["allowed_shift"] is not None and abs(out["settling_shift"]) > v["allowed_shift"] * (1.0 + 1e-9):
            ctx.warn("shift_too_large", "The belt settles farther from the middle than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal curve of a belt conveyor: side forces, radius and belt shift",
        version="1.0.0",
        summary="Pull of a troughed belt towards the inside of a horizontal curve against the side forces of its weight on banked idlers and of tilted rolls, the least radius, and the sideways shift at which the belt settles.",
        keywords=(
            "horizontal curve",
            "curved conveyor",
            "banking",
            "tilted idlers",
            "belt drift",
            "curve radius",
            "平面转弯",
            "水平转弯",
            "转弯半径",
            "内曲线抬高",
            "托辊前倾",
            "跑偏",
            "侧向力",
        ),
        inputs=(
            Param("tension", "Belt pull at this place.", unit="kN", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "idler_spacing",
                "Distance of the idler sets.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "center_width",
                "Belt width on the middle roll.",
                unit="mm",
                symbol="b_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_shift",
                "Shift of the belt towards the inside for which the forces are given.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="belt in the middle",
            ),
            Param("belt_mass", "Mass of the belt per length.", unit="kg/m", symbol="m_B", hard_min=0.0),
            Param(
                "material_mass",
                "Mass of the material per length.",
                unit="kg/m",
                symbol="m_M",
                required=False,
                default=0.0,
                default_reason="empty belt",
                hard_min=0.0,
            ),
            Param("troughing_angle", "Troughing angle.", unit="deg", symbol="λ", hard_min=0.0, hard_max=60.0),
            Param(
                "banking_angle",
                "Banking: the inside of the idler sets is raised by this angle.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="not banked",
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param(
                "slope",
                "Slope of the conveyor.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level",
                hard_min=-30.0,
                hard_max=30.0,
            ),
            Param(
                "friction_inside",
                "Side friction factor of the inner roll, after its tilt.",
                symbol="μ_i",
                required=False,
                default=0.0,
                default_reason="rolls not tilted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "friction_center",
                "Side friction factor of the middle roll.",
                symbol="μ_c",
                required=False,
                default=0.0,
                default_reason="rolls not tilted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "friction_outside",
                "Side friction factor of the outer roll.",
                symbol="μ_o",
                required=False,
                default=0.0,
                default_reason="rolls not tilted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "friction_share",
                "Share of the friction that can be relied on.",
                symbol="f_v",
                required=False,
                default=0.7,
                default_reason="value in the example of the source",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "radius",
                "Radius of the curve.",
                unit="m",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_shift",
                "Allowed shift of the belt.",
                unit="mm",
                symbol="e_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("weight_force", "Side force of belt and material by their weight, outwards.", "N", "F_G"),
            Output("friction_inside_force", "Side force of the inner roll, outwards.", "N", "F_i"),
            Output("friction_center_force", "Side force of the middle roll, outwards.", "N", "F_c"),
            Output("friction_outside_force", "Side force of the outer roll, inwards.", "N", "F_o"),
            Output("holding_force", "All forces that hold the belt, outwards.", "N", "F_H"),
            Output("least_radius", "Radius at which these forces just balance the pull.", "m", "R_min"),
            Output("inward_force", "Force of the belt pull towards the inside, per idler set.", "N", "F_T"),
            Output("safety", "Holding force over the inward force.", "1", "S"),
            Output("settling_shift", "Shift at which the belt settles, positive towards the inside.", "mm", "e_s"),
        ),
        formulas=(
            "F_T = 1000·T·l/R, R_min = 1000·T·l/F_H",
            "b_i = (B − b_c)/2 + e, b_o = (B − b_c)/2 − e, G = g·(m_B + m_M)·l·cos α",
            "F_G = G/B·[b_i·sin(λ + β)·cos λ + b_c·sin β − b_o·sin(λ − β)·cos λ]",
            "F_i = f_v·μ_i·G·b_i/B·cos(λ + β)·cos λ, F_o = f_v·μ_o·G·b_o/B·cos(λ − β)·cos λ",
            "F_c = f_v·μ_c·G/B·[b_c·cos β + b_i·sin(λ + β)·sin λ + b_o·sin(λ − β)·sin λ]",
            "F_H = F_G + F_i + F_c − F_o, e_s from F_H(e_s) = F_T",
        ),
        assumptions=(
            "Weight is spread evenly over the width of the belt, as in the source. The belt lies on all three rolls.",
            "The rolls on both sides are tilted forwards, the middle one so that it pushes outwards.",
        ),
        limitations=(
            "Check the empty and the loaded belt, both at rest, at the start and while running, and the return run.",
            "The friction factors depend on the tilt and the load of the rolls, dirt and water. Take them from tests or the maker.",
            "Stretch of the outer edge and slack of the inner edge need a check of their own.",
        ),
        sources=(SIDEWAYS_CURVE,),
        related=(
            "mechanical/Z-3301",
            "mechanical/Z-3303",
            "mechanical/Z-2001",
            "mechanical/Z-4205",
        ),
        formula=_formula,
    )
)
