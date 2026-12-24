"""mechanical/K-4207 — path of the head of a double-lever jib."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-4207"
STEPS = 360


def _formula(v, ctx):
    boom, front, rear, tie = v["boom_length"], v["front_length"], v["rear_length"], v["tie_length"]
    cx, cy = -v["tie_back"], v["tie_height"]
    bend = math.radians(v["jib_angle"])
    low, high = v["lowest_angle"], v["highest_angle"]
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest boom angle must be above the lowest one.",
            hint="The lowest angle belongs to the largest radius.",
        )

    def state(angle):
        ax, ay = boom * math.cos(angle), boom * math.sin(angle)
        dx, dy = ax - cx, ay - cy
        gap = math.hypot(dx, dy)
        along = (gap * gap + tie * tie - rear * rear) / (2.0 * gap)
        rest = tie * tie - along * along
        if rest <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: tie and jib do not meet at a boom angle of {math.degrees(angle):.1f} deg.",
                hint="Check the length and the fixed point of the tie, or make the range of angles smaller.",
            )
        up = math.sqrt(rest)
        bx, by = cx + (along * dx - up * dy) / gap, cy + (along * dy + up * dx) / gap
        way = math.atan2(by - ay, bx - ax) - bend
        px, py = front * math.cos(way), front * math.sin(way)
        # Turning rates per unit of boom rotation: B moves square to the tie.
        tx, ty, rx, ry = bx - cx, by - cy, bx - ax, by - ay
        turn = -(-tx * ay + ty * ax) / (-tx * ry + ty * rx)
        return ax + px, ay + py, ax + turn * px

    rows = [state(math.radians(low + (high - low) * k / STEPS)) for k in range(STEPS + 1)]
    heights = [r[1] for r in rows]
    rates = [abs(r[2]) for r in rows]
    span = max(r[0] for r in rows) - min(r[0] for r in rows)
    result = {
        "largest_radius": max(r[0] for r in rows),
        "smallest_radius": min(r[0] for r in rows),
        "outer_height": heights[0],
        "inner_height": heights[-1],
        "highest_point": max(heights),
        "lowest_point": min(heights),
        "height_change": max(heights) - min(heights),
        "relative_change": 100.0 * (max(heights) - min(heights)) / span,
        "largest_lever": max(rates),
    }
    if v["load_mass"] is not None:
        result["luffing_moment"] = v["load_mass"] * GRAVITY * max(rates)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Double-lever jib: path of the head in luffing",
        version="1.0.0",
        summary="Height and radius of the jib head of a level-luffing crane with boom, rocking jib and tie bar over its luffing range, the change of height, and the moment about the boom foot from the load.",
        keywords=(
            "level luffing crane four bar linkage",
            "double lever jib path",
            "portal crane jib head trajectory",
            "四连杆 组合臂架 变幅轨迹",
            "象鼻梁 水平变幅 落差",
            "门座起重机 变幅 未平衡力矩",
        ),
        inputs=(
            positive("boom_length", "Length of the boom from its foot to the joint with the jib.", "m", "L"),
            positive("front_length", "Length of the jib from this joint to its head.", "m", "f"),
            positive("rear_length", "Length from this joint back to the tie bar.", "m", "r"),
            Param(
                "jib_angle",
                "Angle between front and rear arm of the jib, on the upper side.",
                unit="deg",
                symbol="γ",
                default=180.0,
                default_reason="straight jib",
                hard_min=90.0,
                hard_max=270.0,
            ),
            positive("tie_length", "Length of the tie bar.", "m", "l"),
            Param("tie_back", "Fixed end of the tie bar behind the boom foot.", unit="m", symbol="x_C"),
            Param("tie_height", "Its height above the boom foot.", unit="m", symbol="y_C"),
            Param(
                "lowest_angle",
                "Boom angle at the largest radius.",
                unit="deg",
                symbol="θ_1",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "highest_angle",
                "Boom angle at the smallest radius.",
                unit="deg",
                symbol="θ_2",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive("load_mass", "Mass of the load, for the moment.", "t", "m_Q", required=False),
        ),
        outputs=(
            Output("largest_radius", "Largest radius of the head from the boom foot.", "m", "R_max"),
            Output("smallest_radius", "Smallest radius.", "m", "R_min"),
            Output("outer_height", "Height of the head at the lowest boom angle.", "m", "H_1"),
            Output("inner_height", "Height at the highest boom angle.", "m", "H_2"),
            Output("highest_point", "Largest height on the way.", "m", "H_max"),
            Output("lowest_point", "Smallest height on the way.", "m", "H_min"),
            Output("height_change", "Change of height.", "m", "ΔH"),
            Output("relative_change", "Change of height over the luffing range.", "percent", "p"),
            Output("largest_lever", "Largest height gained per radian of boom rotation.", "m", "a_max"),
            Output("luffing_moment", "Largest moment of the load about the boom foot.", "kN*m", "M_L"),
        ),
        formulas=(
            "A = L·(cos θ, sin θ), C = (−x_C, y_C)",
            "B: |B − A| = r, |B − C| = l, above the line from C to A",
            "P = A + f·(cos δ, sin δ), δ = angle(B − A) − γ",
            "R = P_x, H = P_y, ΔH = H_max − H_min, p = ΔH/(R_max − R_min)",
            "a = |dH/dθ|, M_L = m_Q·g·a_max",
        ),
        assumptions=(
            "The members are stiff, and the hoist rope runs along the tie bar or the boom so that luffing alone does not lift the hook.",
            "The path is found at 361 boom angles between both ends.",
        ),
        limitations=(
            "Own weight of boom and jib and their counterweight are left out of the moment.",
            "A rope that runs another way changes the height of the hook. Add its change of length.",
            "The forces in the members are another calculation.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4015", "mechanical/K-6102", "mechanical/K-4001", "mechanical/K-4202"),
        formula=_formula,
    )
)
