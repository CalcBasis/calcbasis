"""mechanical/V-2012 — pipe used as a shell or nozzle neck: nominal wall with the mill under-tolerance."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2012"

UNDERTOLERANCE = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-16(d) and UG-31; pipe "
    "specifications such as ASME SA-106 and SA-53 (wall thickness tolerance)",
    license_status="method_cited",
    note="Pipe is ordered by nominal wall, and the specification allows the wall to be thinner at any point "
    "by a stated fraction (12.5 % in SA-106 and SA-53). The required thickness plus corrosion allowance must "
    "therefore be met by the nominal wall less this under-tolerance: t_nom·(1 − u) ≥ t_r + c. Restated from "
    "memory; neither the code paragraphs nor the pipe specifications were read. Plate under-tolerance is "
    "treated differently (mechanical/V-1003).",
)


def _formula(v, ctx):
    need = v["required_thickness"] + v["corrosion_allowance"]
    u = v["undertolerance"]
    minimum_nominal = need / (1.0 - u)
    out = {"minimum_nominal_thickness": minimum_nominal, "required_plus_corrosion": need}
    nominal = v["nominal_thickness"]
    if nominal is not None:
        guaranteed = nominal * (1.0 - u)
        out["guaranteed_thickness"] = guaranteed
        out["available_thickness"] = guaranteed - v["corrosion_allowance"]
        out["thickness_ratio"] = guaranteed / need
        if guaranteed < need:
            ctx.warn(
                "pipe_wall_insufficient",
                f"The pipe may be as thin as {guaranteed:.2f} mm, less than the {need:.2f} mm needed: choose a "
                f"nominal wall of at least {minimum_nominal:.2f} mm.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipe as shell or nozzle neck: nominal wall with mill under-tolerance",
        version="1.0.0",
        summary=(
            "Smallest nominal pipe wall that still provides the required thickness and the corrosion allowance "
            "after the manufacturing under-tolerance of the pipe specification, and the guaranteed wall of a "
            "chosen pipe."
        ),
        keywords=(
            "pipe as shell",
            "mill tolerance",
            "under-tolerance",
            "12.5 percent",
            "nozzle neck thickness",
            "pipe schedule",
            "管子作壳体",
            "制造负偏差",
            "壁厚负偏差",
            "接管壁厚",
            "无缝钢管",
        ),
        inputs=(
            Param(
                "required_thickness",
                "Required thickness of the shell or neck without allowances (mechanical/V-2002).",
                unit="mm",
                symbol="t_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("corrosion_allowance", "Corrosion allowance.", unit="mm", symbol="c", hard_min=0.0),
            Param(
                "undertolerance",
                "Wall under-tolerance of the pipe specification as a fraction (0.125 for SA-106 and SA-53 "
                "seamless pipe; other specifications differ). No default.",
                unit="1",
                symbol="u",
                hard_min=0.0,
                hard_max=0.3,
            ),
            Param(
                "nominal_thickness",
                "Nominal wall of the pipe chosen (optional; mechanical/P-102 for schedules).",
                unit="mm",
                symbol="t_nom",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("minimum_nominal_thickness", "Smallest nominal wall to order.", "mm", "t_nom,min"),
            Output("guaranteed_thickness", "Thinnest wall the chosen pipe may have.", "mm", "t_min"),
            Output("available_thickness", "Guaranteed wall less corrosion allowance.", "mm", "t_a"),
            Output(
                "thickness_ratio", "Guaranteed wall over the wall needed (1 or more passes).", "1", "t_min/(t_r + c)"
            ),
            Output("required_plus_corrosion", "Required thickness plus corrosion.", "mm", "t_r + c", intermediate=True),
        ),
        formulas=(
            "t_nom,min = (t_r + c)/(1 − u)",
            "t_min = t_nom·(1 − u), t_a = t_min − c",
        ),
        assumptions=("The under-tolerance applies to the whole wall, as for seamless pipe.",),
        limitations=(
            "Threading, grooving and bending allowances and the minimum nozzle neck thickness rule of the code "
            "are separate checks.",
            "For MAWP use the available thickness returned here in mechanical/V-1309.",
        ),
        sources=(UNDERTOLERANCE,),
        related=("mechanical/V-2002", "mechanical/V-1003", "mechanical/P-102", "mechanical/V-1309"),
        formula=_formula,
    )
)
