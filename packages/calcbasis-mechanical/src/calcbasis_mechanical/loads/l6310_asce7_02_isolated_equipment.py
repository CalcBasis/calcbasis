"""mechanical/L-6310 — vibration isolated equipment, ASCE 7-02 Table 9.6.3.2 note b and 9.6.3.3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6310"

GAP = 6.35  # mm, 1/4 in.


def _formula(v, ctx):
    warn_edition(ctx)
    doubled = v["clearance"] > GAP * (1.0 + 1e-3)
    out = {"snubber_force": v["component_force"] * (2.0 if doubled else 1.0), "force_factor": 2.0 if doubled else 1.0}
    if doubled:
        ctx.warn("doubled_force", "The gap at the restraint is above 6.35 mm (1/4 in.): the force is doubled.")
    if v["stiffness"] is not None:
        out["component_period"] = 2.0 * pi * sqrt(v["weight"] / (v["stiffness"] * 1000.0 * 9.80665))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic force on vibration isolated equipment and its snubbers (ASCE 7-02)",
        version="1.0.0",
        summary="Design force for the snubbers of equipment on vibration isolators to ASCE 7-02, doubled when the gap is above 6.35 mm, with the period of the equipment on its isolators.",
        keywords=(
            "ASCE 7-02",
            "vibration isolated equipment",
            "seismic snubber",
            "2 Fp",
            "quarter inch gap",
            "isolator restraint",
            "component period",
            "美标地震",
            "隔振设备",
            "限位器",
            "隔振器抗震",
        ),
        inputs=(
            Param(
                "component_force",
                "Seismic force of the component, with a_p for vibration isolated equipment (mechanical/L-6301).",
                unit="kN",
                symbol="F_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance",
                "Largest gap between the equipment frame and the restraint.",
                unit="mm",
                symbol="g_s",
                hard_min=0.0,
            ),
            Param("weight", "Operating weight.", unit="kN", symbol="W_p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stiffness",
                "Horizontal stiffness of all isolators together, at the centre of gravity.",
                unit="kN/mm",
                symbol="K_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("snubber_force", "Design force of the restraints.", "kN", "F_s"),
            Output("force_factor", "Factor on the component force.", "1", "F_s/F_p"),
            Output("component_period", "Period of the equipment on its isolators.", "s", "T_p"),
        ),
        formulas=(
            "F_s = 2 F_p for g_s > 6.35 mm (1/4 in.), otherwise F_s = F_p",
            "T_p = 2π √(W_p/(K_p g))",
        ),
        assumptions=("The equipment on its isolators acts as one mass on a spring.",),
        limitations=(
            "A bumper or snubber is needed in each horizontal direction.",
            "The smaller force needs the gap to be specified on the construction documents.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "Table 9.6.3.2 note b, 9.6.3.3, Eq. 9.6.3.3",
                "Rule for vibration isolated components and the component period.",
            ),
        ),
        related=(
            "mechanical/L-6301",
            "mechanical/L-6308",
        ),
        formula=_formula,
    )
)
