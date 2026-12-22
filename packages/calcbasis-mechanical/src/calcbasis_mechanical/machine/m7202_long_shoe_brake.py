"""mechanical/M-7202 — drum brake with long hinged shoes, inside or outside the drum."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._brake import ALLOWABLE, FRICTION, pressure_check
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7202"

SHOE = Source(
    title="Pressure and moments of a hinged brake shoe",
    license_status="own_derivation",
    note="A stiff shoe that turns about its pivot moves towards the drum in proportion to sin θ, with θ measured from the "
    "line between drum centre and pivot. The pressure follows the same law, p = p_max·sin θ/sin θ_a. The moments of "
    "pressure and friction about the pivot are integrals over the lining.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "actuating_force", "required_torque")
    friction, r, a = v["friction_coefficient"], v["drum_diameter"] / 2.0, v["pivot_distance"]
    start, end = math.radians(v["lining_start"]), math.radians(v["lining_end"])
    if start >= end:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lining ends at {v['lining_end']:g}° before it starts at {v['lining_start']:g}°.",
            hint="Measure both angles from the line between drum centre and pivot; the end is the larger one.",
        )
    top = min(max(math.pi / 2.0, start), end)
    scale = v["lining_width"] * r / math.sin(top)
    along = math.cos(start) - math.cos(end)
    normal = scale * a * ((end - start) / 2.0 - (math.sin(2.0 * end) - math.sin(2.0 * start)) / 4.0)
    drag = scale * friction * (r * along - a / 2.0 * (math.sin(end) ** 2 - math.sin(start) ** 2))
    grip = scale * friction * r * along
    # inside the drum friction towards the pivot presses the shoe on, outside it lifts it off
    helps = 1.0 if (v["drum_motion"] == "to_pivot") == (v["shoe_position"] == "inside") else -1.0
    moments = [normal - helps * drag]
    if v["second_shoe"] != "none":
        moments.append(normal - (helps if v["second_shoe"] == "same" else -helps) * drag)
    if min(moments) <= 1e-9 * normal:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the brake grabs. On one shoe the moment of friction ({abs(drag) / scale:.4g}·p·w·r) is not smaller "
            f"than that of the pressure ({normal / scale:.4g}·p·w·r).",
            hint="Use a smaller friction coefficient, a pivot farther out or a lining that starts later.",
        )
    arm = v["force_arm"]
    if given == "actuating_force":
        force = v["actuating_force"]
    else:
        force = v["required_torque"] * 1000.0 / (grip * arm * sum(1.0 / m for m in moments))
    peaks = [force * arm / m for m in moments]
    torques = [grip * p / 1000.0 for p in peaks]
    result = {
        "brake_torque": sum(torques),
        "force_on_shoe": force,
        "first_shoe_torque": torques[0],
        "first_shoe_pressure": peaks[0],
        "largest_pressure": max(peaks),
        "pressure_angle": math.degrees(top),
        "self_help": normal / moments[0],
    }
    if drag:
        result["grabbing_friction"] = friction * normal / abs(drag)
    if len(peaks) == 2:
        result["second_shoe_torque"], result["second_shoe_pressure"] = torques[1], peaks[1]
    if min(moments) < 0.3 * normal:
        ctx.warn(
            "near_grabbing",
            "On one shoe friction supplies more than 70 % of the pressure. A small rise of the friction coefficient makes the "
            "brake grab.",
        )
    if v["lining_end"] - v["lining_start"] > 130.0:
        ctx.warn("long_lining", "The lining covers more than 130°. Its ends hardly work but hold back the heat.")
    pressure_check(ctx, max(peaks), v["allowable_pressure"], result)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Drum brake with long hinged shoes",
        version="1.0.0",
        summary=(
            "Torque, actuating force and lining pressure of a drum brake with one or two long hinged shoes, inside or outside "
            "the drum."
        ),
        keywords=(
            "drum brake",
            "long shoe brake",
            "leading and trailing shoe",
            "internal expanding brake",
            "external contracting brake",
            "鼓式制动器",
            "长蹄制动器",
            "内张蹄式制动器",
            "领蹄",
            "从蹄",
        ),
        inputs=(
            positive("drum_diameter", "Diameter of the drum where the lining rubs.", "mm", "D"),
            positive("lining_width", "Width of the lining.", "mm", "w"),
            positive("pivot_distance", "Distance from the drum centre to the pivot of the shoe.", "mm", "a"),
            Param(
                "lining_start",
                "Angle from the line drum centre to pivot to the start of the lining.",
                unit="deg",
                symbol="θ_1",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param(
                "lining_end",
                "Angle from the same line to the end of the lining.",
                unit="deg",
                symbol="θ_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            positive("force_arm", "Distance from the pivot to the line of the actuating force.", "mm", "c"),
            FRICTION,
            Param(
                "shoe_position",
                "Shoe inside the drum, pressed outwards, or outside it, pressed inwards.",
                kind="choice",
                choices=("inside", "outside"),
                default="inside",
                default_reason="usual drum brake",
            ),
            Param(
                "drum_motion",
                "Way the drum surface runs along the first shoe: to_pivot or from_pivot.",
                kind="choice",
                choices=("to_pivot", "from_pivot"),
                default="to_pivot",
                default_reason="leading shoe of a drum brake",
            ),
            Param(
                "second_shoe",
                "Second equal shoe with the same force. opposite: the drum runs along it the other way, as with two shoes on "
                "neighbouring pivots. same: both shoes work alike.",
                kind="choice",
                choices=("none", "opposite", "same"),
                default="none",
                default_reason="one shoe",
            ),
            positive(
                "actuating_force",
                "Force on the end of each shoe. Give this or required_torque.",
                "N",
                "F",
                required=False,
            ),
            positive("required_torque", "Brake torque of all shoes that is needed.", "N*m", "T", required=False),
            ALLOWABLE,
        ),
        outputs=(
            Output("brake_torque", "Brake torque of all shoes.", "N*m", "T"),
            Output("force_on_shoe", "Force on the end of each shoe.", "N", "F"),
            Output("largest_pressure", "Largest pressure on the linings.", "MPa", "p_max"),
            Output("pressure_utilization", "Largest pressure over the allowable one.", "percent", "U"),
            Output("first_shoe_torque", "Torque of the first shoe.", "N*m", "T_1"),
            Output("second_shoe_torque", "Torque of the second shoe.", "N*m", "T_2"),
            Output("first_shoe_pressure", "Largest pressure on the first shoe.", "MPa", "p_1"),
            Output("second_shoe_pressure", "Largest pressure on the second shoe.", "MPa", "p_2"),
            Output("pressure_angle", "Angle at which the pressure is largest.", "deg", "θ_a"),
            Output("self_help", "Pressure of the first shoe compared with that without friction.", "1", "k_s"),
            Output("grabbing_friction", "Friction coefficient at which a shoe grabs.", "1", "μ_g"),
        ),
        formulas=(
            "p = p_max·sin θ/sin θ_a, θ_a = 90° or the end of the lining nearest to it, r = D/2",
            "A = (θ_2 − θ_1)/2 − (sin 2θ_2 − sin 2θ_1)/4",
            "B = r·(cos θ_1 − cos θ_2) − a/2·(sin² θ_2 − sin² θ_1)",
            "F·c = p_1·w·r·(a·A ∓ μ·B)/sin θ_a, minus if friction presses the shoe on",
            "T_1 = μ·p_1·w·r²·(cos θ_1 − cos θ_2)/sin θ_a, T = T_1 + T_2",
            "k_s = a·A/(a·A ∓ μ·B), μ_g = a·A/|B|",
        ),
        assumptions=(
            "Stiff shoes and drum, a lining that is worn in, and the same friction coefficient at every pressure.",
        ),
        limitations=(
            "Shoes that slide on a guide instead of turning about a pivot have another pressure law.",
            "Heat lowers the friction coefficient; check a low and a high value.",
        ),
        sources=(SHOE,),
        related=("mechanical/M-7201", "mechanical/M-7203", "mechanical/M-7206"),
        formula=_formula,
    )
)
