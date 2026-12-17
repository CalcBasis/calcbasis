"""mechanical/V-8317 — longitudinal baffle thickness, GB/T 151-2026 clause 8.1.4.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from .v8306_gb_pass_partition_thickness import (
    ALLOWABLE,
    GB_814,
    PLATE_WIDTH,
    PRESSURE_DIFFERENCE,
    SIZE_FACTOR,
    THICKNESS,
    evaluate,
)

CALC_ID = "mechanical/V-8317"
MINIMUM = {"sealing_strips": 6.0, "welded": 8.0}


def _formula(v, ctx):
    minimum = MINIMUM[v["shell_seal"]]
    out = evaluate(v, ctx, minimum)
    out["minimum_thickness"] = minimum
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Longitudinal baffle thickness (GB/T 151)",
        version="1.0.0",
        summary=(
            "Gives the thickness of a shell-side longitudinal baffle by GB/T 151-2026 clause 8.1.4.3: the "
            "minimum of 6 mm with sealing strips or 8 mm when welded to the shell, and the thickness by "
            "formula (8-7) for the pressure difference between the two shell passes."
        ),
        keywords=(
            "longitudinal baffle",
            "two-pass shell",
            "F shell",
            "longitudinal baffle thickness",
            "GB/T 151 8.1.4.3",
            "纵向隔板",
            "纵向隔板厚度",
            "双壳程",
        ),
        inputs=(
            Param(
                "shell_seal",
                "How the baffle is sealed to the shell: by sealing strips (gasket) or by welding.",
                kind="choice",
                choices=tuple(MINIMUM),
            ),
            PLATE_WIDTH,
            PRESSURE_DIFFERENCE,
            SIZE_FACTOR,
            ALLOWABLE,
            THICKNESS,
        ),
        outputs=(
            Output("required_thickness", "Larger of the calculated and the minimum thickness.", "mm", "δ_req"),
            Output("calculated_thickness", "Thickness by formula (8-7).", "mm", "δ"),
            Output("minimum_thickness", "Minimum thickness of clause 8.1.4.3.", "mm", "δ_min"),
            Output(
                "allowable_pressure_difference", "Pressure difference the given thickness can carry.", "MPa", "Δp_max"
            ),
        ),
        formulas=(
            "δ = b·√(Δp·B/(1.5·[σ]t))",
            "δ_req = max(δ, 6 mm with sealing strips, 8 mm welded)",
            "Δp_max = 1.5·[σ]t·δ_n²/(B·b²)",
        ),
        assumptions=(
            "Flat rectangular plate with the edge conditions for which B was read from table 8-2.",
            "The pressure difference is the shell-side pressure drop between the two passes unless specified "
            "otherwise.",
        ),
        limitations=(
            "Corrosion allowance (both sides of the plate) is not added.",
            "Thermal stress from the temperature difference between the two passes is not calculated.",
        ),
        sources=(GB_814,),
        related=("mechanical/V-8306", "mechanical/V-9202", "mechanical/V-9005"),
        formula=_formula,
    )
)
