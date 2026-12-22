"""mechanical/M-6302 — dimensions of a chain wheel for roller chain."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import ISO_606, positive, whole

CALC_ID = "mechanical/M-6302"


def _formula(v, ctx):
    pitch, roller = v["pitch"], v["roller_diameter"]
    teeth = whole(CALC_ID, v["teeth"], "the number of teeth", 5)
    if roller >= pitch:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the roller diameter ({roller:g} mm) is not smaller than the pitch ({pitch:g} mm).",
            hint="Take pitch p and roller diameter d_1 from the data of the chain, in millimetres.",
        )
    if not 9 <= teeth <= 150:
        ctx.warn(
            "teeth_outside_table",
            f"{teeth} teeth lie outside the 9 to 150 teeth for which ISO 606:1982 lists pitch diameters.",
        )
    circle = pitch / math.sin(math.pi / teeth)
    pin = v["pin_diameter"] if v["pin_diameter"] is not None else roller
    over = circle if teeth % 2 == 0 else circle * math.cos(math.pi / (2.0 * teeth))
    return {
        "pitch_diameter": circle,
        "root_diameter": circle - roller,
        "tip_diameter_max": circle + 1.25 * pitch - roller,
        "tip_diameter_min": circle + pitch * (1.0 - 1.6 / teeth) - roller,
        "measurement_over_pins": over + pin,
        "seating_radius_min": 0.505 * roller,
        "seating_radius_max": 0.505 * roller + 0.069 * roller ** (1.0 / 3.0),
        "flank_radius_minimum_form": 0.12 * roller * (teeth + 2),
        "flank_radius_maximum_form": 0.008 * roller * (teeth**2 + 180),
        "seating_angle_max": 140.0 - 90.0 / teeth,
        "seating_angle_min": 120.0 - 90.0 / teeth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Roller chain sprocket dimensions (ISO 606)",
        version="1.0.0",
        summary=(
            "Dimensions of a chain wheel for roller chain from pitch, roller diameter and number of teeth: pitch, root and "
            "tip diameter, measurement over pins and the limits of the tooth gap form."
        ),
        keywords=(
            "sprocket geometry",
            "sprocket pitch diameter",
            "chain wheel",
            "roller chain",
            "tip diameter",
            "root diameter",
            "measurement over pins",
            "tooth gap",
            "ISO 606",
            "链轮",
            "分度圆直径",
            "齿顶圆",
            "齿根圆",
            "滚子链",
            "量柱测量距",
            "齿槽形状",
        ),
        inputs=(
            positive("pitch", "Pitch of the chain.", "mm", "p"),
            positive("teeth", "Number of teeth.", None, "z"),
            positive("roller_diameter", "Largest roller diameter of the chain.", "mm", "d_r"),
            Param(
                "pin_diameter",
                "Diameter of the measuring pins. Left out, it equals the roller diameter as in the standard.",
                unit="mm",
                symbol="d_R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pitch_diameter", "Pitch circle diameter.", "mm", "d"),
            Output("root_diameter", "Root diameter, upper limit.", "mm", "d_f"),
            Output("tip_diameter_max", "Largest tip diameter.", "mm", "d_a,max"),
            Output("tip_diameter_min", "Smallest tip diameter.", "mm", "d_a,min"),
            Output("measurement_over_pins", "Measurement over pins, upper limit.", "mm", "M_R"),
            Output("seating_radius_min", "Smallest roller seating radius.", "mm", "r_i,min"),
            Output("seating_radius_max", "Largest roller seating radius.", "mm", "r_i,max"),
            Output("flank_radius_minimum_form", "Tooth flank radius of the minimum gap form.", "mm", "r_e,max"),
            Output("flank_radius_maximum_form", "Tooth flank radius of the maximum gap form.", "mm", "r_e,min"),
            Output("seating_angle_max", "Largest roller seating angle.", "deg", "α_max"),
            Output("seating_angle_min", "Smallest roller seating angle.", "deg", "α_min"),
        ),
        formulas=(
            "d = p/sin(180°/z), d_f = d − d_r",
            "d_a,max = d + 1.25·p − d_r",
            "d_a,min = d + p·(1 − 1.6/z) − d_r",
            "M_R = d + d_R (z even)",
            "M_R = d·cos(90°/z) + d_R (z odd)",
            "r_i,min = 0.505·d_r, r_i,max = 0.505·d_r + 0.069·∛d_r (mm)",
            "r_e,max = 0.12·d_r·(z + 2), r_e,min = 0.008·d_r·(z² + 180)",
            "α_max = 140° − 90°/z, α_min = 120° − 90°/z",
        ),
        assumptions=(
            "The rollers sit on the pitch circle with the chain pitch as chord.",
            "Dimensions of the tooth gap are the limits between which the real form has to lie. The minimum form goes with "
            "r_i,min, α_max and the flank radius r_e,max, the maximum form with r_i,max, α_min and r_e,min.",
        ),
        limitations=(
            "The formulas are those of ISO 606:1982; compare with the edition in force.",
            "Tolerances, tooth width and rim profile are not included.",
            "The tip diameter may be limited further by the cutter.",
        ),
        sources=(ISO_606,),
        related=("mechanical/M-6303", "mechanical/M-6306", "mechanical/M-6307"),
        formula=_formula,
    )
)
