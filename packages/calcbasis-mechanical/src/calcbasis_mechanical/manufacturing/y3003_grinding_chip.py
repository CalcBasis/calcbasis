"""mechanical/Y-3003 — grinding: undeformed chip thickness and contact length."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_GRIND, SHAW_MALKIN, scope_error

CALC_ID = "mechanical/Y-3003"


def _formula(v, ctx):
    depth, d = v["depth_of_cut"], v["equivalent_diameter"]
    if depth > d / 10.0:
        raise scope_error(CALC_ID, "the depth is more than a tenth of the wheel diameter.", "Check the depth of cut.")
    wheel, work = 1000.0 * v["wheel_speed"], 1000.0 / 60.0 * v["work_speed"]
    contact = math.sqrt(depth * d)
    ribbon = depth * work / wheel
    chip = math.sqrt(4.0 * ribbon / (v["grain_density"] * v["shape_ratio"] * contact))
    if chip > depth:
        ctx.warn(
            "chip_thicker_than_cut", "The chip comes out thicker than the depth of cut: too few grains are assumed."
        )
    return {
        "chip_thickness": 1000.0 * chip,
        "contact_length": contact,
        "equivalent_thickness": 1000.0 * ribbon,
        "chip_slenderness": contact / chip,
        "chips_per_width": v["grain_density"] * wheel,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Grinding: undeformed chip thickness and contact length",
        version="1.0.0",
        summary="Largest thickness of the chip of a single grain, contact length, equivalent chip thickness and grains per second, from speeds, depth of cut, wheel diameter and grain density.",
        keywords=(
            "undeformed chip thickness",
            "grinding chip",
            "contact length",
            "equivalent chip thickness",
            "未变形切屑厚度",
            "磨粒",
            "接触弧长",
            "当量磨削厚度",
        ),
        inputs=(
            Param(
                "wheel_speed",
                "Speed at the circumference of the wheel.",
                unit="m/s",
                symbol="v_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_speed", "Speed of the work.", unit="m/min", symbol="v_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "depth_of_cut",
                "Depth of cut of the wheel.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "equivalent_diameter",
                "Equivalent wheel diameter; the wheel diameter itself in surface grinding.",
                unit="mm",
                symbol="d_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "grain_density",
                "Cutting grains per area of the wheel surface.",
                unit="1/mm**2",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shape_ratio",
                "Width over thickness of the section of a chip.",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("chip_thickness", "Largest undeformed chip thickness.", "µm", "h_m"),
            Output("contact_length", "Length of the arc of contact.", "mm", "l_c"),
            Output(
                "equivalent_thickness",
                "Equivalent chip thickness: all chips as one ribbon at wheel speed.",
                "µm",
                "h_eq",
            ),
            Output("chip_slenderness", "Contact length over the chip thickness.", "1", "λ"),
            Output("chips_per_width", "Chips per second and mm of width.", "1/s/mm", "n_c"),
        ),
        formulas=(
            "l_c = √(a_e·d_e)",
            "h_m = √(4·v_w·a_e/(C·r·v_s·l_c))",
            "h_eq = a_e·v_w/v_s",
            "λ = l_c/h_m, n_c = C·v_s",
        ),
        assumptions=(
            "All grains stand at the same height and share the work evenly.",
            "The section of the chip is a triangle whose thickness grows evenly along the contact and whose width is the ratio times the thickness.",
        ),
        limitations=(
            "Grain density and shape ratio must be measured or assumed; the result is good for comparing settings, not as an exact size.",
            "Flattening of the wheel under load makes the real contact longer.",
        ),
        sources=(
            SHAW_MALKIN,
            NPTEL_GRIND,
        ),
        related=(
            "mechanical/Y-3005",
            "mechanical/Y-3007",
            "mechanical/Y-3001",
        ),
        formula=_formula,
    )
)
