"""mechanical/K-3414 — turning a ship block with two trolleys."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-3414"


def _place(x, y, angle):
    return x * math.cos(angle) + y * math.sin(angle), y * math.cos(angle) - x * math.sin(angle)


def _formula(v, ctx):
    weight = v["block_mass"] * GRAVITY
    first = (-v["first_side"], v["first_height"])
    second = (v["second_side"], v["second_height"])
    target = math.radians(v["angle"])

    def share(angle):
        (xa, ya), (xb, yb) = _place(*first, angle), _place(*second, angle)
        gap = xb - xa
        if gap <= 1e-6 * (first[0] ** 2 + second[0] ** 2) ** 0.5:
            return None
        return weight * xb / gap, -weight * xa / gap, gap, yb - ya

    now = share(target)
    if now is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at this angle one lifting point hangs above the other.",
            hint="Use a smaller angle. The second trolley must let go before the points are in line.",
        )
    steps = 360
    path = []
    for k in range(steps + 1):
        state = share(target * k / steps)
        if state is None or min(state[0], state[1]) < 0.0:
            break
        path.append(state)
    one, two, gap, rise = now
    out = {
        "first_force": one,
        "second_force": two,
        "hook_distance": gap,
        "height_difference": rise,
    }
    if path:
        out["largest_first"] = max(p[0] for p in path)
        out["largest_second"] = max(p[1] for p in path)
    turn = math.atan2(first[0], first[1])
    free = -turn if first[1] > 0.0 else None
    if free is not None:
        out["release_angle"] = math.degrees(free)
    if min(one, two) < 0.0:
        ctx.warn(
            "slack_rope", "One rope would have to push at this angle. The block has already swung below the other hook."
        )
    if v["span"] is not None:
        spot = v["first_position"] if v["first_position"] is not None else v["span"] / 2.0
        other = spot + gap
        if other > v["span"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the second trolley is beyond the span.",
                hint="Lower first_position or raise span.",
            )
        far = (one * spot + two * other) / v["span"]
        near = one + two - far
        out |= {
            "near_reaction": near,
            "far_reaction": far,
            "girder_moment": max(near * spot, far * (v["span"] - other)),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Turning a ship block with two trolleys",
        version="1.0.0",
        summary="Hook forces of the upper and lower trolley of a shipyard gantry crane while a block turns in the air, the angle at which one trolley carries it all, and the girder moment.",
        keywords=(
            "ship block turning gantry crane",
            "goliath crane upper lower trolley hook load",
            "tilting a load with two hooks",
            "造船门式起重机 翻身",
            "上小车 下小车 抬吊 分段翻身",
            "空中翻身 吊钩受力",
        ),
        inputs=(
            positive("block_mass", "Mass of the block with lifting gear.", "t", "m"),
            positive("first_side", "First lifting point from the centre of mass, along the block.", "m", "a_1"),
            Param(
                "first_height", "First lifting point above the centre of mass, before turning.", unit="m", symbol="c_1"
            ),
            positive("second_side", "Second lifting point from the centre of mass, to the other side.", "m", "a_2"),
            Param(
                "second_height",
                "Second lifting point above the centre of mass, before turning.",
                unit="m",
                symbol="c_2",
            ),
            Param(
                "angle",
                "Angle of the block. It turns so that the second point goes down.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=120.0,
            ),
            positive("span", "Span of the crane.", "m", "S", required=False),
            positive("first_position", "First hook from the near leg. Empty: midspan.", "m", "x_1", required=False),
        ),
        outputs=(
            Output("first_force", "Force at the first point.", "kN", "F_1"),
            Output("second_force", "Force at the second point.", "kN", "F_2"),
            Output("largest_first", "Largest force at the first point from level to this angle.", "kN", "F_1max"),
            Output("largest_second", "Largest force at the second point from level to this angle.", "kN", "F_2max"),
            Output("hook_distance", "Level distance of the two hooks.", "m", "e"),
            Output("height_difference", "Second point above the first one. Negative: below it.", "m", "Δh"),
            Output("release_angle", "Angle at which the first hook carries the whole block.", "deg", "θ_0"),
            Output("near_reaction", "Reaction of the girder at the near leg.", "kN", "R_1"),
            Output("far_reaction", "Reaction of the girder at the far leg.", "kN", "R_2"),
            Output("girder_moment", "Largest girder moment from the two hooks.", "kN*m", "M"),
        ),
        formulas=(
            "x_A = −a_1·cos θ + c_1·sin θ, x_B = a_2·cos θ + c_2·sin θ, e = x_B − x_A",
            "F_1 = m·g·x_B/e, F_2 = −m·g·x_A/e",
            "Δh = −(a_1 + a_2)·sin θ + (c_2 − c_1)·cos θ",
            "F_1max, F_2max = largest values from 0 to θ, while both ropes pull",
            "tan θ_0 = a_1/c_1",
            "R_2 = [F_1·x_1 + F_2·(x_1 + e)]/S, R_1 = F_1 + F_2 − R_2, M = max[R_1·x_1, R_2·(S − x_1 − e)]",
        ),
        assumptions=(
            "Both ropes hang plumb. The trolleys follow the block as it turns.",
            "The block turns slowly, so its inertia does not count.",
            "The centre of mass and both lifting points lie in one plane.",
        ),
        limitations=(
            "Add a dynamic factor and an allowance for the mass and centre of the block, which are often not known well.",
            "Ropes that hang at an angle add a side pull on both trolleys.",
            "Slings that touch the edge of the block move the lifting point. Run the page again with the new point.",
            "Self weight of girder and trolleys is not included in the girder moment.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6012", "mechanical/K-3305", "mechanical/K-3402", "mechanical/K-3004"),
        formula=_formula,
    )
)
