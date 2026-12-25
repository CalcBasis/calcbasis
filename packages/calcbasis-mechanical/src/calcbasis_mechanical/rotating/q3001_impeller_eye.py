"""mechanical/Q-3001 — impeller eye: best diameter and inlet velocity triangle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import IMPELLER_EYE, G, scope_error

CALC_ID = "mechanical/Q-3001"


def _formula(v, ctx):
    flow = v["flow"] / 3600.0
    turns = v["speed"] / 60.0
    hub = v["hub_diameter"] / 1000.0
    part, blade = v["velocity_coefficient"], v["blade_coefficient"]
    if (part is None) != (blade is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the NPSH needs velocity_coefficient and blade_coefficient.", hint="Give both."
        )
    weight = 1.0 if part is None else (part + blade) / blade
    best = math.sqrt(hub**2 + (2.0 * weight * (4.0 * flow / (math.pi**2 * turns)) ** 2) ** (1.0 / 3.0))
    used = best if v["eye_diameter"] is None else v["eye_diameter"] / 1000.0
    if used <= hub:
        raise CalcError("invalid_value", f"{CALC_ID}: the eye is not larger than the hub.", hint="Check eye_diameter.")
    axial = 4.0 * flow / (math.pi * (used**2 - hub**2))
    speed = math.pi * used * turns
    if axial > 100.0 or speed > 700.0:
        raise scope_error(CALC_ID, "the velocities are far above those of a pump.", "Check flow, speed and diameters.")
    angle = math.degrees(math.atan2(axial, speed))
    out = {
        "best_diameter": 1000.0 * best,
        "used_diameter": 1000.0 * used,
        "axial_velocity": axial,
        "blade_speed": speed,
        "relative_velocity": math.hypot(axial, speed),
        "flow_angle": angle,
        "blade_angle": angle + v["incidence"],
        "flow_coefficient": axial / speed,
    }
    if part is not None:
        out["npsh"] = (part * axial**2 + blade * (axial**2 + speed**2)) / (2.0 * G)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Impeller eye: best diameter and inlet velocity triangle",
        version="1.0.0",
        summary="Eye diameter of a pump impeller with the least relative velocity or the least NPSH, and the axial velocity, the blade speed, the flow angle, the blade angle and the NPSH at this or a chosen diameter.",
        keywords=(
            "impeller eye",
            "inlet diameter",
            "inlet velocity triangle",
            "relative velocity",
            "incidence",
            "NPSH required",
            "叶轮进口直径",
            "进口速度三角形",
            "相对速度",
            "冲角",
            "必需汽蚀余量",
        ),
        inputs=(
            Param(
                "flow",
                "Flow through one eye, with the leakage of the wear ring.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hub_diameter",
                "Diameter of the hub or shaft in the eye.",
                unit="mm",
                symbol="d_h",
                required=False,
                default=0.0,
                default_reason="overhung impeller",
                hard_min=0.0,
            ),
            Param(
                "velocity_coefficient",
                "Part of the axial velocity head in the NPSH. Give it with blade_coefficient.",
                symbol="λ_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "blade_coefficient",
                "Part of the relative velocity head in the NPSH, from tests of like impellers.",
                symbol="λ_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param(
                "eye_diameter",
                "Eye diameter that is chosen or present.",
                unit="mm",
                symbol="D_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "incidence",
                "Blade angle less flow angle.",
                unit="deg",
                symbol="i",
                required=False,
                default=0.0,
                default_reason="blade along the flow",
                hard_min=-10.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("best_diameter", "Best eye diameter.", "mm", "D_o"),
            Output("used_diameter", "Eye diameter of the velocities below.", "mm", "D"),
            Output("axial_velocity", "Axial velocity in the eye.", "m/s", "c_m"),
            Output("blade_speed", "Blade speed at the tip of the eye.", "m/s", "u_1"),
            Output("relative_velocity", "Relative velocity there.", "m/s", "w_1"),
            Output("flow_angle", "Angle of the relative flow, from the tangential direction.", "deg", "β_f"),
            Output("blade_angle", "Blade angle at the tip of the eye.", "deg", "β_1"),
            Output("flow_coefficient", "Axial velocity over blade speed.", "1", "φ"),
            Output("npsh", "NPSH that the inlet needs.", "m", "NPSH"),
        ),
        formulas=(
            "c_m = 4·Q/[π·(D² − d_h²)], u_1 = π·D·n, w_1 = √(c_m² + u_1²)",
            "NPSH = (λ_c·c_m² + λ_w·w_1²)/(2·g)",
            "D_o² = d_h² + {2·[(λ_c + λ_w)/λ_w]·[4·Q/(π²·n)]²}^(1/3)",
            "β_f = atan(c_m/u_1), β_1 = β_f + i",
        ),
        assumptions=(
            "The liquid enters without swirl and with an even axial velocity.",
            "The leading edge meets the shroud at the eye diameter.",
            "The blockage of the blades at the inlet is left out.",
        ),
        limitations=(
            "The coefficients of the NPSH hold near the flow without shock and grow fast away from it.",
            "A large eye lowers the NPSH at the design flow but brings recirculation at part flow.",
            "Between shroud and hub the blade angle changes with the radius: repeat with the diameter there.",
        ),
        sources=(IMPELLER_EYE,),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-2108",
            "mechanical/Q-3003",
        ),
        formula=_formula,
    )
)
