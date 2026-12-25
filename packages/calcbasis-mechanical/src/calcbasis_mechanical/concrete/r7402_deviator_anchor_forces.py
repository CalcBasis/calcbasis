"""mechanical/R-7402 — Forces on the deviators and anchor blocks of external tendons (JGJ 92, JGJ 369)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    SCOPE,
    STEEL,
    statics,
)
from ._prestress import (
    jgj92,
    jgj369,
)

CALC_ID = "mechanical/R-7402"


def _formula(v, ctx):
    if v["control_stress"] > v["tendon_strength"] * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stress at the jack must be below the strength of the tendon.",
            hint="Both are in MPa.",
        )
    jack, full = v["control_stress"] * v["tendon_area"], v["tendon_strength"] * v["tendon_area"]
    left, right = math.radians(v["angle_in"]), math.radians(v["angle_out"])
    if left + right <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the tendon has no bend here.", hint="Enter the slope on at least one side."
        )
    turn = 2.0 * math.sin((left + right) / 2.0)
    upward = full * (math.sin(left) + math.sin(right))
    result = {
        "bend_angle": math.degrees(left + right),
        "deviator_strength_force": turn * full / 1000.0,
        "deviator_service_force": turn * jack / 1000.0,
        "across_force": upward / 1000.0,
        "along_force": full * abs(math.cos(left) - math.cos(right)) / 1000.0,
        "anchor_stressing_force": 1.2 * jack / 1000.0,
        "anchor_force": max(1.2 * jack, full) / 1000.0,
        "holding_bars": upward / STEEL[v["steel"]][1],
    }
    if v["saddle_radius"] is not None:
        line = full / (v["saddle_radius"] * 1000.0)
        result["line_pressure"] = line
        result["bent_length"] = (left + right) * v["saddle_radius"] * 1000.0
        if v["saddle_width"] is not None:
            result["bearing_stress"] = line / v["saddle_width"]
    elif v["saddle_width"] is not None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: saddle_width needs saddle_radius.", hint="The pressure depends on both."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Forces on the deviators and anchor blocks of external tendons (JGJ 92, JGJ 369)",
        version="1.0.0",
        summary="Design forces of an external tendon on a deviator and on its anchor block, the pressure under the bent tendon and the bars that hold a pulled deviator.",
        keywords=(
            "external tendon",
            "deviator",
            "saddle",
            "anchor block",
            "deviation force",
            "local pressure",
            "blister",
            "JGJ 369",
            "JGJ 92",
            "体外预应力",
            "转向块",
            "锚固块",
            "转向力",
            "局部受压",
        ),
        inputs=(
            positive(
                "tendon_area", "Area of the tendons that pass this deviator or end in this block.", "mm**2", "A_p"
            ),
            positive("tendon_strength", "Characteristic strength of the tendon, such as 1860 MPa.", "MPa", "f_ptk"),
            Param(
                "control_stress",
                "Largest stress at the jack, σ_con (mechanical/R-7001).",
                unit="MPa",
                symbol="σ_con",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle_in",
                "Slope of the tendon against the axis of the beam on one side of the deviator.",
                unit="deg",
                symbol="θ_1",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "angle_out",
                "Slope on the other side, positive if the tendon also rises away from the deviator.",
                unit="deg",
                symbol="θ_2",
                default=0.0,
                default_reason="level on the other side",
                hard_min=0.0,
                hard_max=45.0,
            ),
            positive("saddle_radius", "Radius of the bent tendon in the deviator.", "m", "R", False),
            positive(
                "saddle_width", "Width of the contact of the tendon or its tube with the deviator.", "mm", "b_s", False
            ),
            BARS,
        ),
        outputs=(
            Output("bend_angle", "Angle between the two parts of the tendon.", "deg", "θ"),
            Output(
                "deviator_strength_force",
                "Force on the deviator for its strength, with the tendon at f_ptk.",
                "kN",
                "F_u",
            ),
            Output(
                "deviator_service_force", "Force on the deviator in use, with the largest jacking force.", "kN", "F_k"
            ),
            Output("across_force", "Part of F_u across the beam.", "kN", "F_v"),
            Output("along_force", "Part of F_u along the beam.", "kN", "F_h"),
            Output("anchor_stressing_force", "Pressure under the anchor while stressing.", "kN", "F_1"),
            Output("anchor_force", "Design pressure under the anchor.", "kN", "F_l"),
            Output(
                "holding_bars", "Bars that hold F_v if the tendon pulls the deviator off the beam.", "mm**2", "A_sh"
            ),
            Output("line_pressure", "Pressure of the tendon on each millimetre of its bend.", "N/mm", "p_l"),
            Output("bent_length", "Length of the bend.", "mm", "l_b"),
            Output("bearing_stress", "Pressure under the tendon.", "MPa", "σ_b"),
        ),
        formulas=(
            "θ = θ_1 + θ_2",
            "F_u = 2·f_ptk·A_p·sin(θ/2)",
            "F_k = 2·σ_con·A_p·sin(θ/2)",
            "F_v = f_ptk·A_p·(sin θ_1 + sin θ_2), F_h = f_ptk·A_p·|cos θ_1 − cos θ_2|",
            "F_1 = 1.2·σ_con·A_p",
            "F_l = max(1.2·σ_con·A_p, f_ptk·A_p)",
            "A_sh = F_v/f_y",
            "p_l = f_ptk·A_p/R, l_b = θ·R, σ_b = p_l/b_s",
        ),
        assumptions=(
            "The tendon has the same force on both sides of the deviator. Friction only lowers the force on one side.",
            "The tendon is at its characteristic strength for all checks of strength, as JGJ 369, 9.4.6 says.",
        ),
        limitations=(
            SCOPE,
            "Check the concrete at the deviator and the block for punching and for local pressure with these forces (JGJ 92, 5.4.5).",
            "Take the lowest radius of the bend from the standard or the maker of the tendon.",
            "The deviator also needs bars for the moment from its height and against splitting. Use a strut and tie model.",
            "The bars for F_v are only the direct pull, without the moment of a deviator that hangs on one side.",
        ),
        sources=(
            jgj369("9.4.6 and 9.4.7", "Forces for deviators and anchor blocks."),
            jgj92("5.1.18 and 5.4.5", "Force for the local pressure."),
            statics,
        ),
        related=(
            "mechanical/R-7401",
            "mechanical/R-7405",
            "mechanical/R-7001",
        ),
        formula=_formula,
    )
)
