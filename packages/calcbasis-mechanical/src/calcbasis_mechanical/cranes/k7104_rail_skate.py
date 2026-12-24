"""mechanical/K-7104 — rail skate that a wheel rolls onto in the wind."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7104"


def _formula(v, ctx):
    radius, sheet, stop = v["wheel_radius"], v["tongue_thickness"], v["stop_height"]
    if stop >= radius or sheet >= stop:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stop must be higher than the tongue and lower than the wheel centre.",
            hint="Check tongue_thickness, stop_height and wheel_radius. All are in mm.",
        )

    def climb(step):
        return math.sqrt(2.0 * radius * step - step**2) / (radius - step)

    load, number, wind = v["wheel_load"], v["skates"], v["wind_force"]
    slide = v["friction"] * load
    over = climb(stop - sheet) * load
    hold = min(slide, over)
    others = v["other_force"]
    out = {
        "mount_force": climb(sheet) * load,
        "slide_force": slide,
        "climb_force": over,
        "skate_force": hold,
        "total_force": number * hold + others,
        "safety": (number * hold + others) / wind,
        "needed_skates": max(v["safety_target"] * wind - others, 0.0) / hold,
        "needed_friction": max(v["safety_target"] * wind - others, 0.0) / (number * load),
        "stop_needed": radius * (1.0 - 1.0 / math.sqrt(1.0 + v["friction"] ** 2)) + sheet,
    }
    if out["safety"] < v["safety_target"] * (1.0 - 1e-9):
        ctx.warn("not_held", "The skates do not hold the crane with the wanted safety. Add skates or clamps.")
    if over < slide:
        ctx.warn("climbs", "The wheel climbs over the stop before the skate slides. Use a higher stop.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rail skates against the wind",
        version="1.0.0",
        summary="Holding force of rail skates below the wheels of a travelling crane from friction and wheel load, the force that lifts a wheel over the stop, and the number of skates for a wind force.",
        keywords=(
            "rail skate crane wind",
            "wheel chock wedge crane rail",
            "anti-skid shoe gantry crane",
            "storm wedge crane wheel",
            "铁鞋 防风 起重机",
            "楔块 防风 车轮 摩擦力",
            "起重机 铁鞋 数量 计算",
        ),
        inputs=(
            positive("wind_force", "Wind force along the rails.", "kN", "W"),
            positive("wheel_load", "Smallest load of a wheel with a skate, in the wind.", "kN", "P"),
            positive("skates", "Number of skates on the side toward which the crane moves.", "1", "n", whole=True),
            positive(
                "friction",
                "Friction between skate and rail.",
                "1",
                "μ",
                default=0.15,
                default_reason="example for steel on steel with some grease or water",
                hard_max=0.6,
            ),
            positive("wheel_radius", "Radius of the wheel.", "mm", "r"),
            positive("tongue_thickness", "Thickness of the tongue below the wheel.", "mm", "t"),
            positive("stop_height", "Height of the stop above the rail, where the wheel touches it.", "mm", "h_s"),
            optional_zero(
                "other_force",
                "Other forces that hold the crane, such as brakes or clamps.",
                "kN",
                "F_o",
                "skates alone",
            ),
            positive(
                "safety_target",
                "Safety that you want.",
                "1",
                "ν_0",
                default=1.2,
                default_reason="example, enter the value of your code",
            ),
        ),
        outputs=(
            Output("safety", "Holding force over wind force.", "1", "ν"),
            Output("total_force", "Force that holds the crane.", "kN", "F_t"),
            Output("skate_force", "Force that one skate holds.", "kN", "F_1"),
            Output("slide_force", "Force at which a loaded skate slides.", "kN", "F_μ"),
            Output("climb_force", "Force at which the wheel climbs over the stop.", "kN", "F_h"),
            Output("mount_force", "Force that rolls one wheel onto the tongue.", "kN", "F_m"),
            Output("needed_skates", "Skates needed for the wanted safety. Round up.", "1", "n_0"),
            Output("needed_friction", "Friction needed with these skates.", "1", "μ_0"),
            Output("stop_needed", "Height of a stop that the wheel cannot climb.", "mm", "h_0"),
        ),
        formulas=(
            "F_m = P·√(2·r·t − t²)/(r − t)",
            "F_μ = μ·P, u = h_s − t, F_h = P·√(2·r·u − u²)/(r − u)",
            "F_1 = min(F_μ, F_h), F_t = n·F_1 + F_o, ν = F_t/W",
            "n_0 = (ν_0·W − F_o)/F_1, μ_0 = (ν_0·W − F_o)/(n·P)",
            "h_0 = r·(1 − 1/√(1 + μ²)) + t",
        ),
        assumptions=(
            "The wheel stands on the tongue with its whole load and pushes against the stop.",
            "The wheel turns freely. Friction between wheel and stop would make the climb harder and is left out.",
        ),
        limitations=(
            "Ice, grease and rust change friction a lot. Test the skates on your rail.",
            "Drive the wheels onto the tongues when you park. The wind alone is often too weak to push them up.",
            "Skates hold only in one direction. Put them on both sides.",
            "Wind lifts the crane on one side. Use the load of the relieved wheels.",
            "A moving crane hits the skate with a blow, which this page does not cover.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-7101",
            "mechanical/K-7103",
            "mechanical/K-7105",
            "mechanical/K-7106",
        ),
        formula=_formula,
    )
)
