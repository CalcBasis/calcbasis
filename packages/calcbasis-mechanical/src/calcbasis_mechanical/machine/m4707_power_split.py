"""mechanical/M-4707 — planetary set with a second gear path: ratio, power split and circulating power."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import whole
from ._gear_train import RING, SUN, WILLIS
from ._strength import optional

CALC_ID = "mechanical/M-4707"
MEMBERS = ("sun", "ring", "carrier")


def _formula(v, ctx):
    sun, ring = (
        whole(CALC_ID, v[f"{name}_teeth"], f"the number of teeth of the {name}", 1) for name in ("sun", "ring")
    )
    if ring <= sun:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring gear has to have more teeth than the sun.",
            hint="Give both numbers as positive values.",
        )
    direct, output = v["direct_member"], v["output_member"]
    if direct == output:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: input and output are on the same member.",
            hint="direct_member and output_member have to differ; the second path drives the member that is left.",
        )
    branch = next(name for name in MEMBERS if name not in (direct, output))
    if v["branch_ratio"] == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: branch_ratio is zero.",
            hint="branch_ratio is input speed over speed of the third member; negative if it turns backwards.",
        )
    share = {"sun": sun / (sun + ring), "ring": ring / (sun + ring), "carrier": -1.0}  # torques, sum of share·speed = 0
    speed = {direct: 1.0, branch: 1.0 / v["branch_ratio"]}
    speed[output] = -(share[direct] + share[branch] * speed[branch]) / share[output]
    if abs(speed[output]) < 1e-9:
        raise CalcError(
            "no_solution",
            f"{CALC_ID}: the output stands still at this branch ratio.",
            hint="Change branch_ratio a little; near this point the ratio is very high and the losses are too.",
        )
    out_power = share[output] * speed[output]
    direct_share = -share[direct] / out_power  # power into the set through each path over the total power
    branch_share = -share[branch] * speed[branch] / out_power
    out = {
        "ratio": 1.0 / speed[output],
        "direct_share": 100.0 * direct_share,
        "branch_share": 100.0 * branch_share,
        "gearing_power": 100.0 * (abs(direct_share) + abs(branch_share) + 1.0) / 2.0,
        "zero_ratio": -share[branch] / share[direct],
    }
    if v["input_speed"] is not None:
        n = v["input_speed"]
        out.update({f"{name}_speed": n * speed[name] for name in MEMBERS})
        if v["input_power"] is not None:
            torque = v["input_power"] * 1e3 / (n * math.pi / 30.0)
            out["input_torque"] = torque
            out["output_torque"] = torque / speed[output]
            out["branch_torque"] = torque * branch_share / speed[branch]
            out["branch_power"] = v["input_power"] * branch_share
            out["direct_power"] = v["input_power"] * direct_share
    if min(direct_share, branch_share) < -1e-9:
        ctx.warn(
            "circulating_power",
            "Power runs round in the gears: one path carries more than the whole input and the other one brings the rest back. "
            "The losses are much higher than the ratio suggests.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power-split planetary gear: ratio and circulating power",
        version="1.0.0",
        summary="A planetary set whose input drives one member directly and a second member through another gear train: total ratio, the power in both "
        "paths, circulating power, and all speeds and torques.",
        keywords=(
            "power split",
            "differential planetary",
            "circulating power",
            "recirculating power",
            "split torque transmission",
            "closed differential",
            "差动轮系",
            "功率分流",
            "循环功率",
            "封闭差动",
            "封闭行星",
            "功率流",
        ),
        inputs=(
            SUN,
            RING,
            Param("direct_member", "Member that sits on the input shaft.", kind="choice", symbol="A", choices=MEMBERS),
            Param(
                "output_member",
                "Member that drives the output. The second path drives the member that is left.",
                kind="choice",
                symbol="B",
                choices=MEMBERS,
            ),
            Param(
                "branch_ratio",
                "Second path: input speed over speed of the member it drives. Negative if it turns backwards.",
                symbol="i_b",
            ),
            optional("input_speed", "Speed of the input shaft.", "rpm", "n_1"),
            optional("input_power", "Power of the input shaft.", "kW", "P_1"),
        ),
        outputs=(
            Output("ratio", "Input speed over output speed. Negative: the output turns backwards.", "1", "i"),
            Output(
                "direct_share", "Share of the power that enters the set through the direct member.", "percent", "ε_d"
            ),
            Output("branch_share", "Share of the power that goes through the second path.", "percent", "ε_b"),
            Output(
                "gearing_power", "Power that the planetary set has to handle over the input power.", "percent", "ε_g"
            ),
            Output("zero_ratio", "Branch ratio at which the output would stand still.", "1", "i_0b"),
            Output("sun_speed", "Speed of the sun.", "rpm", "n_s"),
            Output("ring_speed", "Speed of the ring gear.", "rpm", "n_r"),
            Output("carrier_speed", "Speed of the carrier.", "rpm", "n_c"),
            Output("input_torque", "Torque of the input shaft.", "N*m", "T_1"),
            Output("output_torque", "Torque of the output shaft.", "N*m", "T_2"),
            Output("branch_torque", "Torque with which the second path drives its member.", "N*m", "T_b"),
            Output("direct_power", "Power through the direct member.", "kW", "P_d"),
            Output("branch_power", "Power through the second path.", "kW", "P_b"),
        ),
        formulas=(
            "z_s·n_s + z_r·n_r = (z_s + z_r)·n_c",
            "torques on the set: T_s : T_r : T_c = z_s : z_r : −(z_s + z_r)",
            "n of the direct member = n_1, n of the third member = n_1/i_b, i = n_1/n_2",
            "ε = power into the set through a path over P_1, ε_d + ε_b = 1",
            "ε_g = (|ε_d| + |ε_b| + 1)/2",
            "T_2 = T_1·i, P_b = ε_b·P_1, P_d = ε_d·P_1",
        ),
        assumptions=(
            "Steady speeds and no losses.",
            "A plain planetary set: sun, ring gear and single planets on a carrier.",
        ),
        limitations=(
            "With circulating power the losses decide whether the drive works at all. Count the losses with the power of each path.",
            "Strength of the gears is not checked.",
        ),
        sources=(WILLIS,),
        related=("mechanical/M-4701", "mechanical/M-4703", "mechanical/M-4706"),
        formula=_formula,
    )
)
