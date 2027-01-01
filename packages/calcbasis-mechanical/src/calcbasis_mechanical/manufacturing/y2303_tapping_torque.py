"""mechanical/Y-2303 — torque and power of a cutting tap."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, THREAD_CUT, scope_error, specific_force, spindle_speed

CALC_ID = "mechanical/Y-2303"


def _formula(v, ctx):
    height = (v["diameter"] - v["hole_diameter"]) / 2.0
    if height <= 0.0:
        raise scope_error(CALC_ID, "the hole is as wide as the thread.", "Give the diameter of the tap drill.")
    foot = v["pitch"] / 8.0 + 2.0 * height * math.tan(math.radians(30.0))
    if foot > v["pitch"] * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the hole is too small for a 60° thread of this pitch.", "Check pitch and hole.")
    area = height * (v["pitch"] / 8.0 + foot) / 2.0
    thickness = v["pitch"] / v["flutes"] * math.sin(math.radians(v["chamfer_angle"]))
    pressure = specific_force(v["unit_cutting_force"], v["thickness_exponent"], thickness, 0.0, v["force_factor"])
    torque = pressure * area * (v["diameter"] + v["hole_diameter"]) / 4000.0
    out = {"torque": torque, "profile_area": area, "chip_thickness": thickness, "specific_force": pressure}
    if v["cutting_speed"] is not None:
        out["spindle_speed"] = spindle_speed(v["cutting_speed"], v["diameter"])
        out["power"] = torque * math.pi * out["spindle_speed"] / 30000.0
    if v["allowed_torque"] is not None:
        out["torque_use"] = 100.0 * torque / v["allowed_torque"]
        if torque > v["allowed_torque"]:
            ctx.warn("torque_exceeded", "The torque is above the value allowed for the tap.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torque and power of a cutting tap",
        version="1.0.0",
        summary="Torque, power and chip thickness of a cutting tap from the thread profile left by the tap drill, the chamfer of the tap and the specific cutting force, with the use of the allowed torque.",
        keywords=(
            "tapping torque",
            "tap power",
            "cutting tap",
            "tap breakage",
            "chamfer angle",
            "攻丝扭矩",
            "丝锥",
            "攻螺纹功率",
            "丝锥折断",
        ),
        inputs=(
            Param(
                "diameter",
                "Major diameter of the thread.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param("pitch", "Pitch.", unit="mm", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hole_diameter",
                "Diameter of the tap drill hole.",
                unit="mm",
                symbol="D_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("flutes", "Flutes of the tap.", symbol="z", hard_min=1.0, whole=True),
            Param(
                "chamfer_angle",
                "Chamfer angle of the tap to its axis.",
                unit="deg",
                symbol="κ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            KC1,
            MC,
            Param(
                "force_factor",
                "Factor for wear, friction on the flanks and jammed chips.",
                symbol="K",
                required=False,
                default=1.0,
                default_reason="sharp tap, free chips",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_speed",
                "Cutting speed.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_torque",
                "Torque allowed for the tap.",
                unit="N*m",
                symbol="M_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("torque", "Torque.", "N*m", "M"),
            Output("profile_area", "Section of the thread cut out per turn.", "mm**2", "A"),
            Output("chip_thickness", "Chip thickness per tooth on the chamfer.", "mm", "h"),
            Output("specific_force", "Specific cutting force at this thickness.", "MPa", "k_c"),
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("power", "Power.", "kW", "P_c"),
            Output("torque_use", "Torque over the torque allowed.", "percent", "u"),
        ),
        formulas=(
            "t = (D − D_h)/2",
            "A = t·(P/8 + t·tan 30°)",
            "h = P/z·sin κ",
            "k_c = K·k_c1·h^(−m_c)",
            "M = k_c·A·(D + D_h)/4",
        ),
        assumptions=(
            "60° thread with the flat of P/8 at the major diameter.",
            "All teeth of the chamfer cut at the same time, as in the middle of the hole.",
        ),
        limitations=(
            "Chips that jam in a blind hole can double the torque; use the factor.",
            "Turning the tap back needs torque too.",
        ),
        sources=(
            THREAD_CUT,
            ISCAR,
        ),
        related=(
            "mechanical/Y-2301",
            "mechanical/Y-2302",
            "mechanical/Y-1201",
        ),
        formula=_formula,
    )
)
