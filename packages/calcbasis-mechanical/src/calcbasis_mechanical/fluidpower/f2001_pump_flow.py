"""mechanical/F-2001 — theoretical and delivered flow of a positive-displacement pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import CFI_FORMULAS, NPTEL_PUMPS, displacement, efficiency, speed

CALC_ID = "mechanical/F-2001"


def _formula(v, ctx):
    theoretical = v["displacement"] * v["speed"] / 1000.0
    actual = theoretical * v["volumetric_efficiency"]
    return {"actual_flow": actual, "theoretical_flow": theoretical, "leakage_flow": theoretical - actual}


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic pump flow from displacement and speed",
        version="1.0.0",
        summary=(
            "Theoretical flow Q_th = V_g·n of a gear, vane or piston pump and the flow it delivers, "
            "Q = Q_th·η_v, with the internal leakage as the difference. For a variable pump give the displacement "
            "at its present setting."
        ),
        keywords=(
            "hydraulic pump flow",
            "pump delivery",
            "displacement",
            "cc/rev",
            "volumetric efficiency",
            "gear pump",
            "vane pump",
            "piston pump",
            "液压泵流量",
            "排量",
            "容积效率",
        ),
        inputs=(
            displacement("pump"),
            speed("pump"),
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of the pump at the working pressure, speed and viscosity, from its data sheet.",
                "η_v",
            ),
        ),
        outputs=(
            Output("actual_flow", "Flow delivered.", "L/min", "Q"),
            Output("theoretical_flow", "Theoretical flow, without leakage.", "L/min", "Q_th"),
            Output("leakage_flow", "Internal leakage.", "L/min", "Q_L"),
        ),
        formulas=("Q_th = V_g·n", "Q = Q_th·η_v", "Q_L = Q_th − Q"),
        assumptions=(
            "The flow is stated at the inlet density; compression of the oil at the outlet pressure is neglected.",
        ),
        limitations=(
            "The volumetric efficiency depends on pressure, speed and viscosity; use the value of the working point.",
            "Flow lost to cavitation at the inlet is not covered.",
        ),
        sources=(NPTEL_PUMPS, CFI_FORMULAS),
        related=("mechanical/F-2002", "mechanical/F-2003", "mechanical/F-3003"),
        formula=_formula,
    )
)
