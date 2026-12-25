"""mechanical/K-4205 — boom that springs back into its stops when the load is lost."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import DYNAMICS, optional_zero, positive

CALC_ID = "mechanical/K-4205"


def _formula(v, ctx):
    lost, hold = v["load_moment"], v["boom_moment"] - v["wind_moment"]
    spring = v["rope_stiffness"] * 1000.0 * v["rope_lever"] ** 2  # kN·m for each rad
    slack = (lost + hold) / spring
    gap, arm = math.radians(v["gap"]), v["stop_lever"]
    if slack <= 0.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the wind already pushes the boom back.", hint="Lower wind_moment.")

    def energy(turn):  # what is left for the motion, without the stop
        held = min(turn, slack)
        return lost * held - spring * held**2 / 2.0 - hold * (turn - held)

    if 2.0 * lost / spring <= slack:
        free = 2.0 * lost / spring
    else:
        free = slack + energy(slack) / hold if hold > 0.0 else math.inf
    out = {"slack_turn": math.degrees(slack)}
    if math.isfinite(free):
        out["free_turn"] = math.degrees(free)
    if free <= gap:
        return out | {"stop_energy": 0.0, "stop_force": 0.0, "stop_travel": 0.0, "largest_turn": math.degrees(free)}
    stiff = v["stop_stiffness"] * 1000.0  # kN/m

    def left(turn):
        path = arm * (turn - gap)
        return energy(turn) - v["stop_preload"] * path - stiff * path**2 / 2.0

    low, high = gap, gap + 0.01
    while left(high) > 0.0:
        high += high - gap
    for _ in range(200):
        mid = 0.5 * (low + high)
        if left(mid) > 0.0:
            low = mid
        else:
            high = mid
    path = arm * (high - gap)
    force = v["stop_preload"] + stiff * path
    out |= {
        "stop_energy": energy(gap),
        "stop_speed": math.degrees(math.sqrt(2.0 * energy(gap) / v["boom_inertia"])),
        "stop_force": force,
        "stop_travel": path * 1000.0,
        "largest_turn": math.degrees(high),
    }
    if v["permissible_force"] is not None:
        out["utilization"] = 100.0 * force / v["permissible_force"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The force on the stop is above the permissible force.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Boom stops when the load is lost",
        version="1.0.0",
        summary="Turn of a boom that springs back when the load is lost at once, from the energy in the luffing ropes, with the speed at the stops, the largest force and the travel of the stops.",
        keywords=(
            "boom backstop force load released",
            "boom kicks back when sling breaks",
            "boom stop buffer force crane",
            "boom recoil after sudden loss of load",
            "防臂架 后倾 装置 缓冲力",
            "臂架 突然 卸载 反弹",
            "防后倾 撑杆 受力",
            "吊物 脱落 臂架 后仰",
        ),
        inputs=(
            positive("load_moment", "Moment of the lost load about the boom foot.", "kN*m", "M_Q"),
            positive("boom_moment", "Moment of the boom weight about its foot.", "kN*m", "M_b"),
            optional_zero(
                "wind_moment",
                "Moment of the wind from the front, which pushes the boom back.",
                "kN*m",
                "M_w",
                "no wind",
            ),
            positive("boom_inertia", "Moment of inertia of the boom about its foot.", "t*m**2", "J"),
            positive(
                "rope_stiffness",
                "Pull of the luffing ropes for each millimetre of stretch, all parts together.",
                "kN/mm",
                "c",
            ),
            positive("rope_lever", "Distance of these ropes from the boom foot.", "m", "r_s"),
            optional_zero(
                "gap", "Angle between boom and stop before the load is lost.", "deg", "φ_g", "boom touches the stop"
            ),
            positive("stop_stiffness", "Stiffness of the stops, all together.", "kN/mm", "k"),
            optional_zero("stop_preload", "Force at which the stops begin to move.", "kN", "F_0", "plain spring"),
            positive("stop_lever", "Distance of the stop force from the boom foot.", "m", "r"),
            positive("permissible_force", "Permissible force of the stops.", "kN", "F_a", required=False),
        ),
        outputs=(
            Output("stop_force", "Largest force on the stops.", "kN", "F"),
            Output("utilization", "Force in percent of the permissible one.", "percent", "η"),
            Output("stop_travel", "Travel of the stops.", "mm", "y"),
            Output("largest_turn", "Largest turn of the boom.", "deg", "φ"),
            Output("stop_speed", "Speed of the boom when it meets the stops.", "deg/s", "ω"),
            Output("stop_energy", "Energy of the boom at that moment.", "kJ", "E_g"),
            Output("slack_turn", "Turn at which the luffing ropes go slack.", "deg", "φ_s"),
            Output("free_turn", "Turn of the boom without stops.", "deg", "φ_f"),
        ),
        formulas=(
            "K = c·r_s², M_h = M_b − M_w, φ_s = (M_Q + M_h)/K",
            "φ ≤ φ_s: E = M_Q·φ − K·φ²/2",
            "φ > φ_s: E = M_Q·φ_s − K·φ_s²/2 − M_h·(φ − φ_s)",
            "E(φ_f) = 0, ω = √(2·E_g/J), E_g = E(φ_g)",
            "E(φ) = F_0·y + k·y²/2, y = r·(φ − φ_g)",
            "F = F_0 + k·y, η = F/F_a",
        ),
        assumptions=(
            "The load is lost at once, for example when a sling breaks.",
            "The turn is small, so moments and levers stay the same.",
            "Ropes and stops act without damping. The boom itself is stiff.",
            "The luffing ropes only pull. After they go slack, only the weight of the boom slows it down.",
        ),
        limitations=(
            "At steep angles the weight moment of the boom falls quickly as it turns back. Use the value at the stop.",
            "The crane body and the hoist rope are left out. A hoist rope that whips back can add force.",
            "Also check that the crane does not fall over backward.",
            "A code can ask for more than this calculation, such as a stop that holds the boom in storm wind.",
        ),
        sources=(DYNAMICS,),
        related=(
            "mechanical/K-1208",
            "mechanical/K-4001",
            "mechanical/K-7012",
            "mechanical/K-1111",
        ),
        formula=_formula,
    )
)
