"""mechanical/M-7203 — band brake, simple and differential."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._brake import ALLOWABLE, FRICTION, pressure_check
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7203"

BAND = Source(
    title="Euler: rope friction on a drum, with the balance of the brake lever",
    license_status="public_domain",
    note="A slipping band has the tension ratio e^(μ·β). The pressure on the drum is the tension over half the drum diameter "
    "and the band width. The lever is in balance about its pivot.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "lever_force", "required_torque")
    ratio = math.exp(v["friction_coefficient"] * math.radians(v["wrap_angle"]))
    radius, length = v["drum_diameter"] / 2.0, v["lever_length"]
    slack, tight = v["slack_arm"], v["tight_arm"]
    # moment per slack tension; the tight side helps when its arm is positive
    net, back = slack - ratio * tight, ratio * slack - tight
    if net <= 1e-12 * (slack + ratio * abs(tight)):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the brake grabs. The tight side pulls the lever on by itself ({ratio:.4g}·{tight:g} mm against "
            f"{slack:g} mm).",
            hint="Make slack_arm larger than e^(μ·β) times tight_arm, or use the mechanism as a backstop.",
        )
    if given == "lever_force":
        force = v["lever_force"]
        low = force * length / net
    else:
        low = v["required_torque"] * 1000.0 / (radius * (ratio - 1.0))
        force = low * net / length
    high = low * ratio
    result = {
        "brake_torque": (high - low) * radius / 1000.0,
        "force_on_lever": force,
        "tight_side_tension": high,
        "slack_side_tension": low,
        "tension_ratio": ratio,
    }
    if back > 1e-12 * (ratio * slack + abs(tight)):
        result["reverse_torque"] = force * length / back * (ratio - 1.0) * radius / 1000.0
    else:
        ctx.warn("grabs_in_reverse", "In the other direction of rotation this brake grabs.")
    if tight > 0.0:
        result["grabbing_friction"] = math.log(slack / tight) / math.radians(v["wrap_angle"])
        if net < 0.3 * slack:
            ctx.warn(
                "near_grabbing",
                f"The brake is close to grabbing. It does so at a friction coefficient of {result['grabbing_friction']:.3g}.",
            )
    angle = math.radians(v["wrap_angle"])
    result["shaft_force"] = math.sqrt(high**2 + low**2 - 2.0 * high * low * math.cos(angle))
    if v["band_width"] is not None:
        result["largest_pressure"] = high / (radius * v["band_width"])
        pressure_check(ctx, result["largest_pressure"], v["allowable_pressure"], result)
        if v["band_thickness"] is not None:
            result["band_stress"] = high / (v["band_width"] * v["band_thickness"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Band brake, simple and differential",
        version="1.0.0",
        summary=(
            "Brake torque, lever force, band tensions and pressure of a band brake in both directions of rotation, with the "
            "condition for grabbing."
        ),
        keywords=(
            "band brake",
            "differential band brake",
            "backstop",
            "self-locking brake",
            "带式制动器",
            "差动带式制动器",
            "带式制动",
            "自锁条件",
        ),
        inputs=(
            positive("drum_diameter", "Diameter of the drum.", "mm", "D"),
            positive("wrap_angle", "Angle over which the band touches the drum.", "deg", "β"),
            FRICTION,
            positive("lever_length", "Distance from the pivot to the line of the lever force.", "mm", "l"),
            positive("slack_arm", "Distance from the pivot to the slack end of the band.", "mm", "a_2"),
            Param(
                "tight_arm",
                "Distance from the pivot to the tight end. Zero: end fixed at the pivot, simple brake. Positive: its pull helps "
                "to apply the brake. Negative: it works against the lever force.",
                unit="mm",
                symbol="a_1",
                default=0.0,
                default_reason="simple band brake",
            ),
            positive("lever_force", "Force on the lever. Give this or required_torque.", "N", "F", required=False),
            positive("required_torque", "Brake torque that is needed.", "N*m", "T", required=False),
            positive("band_width", "Width of the lining.", "mm", "w", required=False),
            positive("band_thickness", "Thickness of the steel band.", "mm", "t", required=False),
            ALLOWABLE,
        ),
        outputs=(
            Output("brake_torque", "Brake torque.", "N*m", "T"),
            Output("force_on_lever", "Force on the lever.", "N", "F"),
            Output("reverse_torque", "Brake torque with the same force in the other direction.", "N*m", "T_r"),
            Output("tight_side_tension", "Tension of the tight end.", "N", "F_1"),
            Output("slack_side_tension", "Tension of the slack end.", "N", "F_2"),
            Output("tension_ratio", "Ratio of the two tensions.", "1", "m"),
            Output("largest_pressure", "Largest pressure, at the tight end.", "MPa", "p_max"),
            Output("pressure_utilization", "Largest pressure over the allowable one.", "percent", "U"),
            Output("band_stress", "Tension in the steel band without holes.", "MPa", "σ"),
            Output("shaft_force", "Force on the drum shaft.", "N", "F_A"),
            Output("grabbing_friction", "Friction coefficient at which the brake grabs.", "1", "μ_g"),
        ),
        formulas=(
            "m = F_1/F_2 = e^(μ·β), T = (F_1 − F_2)·D/2",
            "F·l = F_2·a_2 − F_1·a_1 = F_2·(a_2 − m·a_1)",
            "T_r = F·l·(m − 1)·D/(2·(m·a_2 − a_1))",
            "p_max = 2·F_1/(D·w), σ = F_1/(w·t)",
            "F_A = √(F_1² + F_2² − 2·F_1·F_2·cos β), μ_g = ln(a_2/a_1)/β",
        ),
        assumptions=("Thin flexible band, slipping over the whole arc, with both ends pulling square to their arms.",),
        limitations=(
            "Centrifugal force of the drum and the weight of band and lever are left out.",
            "Rivet holes and bending over the drum raise the stress in the band.",
        ),
        sources=(BAND,),
        related=("mechanical/M-7201", "mechanical/M-7202", "mechanical/M-7206"),
        formula=_formula,
    )
)
