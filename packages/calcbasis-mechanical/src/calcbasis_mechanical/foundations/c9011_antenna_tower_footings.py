"""mechanical/C-9011 — Leg footings of radar, microwave and TV towers (IS 11233)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is11233, not_negative, positive, statics, zero
from .c2211_footing_uplift_is4091 import _frustum as frustum

CALC_ID = "mechanical/C-9011"
SCOPE = "Follows IS 11233:1985. The loads come from the analysis of the tower, without load factors."
LIMITS = {"radar": (12.0, 6.0), "microwave": (16.0, 12.0), "tv": (50.0, 20.0)}  # mm, 3.3.1
CONE = {"cohesive": 30.0, "sand": 20.0}


def _formula(v, ctx):
    side, count = v["leg_spacing"], int(v["legs"])
    arm = side * (math.sqrt(2.0) if count == 4 else math.sqrt(3.0) / 2.0)
    share, change = v["load"] / count, v["moment"] / arm
    push, pull, shear = share + change, change - share, v["horizontal_load"] / count
    b, depth, gamma = v["pad_side"], v["depth"], v["unit_weight"]
    if v["pad_height"] > depth * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pad sticks out of the ground.",
            hint="depth counts from the ground to the underside of the pad.",
        )
    slope = math.tan(math.radians(CONE[v["soil"]]))
    cone, column = frustum(b, b, depth, slope), b * b * depth
    if v["concrete_volume"] >= column:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the footing is larger than the ground above its base.",
            hint="concrete_volume is the part of one footing below the ground.",
        )
    held = v["footing_weight"] + gamma * (cone - v["concrete_volume"])
    above = v["footing_weight"] + gamma * (column - v["concrete_volume"])
    need = 1.25 if v["undercut"] == "yes" else 2.0
    result = {
        "compression": push,
        "uplift": max(pull, 0.0),
        "shear": shear,
        "needed_uplift_safety": need,
        "uplift_resistance": held,
    }
    uses = [0.0]
    if pull > 0.0:
        result["uplift_safety"] = held / pull
        uses.append(100.0 * need * pull / held)
        if held < need * pull * (1.0 - 1e-9):
            ctx.warn("uplift_too_high", f"The safety against uplift is {held / pull:.4g}, below {need:g}.")
    side_push = 0.0
    if v["friction_angle"] > 0.0:
        passive = math.tan(math.pi / 4.0 + math.radians(v["friction_angle"]) / 2.0) ** 2
        side_push = 0.5 * passive * gamma * b * (depth**2 - (depth - v["pad_height"]) ** 2)
    if shear > 0.0:
        grips = [side_push + v["base_friction"] * max(down, 0.0) for down in (push + above, above - max(pull, 0.0))]
        result["sliding_safety"] = min(grips) / shear
        uses.append(200.0 * shear / min(grips) if min(grips) > 0.0 else 1e6)
        if min(grips) < 2.0 * shear * (1.0 - 1e-9):
            ctx.warn("slides", f"The safety against sliding is {min(grips) / shear:.4g}, below 2.")
    down, bend = push + above, shear * depth
    mean = down / b**2
    edge = mean + 6.0 * bend / b**3
    result |= {"mean_pressure": mean, "edge_pressure": edge, "eccentricity": bend / down}
    if bend / down > b / 6.0 * (1.0 + 1e-9):
        ctx.warn(
            "edge_lifts",
            "One edge of the pressed footing lifts off. The standard allows no tension below shallow footings (5.1.1.13).",
        )
    pressing = 100.0 * max(mean, edge / 1.25) / v["safe_pressure"]
    uses.append(pressing)
    if pressing > 100.0 * (1.0 + 1e-9):
        ctx.warn("pressure_too_high", f"The soil pressure uses {pressing:.4g} % of the safe values.")
    total, uneven = LIMITS[v["tower"]]
    for name, limit, text in (
        ("settlement", total, "settlement"),
        ("settlement_difference", uneven, "difference in settlement"),
    ):
        if v[name] is not None:
            uses.append(100.0 * v[name] / limit)
            if v[name] > limit * (1.0 + 1e-9):
                ctx.warn(name + "_too_large", f"The {text} is {v[name]:.4g} mm, above {limit:g} mm.")
    return {"utilization": max(uses), **result, "settlement_limit": total, "difference_limit": uneven}


register(
    Calculation(
        id=CALC_ID,
        name="Leg footings of radar, microwave and TV towers (IS 11233)",
        version="1.0.0",
        summary="Loads on the legs of a tower with three or four legs and the checks of a pad footing below each leg for uplift, sliding and soil pressure, with the settlement limits for the kind of antenna, to IS 11233:1985.",
        keywords=(
            "塔腿下面的基础",
            "电视塔塔腿基础",
            "footing below the legs of a TV mast",
            "tower foundation",
            "radar tower",
            "microwave tower",
            "TV tower",
            "antenna tower",
            "telecom tower",
            "leg footing",
            "uplift",
            "earth cone",
            "sliding",
            "settlement limit",
            "铁塔基础",
            "微波塔",
            "电视塔基础",
            "雷达塔",
            "通信塔基础",
            "塔腿",
            "抗拔",
            "沉降限值",
            "IS 11233",
        ),
        inputs=(
            Param(
                "tower",
                "radar for radar antennas, microwave for towers with dishes, tv for TV towers and towers with yagi antennas.",
                kind="choice",
                choices=("radar", "microwave", "tv"),
            ),
            Param(
                "legs",
                "Number of legs, at the corners of a square or of a triangle with equal sides.",
                kind="choice",
                choices=("3", "4"),
                default="4",
                default_reason="most lattice towers have four legs",
            ),
            positive("leg_spacing", "Distance between two neighbouring legs at the base.", "m", "a"),
            positive("load", "Weight of the tower with its antennas.", "kN", "V"),
            not_negative("moment", "Moment at the base of the tower from wind or earthquake.", "kN*m", "M"),
            not_negative("horizontal_load", "Horizontal load at the base of the tower.", "kN", "H"),
            positive("pad_side", "Side of the square pad below a leg.", "m", "B"),
            positive("pad_height", "Height of the edge of the pad.", "m", "t"),
            positive("depth", "Depth of the underside of the pad below the ground.", "m", "D"),
            positive("concrete_volume", "Volume of the concrete of one footing below the ground.", "m**3", "V_c"),
            positive("footing_weight", "Weight of one footing.", "kN", "W_c"),
            positive(
                "unit_weight",
                "Unit weight of the soil above the pad. Below water take the submerged weight.",
                "kN/m**3",
                "γ",
            ),
            Param(
                "soil",
                "cohesive for firm clay (cone of 30°), sand for sand and gravel (20°).",
                kind="choice",
                choices=("cohesive", "sand"),
            ),
            Param(
                "undercut",
                "Is the pad cast into undisturbed soil below an undercut?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the larger safety factor",
            ),
            not_negative("base_friction", "Friction factor between the base and the soil.", "1", "μ"),
            zero(
                "friction_angle",
                "Angle of friction of the soil in front of the pad, for its passive pressure.",
                "deg",
                "φ",
                "no help from the soil in front of the pad",
                hard_max=45.0,
            ),
            positive("safe_pressure", "Safe bearing capacity of the soil at the base (gross).", "kPa", "q_s"),
            positive("settlement", "Calculated settlement.", "mm", "s", False),
            positive(
                "settlement_difference", "Calculated difference in settlement between two legs.", "mm", "Δs", False
            ),
        ),
        outputs=(
            Output("utilization", "Largest use of all checks.", "percent", "η"),
            Output("compression", "Largest load on a leg, down.", "kN", "P_c"),
            Output("uplift", "Largest uplift of a leg.", "kN", "P_t"),
            Output("shear", "Horizontal load of a leg.", "kN", "H_1"),
            Output("uplift_safety", "Safety against uplift.", "1", "F_t"),
            Output("needed_uplift_safety", "Safety factor that the standard wants.", "1", "F_req"),
            Output("uplift_resistance", "Weight of footing and earth cone.", "kN", "R_t"),
            Output(
                "sliding_safety", "Safety against sliding, smaller value of the pressed and the pulled leg.", "1", "F_s"
            ),
            Output("mean_pressure", "Mean pressure below the pressed footing.", "kPa", "q_m"),
            Output("edge_pressure", "Pressure at its edge.", "kPa", "q_e"),
            Output("eccentricity", "Eccentricity of the load at the base.", "m", "e"),
            Output("settlement_limit", "Allowed settlement.", "mm", "s_a"),
            Output("difference_limit", "Allowed difference in settlement.", "mm", "Δs_a"),
        ),
        formulas=(
            "P_c = V/n + M/a_M, P_t = M/a_M − V/n",
            "a_M = √2·a (4 legs, wind along the diagonal), a_M = √3/2·a (3 legs)",
            "R_t = W_c + γ·(V_e − V_c) ≥ F_req·P_t, F_req = 2 or 1.25 with undercut",
            "V_e = D·(B² + 2·B·D·tan α + 4/3·(D·tan α)²), α = 30° or 20°",
            "F_s = (E_p + μ·N)/H_1 ≥ 2, E_p = 0.5·K_p·γ·B·(D² − (D − t)²)",
            "q_m = (P_c + W)/B² ≤ q_s, q_e = q_m + 6·H_1·D/B³ ≤ 1.25·q_s",
        ),
        assumptions=(
            "Each leg takes the same part of the horizontal load.",
            "The horizontal load acts at the ground, so its arm to the base is D.",
            "For sliding and pressure only the soil straight above the pad counts.",
        ),
        limitations=(
            SCOPE,
            "The standard gives 50 mm for total settlement of towers with yagi antennas; it is used here for TV towers too, as the text seems to mean.",
            "No increase of the safe pressure for wind or earthquake (5.5.3).",
            "The standard wants beams between single footings (5.1.1.14); C-9002 gives their forces.",
            "For piles and rock anchors the standard asks for a factor of 3 against pulling out.",
        ),
        sources=(
            is11233(
                "3.3.1, 5.1.1, 5.4.1 and 5.5.3", "Settlement limits, earth cone, safety factors and edge pressure."
            ),
            statics,
        ),
        related=(
            "mechanical/C-2211",
            "mechanical/C-9002",
            "mechanical/C-9004",
        ),
        formula=_formula,
    )
)
