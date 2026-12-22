"""mechanical/F-2007 — pressure at the inlet of a hydraulic pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._lines import (
    FITTINGS,
    IOWA_BLASIUS,
    KINEMATIC_VISCOSITY,
    LINE_BORE,
    LINE_FLOW,
    NPTEL_LINES,
    PURDUE_LOSSES,
    line_length,
    line_loss,
)
from ._oil import ATMOSPHERE, DENSITY

CALC_ID = "mechanical/F-2007"
GRAVITY = 9.80665


def _formula(v, ctx):
    loss = line_loss(v, ctx)
    static = v["density"] * GRAVITY * v["oil_level"] / 1e5
    drop = loss["friction"] + loss["fittings"]
    inlet = v["tank_pressure"] + static - drop - loss["dynamic"]
    absolute = inlet + v["atmospheric_pressure"]
    if absolute <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the suction line would need more than a full vacuum; this flow cannot reach the pump. No "
            "result is returned.",
            hint="Use a larger or shorter suction line, warmer oil or a higher tank.",
        )
    out = {
        "inlet_pressure": inlet,
        "absolute_inlet_pressure": absolute,
        "line_pressure_drop": drop,
        "static_pressure": static,
        "velocity": loss["velocity"],
        "velocity_pressure": loss["dynamic"],
        "reynolds_number": loss["reynolds_number"],
    }
    if v["lowest_inlet_pressure"] is not None:
        out["margin"] = inlet - v["lowest_inlet_pressure"]
        if out["margin"] < 0.0:
            ctx.warn(
                "inlet_pressure_too_low",
                f"The pump gets {inlet:.3f} bar, below the {v['lowest_inlet_pressure']:g} bar it needs; it can "
                "cavitate.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic pump inlet pressure (suction line check)",
        version="1.0.0",
        summary=(
            "Gauge and absolute pressure at the inlet of a hydraulic pump from the oil level, the losses of the "
            "suction line and the velocity, compared with the lowest inlet pressure the maker allows. It shows "
            "whether a cold start or a long suction line makes the pump cavitate."
        ),
        keywords=(
            "pump inlet pressure",
            "suction line",
            "inlet vacuum",
            "suction head",
            "flooded suction",
            "cold start",
            "泵吸入口压力",
            "吸油管",
            "吸油真空度",
            "吸空",
            "气蚀",
            "安装高度",
        ),
        inputs=(
            LINE_FLOW,
            LINE_BORE,
            line_length("Length of the suction line."),
            KINEMATIC_VISCOSITY,
            DENSITY,
            FITTINGS,
            Param(
                "oil_level",
                "Height of the oil surface above the pump inlet; negative when the pump sits above the oil.",
                unit="m",
                symbol="h",
                soft_min=-3.0,
                soft_max=20.0,
                range_reason="hydraulic pumps sit close to their tank; check the sign and the unit",
            ),
            Param(
                "tank_pressure",
                "Gauge pressure of the air in the tank; 0 for a vented tank.",
                unit="bar",
                symbol="p_t",
                required=False,
                default=0.0,
                default_reason="vented tank",
                hard_min=-1.0,
            ),
            Param(
                "lowest_inlet_pressure",
                "Lowest gauge pressure the maker allows at the inlet, negative for a vacuum.",
                unit="bar",
                symbol="p_min",
                required=False,
                hard_min=-1.0,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("inlet_pressure", "Gauge pressure at the pump inlet; negative is a vacuum.", "bar", "p_s"),
            Output("absolute_inlet_pressure", "Absolute pressure at the pump inlet.", "bar", "p_abs"),
            Output("margin", "Pressure above the lowest allowed one.", "bar", "Δp_m"),
            Output("line_pressure_drop", "Loss of the suction line with fittings.", "bar", "Δp"),
            Output("static_pressure", "Pressure from the oil level.", "bar", "p_h"),
            Output("velocity", "Mean velocity in the line.", "m/s", "v"),
            Output("velocity_pressure", "Pressure turned into velocity.", "bar", "p_v", True),
            Output("reynolds_number", "Reynolds number.", "1", "Re", True),
        ),
        formulas=(
            "v = 4·Q/(π·d²), Re = v·d/ν",
            "λ = 64/Re for Re ≤ 2300, 0.316/Re^0.25 above",
            "Δp = (λ·L/d + ΣK)·ρ·v²/2",
            "p_s = p_t + ρ·g·h − Δp − ρ·v²/2",
            "p_abs = p_s + p_atm",
            "Δp_m = p_s − p_min",
        ),
        assumptions=(
            "Steady flow in a smooth round line; the oil in the tank is at rest.",
            "g is 9.80665 m/s².",
        ),
        limitations=(
            "The pulsation of the pump and the acceleration of the oil at start-up lower the pressure further.",
            "A clogged suction strainer adds to the loss; put it into ΣK or lower the tank pressure by its drop.",
        ),
        sources=(MECHANICS, PURDUE_LOSSES, IOWA_BLASIUS, NPTEL_LINES),
        related=("mechanical/F-5002", "mechanical/F-1103", "mechanical/P-337"),
        formula=_formula,
    )
)
