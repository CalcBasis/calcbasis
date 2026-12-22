"""mechanical/M-4704 — efficiency of a planetary gear set from its rolling power."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._gear_train import SPEEDS, WILLIS, three_speeds

CALC_ID = "mechanical/M-4704"
MEMBERS = ("sun", "ring", "carrier")

ROLLING = Source(
    title="Losses of a planetary gear set by its rolling power",
    license_status="own_derivation",
    note="Teeth only lose power where they roll on each other, which is the motion relative to the carrier. The rolling power "
    "T_s·(ω_s − ω_c) enters at the sun or at the ring gear; the member it leaves gets η_0 times as much. So "
    "T_r = −i_0·T_s·η_0^w with w = +1 if it enters at the sun and w = −1 if it enters at the ring gear, and "
    "T_c = −(T_s + T_r). If no direction of the forces lets power out, the set locks itself.",
)


def _formula(v, ctx):
    if v["basic_ratio"] is not None:
        if v["sun_teeth"] is not None or v["ring_teeth"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: both basic_ratio and numbers of teeth are given.",
                hint="Give either sun_teeth and ring_teeth, or basic_ratio.",
            )
        ratio = v["basic_ratio"]
        if ratio in (0.0, 1.0):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a basic ratio of {ratio:g} is not a gear set.",
                hint="Give n_s/n_r at n_c = 0.",
            )
    elif v["sun_teeth"] is None or v["ring_teeth"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the basic ratio is not known.",
            hint="Give sun_teeth and ring_teeth, or basic_ratio for stepped planets.",
        )
    else:
        sun = whole(CALC_ID, v["sun_teeth"], "the number of teeth of the sun", 1)
        ratio = -whole(CALC_ID, v["ring_teeth"], "the number of teeth of the ring gear", 1) / sun
    speeds = three_speeds(CALC_ID, v, ratio)
    slip = speeds[0] - speeds[2]
    driver = MEMBERS.index(v["driver"])
    if speeds[driver] == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the driving member ({v['driver']}) stands still.",
            hint="Choose the member that takes in the power, or check the speeds.",
        )
    found = None
    for sign in (1.0, -1.0):
        power = sign * slip
        exponent = 0.0 if power == 0.0 else math.copysign(1.0, power)
        ring = -ratio * sign * v["basic_efficiency"] ** exponent
        torques = (sign, ring, -sign - ring)
        powers = [t * n for t, n in zip(torques, speeds, strict=True)]
        # the driver takes power in and at least one member gives power off; otherwise all of it is lost in the meshes
        if powers[driver] > 0.0 and min(powers) < -1e-12 * powers[driver]:
            found = torques, powers
            break
    if found is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with these losses the {v['driver']} cannot drive the set; it locks itself.",
            hint="Choose another driving member, or raise the efficiency of the meshes.",
        )
    torques, powers = found
    scale = sum(abs(p) for p in powers)
    entering = sum(p for p in powers if p > 1e-12 * scale)
    leaving = -sum(p for p in powers if p < -1e-12 * scale)
    result = {
        "efficiency": 100.0 * leaving / entering,
        "rolling_power_ratio": abs(torques[0] * slip) / entering,
        "ring_torque_ratio": torques[1] / torques[0],
        "carrier_torque_ratio": torques[2] / torques[0],
        "basic_ratio_result": ratio,
        "sun_speed_result": speeds[0],
        "ring_speed_result": speeds[1],
        "carrier_speed_result": speeds[2],
    }
    if v["input_power"] is not None:
        result["power_loss"] = v["input_power"] * (1.0 - leaving / entering)
    if result["efficiency"] < 50.0:
        ctx.warn(
            "low_efficiency",
            "The rolling power is much larger than the power passed through, so small changes of the mesh losses change the "
            "efficiency a lot, and the set may lock itself when driven backwards.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Efficiency of a planetary gear set",
        version="1.0.0",
        summary=(
            "Efficiency and power loss of a planetary gear set for any driving and held member, from the efficiency with the carrier "
            "at rest and the rolling power, with a check for self-locking."
        ),
        keywords=(
            "planetary gear efficiency",
            "epicyclic efficiency",
            "rolling power",
            "power loss planetary",
            "self-locking planetary gear",
            "recirculating power",
            "行星传动效率",
            "啮合功率法",
            "啮合功率",
            "转化机构效率",
        ),
        inputs=(
            positive("sun_teeth", "Number of teeth of the sun gear.", None, "z_s", required=False),
            positive("ring_teeth", "Number of teeth of the internal ring gear.", None, "z_r", required=False),
            Param(
                "basic_ratio",
                "Instead of the teeth: n_s/n_r with the carrier at rest, for example from mechanical/M-4701. Negative for a sun, "
                "planets and a ring gear; positive for sets with two suns or two ring gears.",
                unit="1",
                symbol="i_0",
                required=False,
                hard_min=-1000.0,
                hard_max=1000.0,
            ),
            *SPEEDS,
            Param(
                "driver",
                "Member that takes in the power.",
                kind="choice",
                choices=MEMBERS,
                default="sun",
                default_reason="reduction gear",
            ),
            Param(
                "basic_efficiency",
                "Efficiency with the carrier at rest: the product of the efficiencies of the sun mesh and the ring mesh.",
                unit="1",
                symbol="η_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("input_power", "Power that the set takes in, for the loss.", "kW", "P", required=False),
        ),
        outputs=(
            Output("efficiency", "Power leaving over power entering.", "percent", "η"),
            Output("power_loss", "Power lost in the meshes.", "kW", "P_v"),
            Output("rolling_power_ratio", "Rolling power over the power entering.", "1", "ψ"),
            Output("ring_torque_ratio", "Torque of the ring gear over that of the sun.", "1", "t_r"),
            Output("carrier_torque_ratio", "Torque of the carrier over that of the sun.", "1", "t_c"),
            Output("basic_ratio_result", "Basic ratio.", "1", "i_0"),
            Output("sun_speed_result", "Speed of the sun.", "rpm", "n_s"),
            Output("ring_speed_result", "Speed of the ring gear.", "rpm", "n_r"),
            Output("carrier_speed_result", "Speed of the carrier.", "rpm", "n_c"),
        ),
        formulas=(
            "n_s − n_c = i_0·(n_r − n_c), i_0 = −z_r/z_s",
            "t_r = T_r/T_s = −i_0·η_0^w, t_c = T_c/T_s = −1 − t_r",
            "w = +1 if T_s·(n_s − n_c) > 0, otherwise w = −1",
            "ψ = |T_s·(n_s − n_c)|/Σ(T·n > 0)",
            "η = −Σ(T·n < 0)/Σ(T·n > 0), P_v = P·(1 − η)",
        ),
        assumptions=(
            "The two mesh efficiencies are the same in both directions of the rolling power.",
            "The torques are external torques at constant speed.",
        ),
        limitations=(
            "Losses in bearings, seals and churned oil are not included; they often match the mesh losses.",
            "With three moving members the direction of power of the third one follows from the speeds given.",
        ),
        sources=(ROLLING, WILLIS),
        related=("mechanical/M-4701", "mechanical/M-4703"),
        formula=_formula,
    )
)
