"""mechanical/F-2201 — speed of a hydraulic motor from its flow."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CFI_FORMULAS, ESPOSITO_MOTORS, displacement, efficiency

CALC_ID = "mechanical/F-2201"


def _formula(v, ctx):
    ideal = 1000.0 * v["flow"] / v["displacement"]
    return {
        "speed": ideal * v["volumetric_efficiency"],
        "theoretical_speed": ideal,
        "leakage_flow": v["flow"] * (1.0 - v["volumetric_efficiency"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic motor speed from flow and displacement",
        version="1.0.0",
        summary=(
            "Speed n = Q·η_v/V_g of a hydraulic motor fed with the flow Q. The volumetric efficiency allows for the "
            "oil that leaks past without turning the shaft; the leakage flow is returned as well."
        ),
        keywords=(
            "hydraulic motor speed",
            "motor rpm",
            "motor displacement",
            "volumetric efficiency",
            "orbital motor",
            "液压马达转速",
            "马达排量",
            "容积效率",
        ),
        inputs=(
            Param(
                "flow", "Flow supplied to the motor.", unit="L/min", symbol="Q", hard_min=0.0, hard_min_exclusive=True
            ),
            displacement("motor"),
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of the motor at its working point, from its data sheet.",
                "η_v",
            ),
        ),
        outputs=(
            Output("speed", "Speed of the motor shaft.", "rpm", "n"),
            Output("theoretical_speed", "Speed without leakage.", "rpm", "n_th"),
            Output("leakage_flow", "Flow that leaks past.", "L/min", "Q_L"),
        ),
        formulas=("n = Q·η_v/V_g", "n_th = Q/V_g", "Q_L = Q·(1 − η_v)"),
        assumptions=("Constant flow and load; compression of the oil is neglected.",),
        limitations=(
            "Not for speeds near the lowest stable speed of the motor, where it runs unevenly; see its data sheet.",
        ),
        sources=(ESPOSITO_MOTORS, CFI_FORMULAS),
        related=("mechanical/F-2202", "mechanical/F-2001"),
        formula=_formula,
    )
)
