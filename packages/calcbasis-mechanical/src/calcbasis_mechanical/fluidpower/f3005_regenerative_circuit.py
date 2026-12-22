"""mechanical/F-3005 — speed and force of a cylinder in a regenerative (differential) connection."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    BORE,
    CFI_FORMULAS,
    MECHANICS,
    NPTEL_REGENERATIVE,
    ROD,
    ROD_FITS,
    areas,
    efficiency,
    pressure,
)

CALC_ID = "mechanical/F-3005"


def _formula(v, ctx):
    a1, a2, ar = areas(v["bore_diameter"], v["rod_diameter"])
    p, loss, eta = v["working_pressure"], v["loop_pressure_loss"], v["cylinder_efficiency"]
    force = (p * ar - loss * a2) / 100.0
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure loss from the rod side to the piston side ({loss:g} bar) uses up the whole force "
            f"at {p:g} bar; the cylinder does not extend. No result is returned.",
            hint="Use a larger regeneration valve and line, or a larger rod.",
        )
    q = v["flow"]
    speed = q / (6.0 * ar)
    return {
        "regenerative_speed": speed,
        "regenerative_force": force * eta,
        "normal_speed": q / (6.0 * a1),
        "normal_force": p * a1 / 100.0 * eta,
        "retract_speed": q / (6.0 * a2),
        "cap_end_flow": q * a1 / ar,
        "rod_end_flow": q * a2 / ar,
        "rod_end_pressure": p + loss,
        "speed_gain": a1 / ar,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Regenerative (differential) cylinder circuit: speed and force",
        version="1.0.0",
        summary=(
            "Extending speed Q/A_r and force p·A_r of a single-rod cylinder whose rod side is connected back to the "
            "piston side, so that the returning oil joins the pump flow. Compared with normal extension the speed "
            "rises, and the force falls, by A_1/A_r. Also the flows in the loop, which size the valve and the "
            "lines, and the force lost to the pressure drop in the loop."
        ),
        keywords=(
            "regenerative circuit",
            "regeneration",
            "differential circuit",
            "differential connection",
            "rapid advance",
            "fast approach",
            "cylinder speed",
            "差动连接",
            "差动回路",
            "快进",
            "液压缸",
        ),
        inputs=(
            BORE,
            ROD,
            Param("flow", "Pump flow.", unit="L/min", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            pressure("working_pressure", "Gauge pressure on the piston side.", "p"),
            pressure(
                "loop_pressure_loss",
                "Pressure loss from the rod side through the valve and lines to the piston side.",
                "Δp_L",
                default=0.0,
                default_reason="loss-free loop; at the loop flow a real valve has a loss, take it from its curve",
            ),
            efficiency(
                "cylinder_efficiency",
                "Hydromechanical efficiency of the cylinder.",
                "η",
                default=1.0,
                default_reason="theoretical force without friction",
            ),
        ),
        outputs=(
            Output("regenerative_speed", "Extending speed in the regenerative connection.", "m/s", "v_d"),
            Output("regenerative_force", "Pushing force in the regenerative connection.", "kN", "F_d"),
            Output("normal_speed", "Extending speed in the normal connection.", "m/s", "v_1"),
            Output("normal_force", "Pushing force in the normal connection.", "kN", "F_1"),
            Output("retract_speed", "Retracting speed.", "m/s", "v_2"),
            Output("cap_end_flow", "Flow into the piston side.", "L/min", "Q_c"),
            Output("rod_end_flow", "Flow from the rod side round the loop.", "L/min", "Q_a"),
            Output("rod_end_pressure", "Pressure on the rod side.", "bar", "p_a"),
            Output("speed_gain", "Regenerative over normal extending speed, A_1/A_r.", "1", "k"),
        ),
        formulas=(
            "v_d = Q/A_r",
            "F_d = (p·A_r − Δp_L·A_2)·η",
            "v_1 = Q/A_1, F_1 = p·A_1·η, v_2 = Q/A_2",
            "Q_c = Q·A_1/A_r, Q_a = Q·A_2/A_r",
            "p_a = p + Δp_L",
            "k = A_1/A_r",
        ),
        assumptions=("Incompressible oil, constant speed, and the whole return flow led to the piston side.",),
        limitations=(
            "The rod side stands at a higher pressure than the piston side; compare it with the rating of the seals.",
            "Buckling of the rod is not checked.",
        ),
        checks=(ROD_FITS,),
        sources=(NPTEL_REGENERATIVE, MECHANICS, CFI_FORMULAS),
        related=("mechanical/F-3002", "mechanical/F-3003", "mechanical/F-3004"),
        formula=_formula,
    )
)
