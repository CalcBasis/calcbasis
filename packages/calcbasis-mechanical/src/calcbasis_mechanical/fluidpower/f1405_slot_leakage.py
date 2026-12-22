"""mechanical/F-1405 — leakage through a flat gap, with or without a moving wall."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import pressure
from ._oil import NPTEL_FILM, VISCOSITY, positive

CALC_ID = "mechanical/F-1405"


def _formula(v, ctx):
    b, h, mu = v["width"], v["gap"], v["dynamic_viscosity"]
    pressure_flow = 6e3 * b * h**3 * v["pressure_difference"] / (12.0 * mu * v["length"])
    drag_flow = 0.03 * v["wall_velocity"] * b * h
    total = pressure_flow + drag_flow
    return {
        "leakage": total,
        "pressure_flow": pressure_flow,
        "drag_flow": drag_flow,
        "power_loss": pressure_flow * v["pressure_difference"] / 600.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Leakage through a flat gap between parallel surfaces",
        version="1.0.0",
        summary=(
            "Laminar flow between two parallel plates: the part driven by the pressure, b·h³·Δp/(12·μ·L), plus the "
            "part dragged along by a moving wall, U·b·h/2. For vane tips, gear side plates, slide valves and flat "
            "sealing faces. Doubling the gap lets eight times as much oil through."
        ),
        keywords=(
            "leakage",
            "gap flow",
            "slot flow",
            "clearance",
            "parallel plates",
            "Couette flow",
            "side plate",
            "缝隙流量",
            "平板缝隙",
            "泄漏量",
            "间隙泄漏",
            "剪切流",
        ),
        inputs=(
            positive("width", "Width of the gap across the flow.", "mm", "b"),
            positive(
                "gap",
                "Height of the gap.",
                "mm",
                "h",
                soft_max=0.5,
                range_reason="leakage gaps are hundredths of a millimetre; check the unit",
            ),
            positive("length", "Length of the gap in the direction of the flow.", "mm", "L"),
            VISCOSITY,
            pressure("pressure_difference", "Pressure difference along the gap.", "Δp"),
            Param(
                "wall_velocity",
                "Velocity of the moving wall, positive in the direction of the pressure flow.",
                unit="m/s",
                symbol="U",
                required=False,
                default=0.0,
                default_reason="both walls at rest",
            ),
        ),
        outputs=(
            Output("leakage", "Net flow through the gap.", "L/min", "Q"),
            Output("pressure_flow", "Part driven by the pressure.", "L/min", "Q_p"),
            Output("drag_flow", "Part dragged by the moving wall.", "L/min", "Q_U"),
            Output("power_loss", "Hydraulic power lost by the pressure flow.", "kW", "P_v"),
        ),
        formulas=(
            "Q_p = b·h³·Δp/(12·μ·L)",
            "Q_U = U·b·h/2",
            "Q = Q_p + Q_U",
            "P_v = Q_p·Δp",
        ),
        assumptions=("Laminar flow, parallel walls, constant viscosity, and a gap much wider than high.",),
        limitations=(
            "Gaps grow under pressure and with heat; the cube of the gap makes the result sensitive to it.",
            "The friction power of the moving wall is not included.",
        ),
        sources=(NPTEL_FILM,),
        related=("mechanical/F-1406", "mechanical/F-1403"),
        formula=_formula,
    )
)
