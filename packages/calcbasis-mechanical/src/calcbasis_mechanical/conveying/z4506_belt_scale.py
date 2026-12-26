"""mechanical/Z-4506 — belt scale: load on the weigh span and errors from alignment and test time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WEIGH_SPAN, G

CALC_ID = "mechanical/Z-4506"


def _formula(v, ctx):
    line = v["mass_flow"] / 3.6 / v["speed"]
    span = v["weigh_idlers"] * v["idler_spacing"] / 1000.0
    slope = math.radians(v["slope"])
    load = line * span * G * math.cos(slope)
    per_mm = 2000.0 * v["belt_tension"] / v["idler_spacing"]  # N per mm out of line
    lift = 100.0 * per_mm * v["misalignment"] / load
    off = math.radians(v["slope_error"])
    tilt = 100.0 * abs(math.cos(off) - 1.0 + math.tan(slope) * math.sin(off))
    out = {
        "weigh_length": span,
        "material_load": load,
        "line_load": line,
        "alignment_force": per_mm * v["misalignment"],
        "alignment_error": lift,
        "slope_effect": tilt,
        "total_error": math.hypot(lift, v["speed_error"], tilt),
    }
    if v["allowed_error"] is not None:
        out["allowed_misalignment"] = v["allowed_error"] / 100.0 * load / per_mm
        if out["total_error"] > v["allowed_error"] * (1.0 + 1e-9):
            ctx.warn("error_too_large", "The errors together are above the allowed one.")
        if v["count_step"] is not None:
            mass = v["count_step"] / v["allowed_error"]  # step over a tenth of the error, kg to t
            minutes = 60.0 * mass / v["mass_flow"]
            if v["belt_length"] is not None:
                minutes = max(minutes, v["belt_length"] / v["speed"] / 60.0)
            out["test_time"] = minutes
            out["test_mass"] = v["mass_flow"] * minutes / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt scale: load on the weigh span and errors from alignment and test time",
        version="1.0.0",
        summary="Load on the weigh span of a belt scale, the error when its idlers stand out of line under belt tension, errors of speed and slope, and the least time and tonnes of a test for a given resolution.",
        keywords=(
            "belt scale",
            "belt weigher",
            "weigh span",
            "idler alignment",
            "belt tension error",
            "totalizer",
            "皮带秤",
            "称量段",
            "托辊不齐度",
            "称量误差",
            "累计量",
            "检定",
        ),
        inputs=(
            Param("mass_flow", "Flow of material.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "weigh_idlers",
                "Number of idler sets on the scale.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                hard_max=20.0,
            ),
            Param(
                "idler_spacing", "Spacing of the idlers.", unit="mm", symbol="a", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "slope",
                "Slope of the conveyor at the scale.",
                unit="deg",
                symbol="δ",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "belt_tension",
                "Belt tension at the scale.",
                unit="kN",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "misalignment",
                "Height by which the weighed idlers stand out of the line of the fixed ones.",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
            ),
            Param(
                "speed_error",
                "Relative error of the measured speed, in percent.",
                symbol="e_v",
                required=False,
                default=0.0,
                default_reason="speed taken as exact",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "slope_error",
                "Error of the slope that was set in the scale.",
                unit="deg",
                symbol="e_δ",
                required=False,
                default=0.0,
                default_reason="slope taken as exact",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "count_step",
                "Smallest step of the total shown.",
                unit="kg",
                symbol="d_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_error",
                "Allowed error of a test, in percent.",
                symbol="e_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "belt_length",
                "Length of the endless belt.",
                unit="m",
                symbol="L_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("weigh_length", "Length of belt that the scale weighs.", "m", "L_w"),
            Output("material_load", "Force of the material on the scale, square to the belt.", "N", "F_m"),
            Output("line_load", "Material per length.", "kg/m", "q_G"),
            Output(
                "alignment_force", "Force of the belt tension on the scale from the idlers out of line.", "N", "F_e"
            ),
            Output("alignment_error", "This force over the material load, in percent.", "1", "e_h"),
            Output("slope_effect", "Error from the slope that was set, in percent.", "1", "e_s"),
            Output("total_error", "Root of the sum of the squares of all three errors, in percent.", "1", "e_g"),
            Output("allowed_misalignment", "Height error that alone uses up the allowed error.", "mm", "d_max"),
            Output(
                "test_mass",
                "Least tonnes for a test, so that one step stays below a tenth of the allowed error.",
                "t",
                "M_t",
            ),
            Output("test_time", "Time for the test, at least one round of the belt.", "min", "t_t"),
        ),
        formulas=(
            "q_G = Q/(3.6·v), L_w = n·a/1000, F_m = q_G·L_w·g·cos δ",
            "F_e = 2000·T·d_h/a, e_h = 100·F_e/F_m",
            "e_s = 100·(cos(δ − e_δ)/cos δ − 1), e_g = √(e_h² + e_v² + e_s²)",
            "M_t = d_t/e_zul, t_t = max(60·M_t/Q, L_B/(60·v))",
        ),
        assumptions=(
            "All weighed idlers stand out of line by the same height, and the fixed ones next to them are in line.",
            "The scale was set to zero with an empty belt at another tension, so the whole force counts as an error.",
        ),
        limitations=(
            "Belt stiffness across and along adds to the force: thick belts err more than this shows.",
            "A steady force from the tension is taken out by setting the scale to zero. What remains comes from changes of the tension.",
            "Accuracy classes for trade are set by law and need an approved scale.",
        ),
        sources=(WEIGH_SPAN,),
        related=(
            "mechanical/Z-1101",
            "mechanical/Z-2101",
            "mechanical/Z-3001",
        ),
        formula=_formula,
    )
)
