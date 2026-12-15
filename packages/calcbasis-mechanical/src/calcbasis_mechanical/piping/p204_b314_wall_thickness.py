"""mechanical/P-204 — ASME B31.4 liquid pipeline wall thickness and design pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-204"

B314_403 = Source(
    title="ASME B31.4, Pipeline Transportation Systems for Liquids and Slurries, para. 403.2.1",
    license_status="method_cited",
    note="t = P_i·D/(2·S) with the allowable stress S = F·E·S_y, design factor F = 0.72, and nominal wall "
    "t_n ≥ t + A. Restated from general knowledge of the code, not read against the current edition.",
)

SMYS = Param(
    "specified_minimum_yield_strength",
    "Specified minimum yield strength of the pipe (for example 359 MPa for API 5L X52). No default.",
    unit="MPa",
    symbol="S_y",
    hard_min=0.0,
    hard_min_exclusive=True,
)
JOINT_FACTOR = Param(
    "joint_factor",
    "Longitudinal weld joint factor E: 1.0 for seamless, electric welded and submerged arc welded line pipe to "
    "current specifications; 0.60 for furnace butt welded pipe. No default.",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)


def one_of(pressure, thickness, calc_id: str) -> None:
    if (pressure is None) == (thickness is None):
        raise CalcError(
            "missing_input" if pressure is None else "invalid_value",
            f"{calc_id}: give either design_pressure (to get the wall thickness) or nominal_thickness (to get "
            "the design pressure), " + ("neither was given." if pressure is None else "not both."),
            hint="Leave out the quantity you want calculated.",
        )


def _formula(v, ctx):
    od, a = v["outside_diameter"], v["allowance"]
    s = v["design_factor"] * v["joint_factor"] * v["specified_minimum_yield_strength"]
    p, tn = v["design_pressure"], v["nominal_thickness"]
    one_of(p, tn, CALC_ID)
    if p is not None:
        t = p * od / (2.0 * s)
        tn = t + a
    else:
        t = tn - a
        if t <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the allowance ({a:g} mm) uses up the whole nominal "
                f"wall ({tn:g} mm). No result is returned.",
                hint="Check the nominal thickness and the allowance.",
            )
        p = 2.0 * s * t / od
    if 2.0 * tn >= od:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall ({2 * tn:.2f} mm) is not smaller than "
            f"the outside diameter ({od:g} mm). No result is returned.",
            hint="Check the pressure, the yield strength and their units.",
        )
    if od / tn < 20.0:
        ctx.warn(
            "low_diameter_to_thickness",
            f"D/t = {od / tn:.1f} is below 20. The equation is a thin-wall formula on the outside diameter; "
            "the result is conservative here, and for D/t below about 10 a thick-wall check "
            "(mechanical/P-209) is more appropriate.",
        )
    return {
        "pressure_design_thickness": t,
        "nominal_thickness": tn,
        "design_pressure": p,
        "allowable_stress": s,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.4 liquid pipeline wall thickness and design pressure",
        version="1.0.0",
        summary=(
            "Wall thickness of a liquid pipeline for internal pressure by ASME B31.4, t = P·D/(2·S) with "
            "S = F·E·S_y and a design factor of 0.72, or the internal design pressure of a given wall. The "
            "nominal wall is the pressure design thickness plus allowances; no mill tolerance is deducted, "
            "because the design factor already accounts for it."
        ),
        keywords=(
            "B31.4 wall thickness",
            "liquid pipeline wall thickness",
            "oil pipeline design pressure",
            "SMYS design factor 0.72",
            "pipeline MAOP",
            "输油管道壁厚",
            "液体管道设计压力",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            SMYS,
            JOINT_FACTOR,
            Param(
                "allowance",
                "Sum of allowances A for corrosion, threading and grooving. Give 0 if there are none (usual for "
                "a coated, cathodically protected line); there is no default.",
                unit="mm",
                symbol="A",
                hard_min=0.0,
            ),
            Param(
                "design_pressure",
                "Internal design gauge pressure. Give this to get the wall thickness.",
                unit="MPa",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nominal_thickness",
                "Nominal wall thickness. Give this to get the design pressure.",
                unit="mm",
                symbol="t_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_factor",
                "Design factor F.",
                symbol="F",
                default=0.72,
                default_reason="0.72 is the B31.4 design factor on specified minimum yield strength; it "
                "already includes the under-thickness tolerance of line pipe",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_max=0.72,
            ),
        ),
        outputs=(
            Output("nominal_thickness", "Nominal wall thickness: t + A, or as given.", "mm", "t_n"),
            Output("design_pressure", "Internal design gauge pressure: 2·S·t/D, or as given.", "MPa", "P"),
            Output("pressure_design_thickness", "Pressure design thickness.", "mm", "t", intermediate=True),
            Output("allowable_stress", "Allowable stress F·E·S_y.", "MPa", "S", intermediate=True),
        ),
        formulas=(
            "S = F·E·S_y",
            "t = P·D/(2·S)",
            "t_n = t + A",
            "P = 2·S·(t_n − A)/D",
        ),
        assumptions=(
            "Internal pressure governs; the line is restrained or unrestrained steel pipe at ordinary "
            "temperature (the code's range is about −30 °C to 120 °C).",
            "Pipe made to a line pipe specification with the usual under-thickness tolerance.",
        ),
        limitations=(
            "Does not check longitudinal or combined stress, surge pressure (allowed up to 10 % over), "
            "external loads, crossings or buckling.",
            "Slurry lines and offshore sections have other factors that are not included.",
            "Restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B314_403,),
        related=("mechanical/P-205", "mechanical/P-208", "mechanical/P-201"),
        formula=_formula,
    )
)
