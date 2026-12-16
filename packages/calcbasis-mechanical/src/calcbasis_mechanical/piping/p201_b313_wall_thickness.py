"""mechanical/P-201 — ASME B31.3 straight pipe wall thickness for internal pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p101_steel_pipe_dimensions import SIZES, WALLS

CALC_ID = "mechanical/P-201"

B313_304 = Source(
    title="ASME B31.3, Process Piping, para. 304.1.1 and 304.1.2, straight pipe under internal pressure",
    license_status="method_cited",
    note="t = P·D/(2·(S·E·W + P·Y)), t_m = t + c, for t < D/6; for t ≥ D/6 or P/(S·E) > 0.385 the code asks for "
    "special consideration. Equation restated from general knowledge of the code, not read against the "
    "current edition.",
)

PRESSURE = Param(
    "design_pressure", "Internal design gauge pressure.", unit="MPa", symbol="P", hard_min=0.0, hard_min_exclusive=True
)
OUTSIDE_DIAMETER = Param(
    "outside_diameter", "Outside diameter of the pipe.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
)
ALLOWABLE = Param(
    "allowable_stress",
    "Allowable stress S of the material at the design temperature, from the code's stress table. No default.",
    unit="MPa",
    symbol="S",
    hard_min=0.0,
    hard_min_exclusive=True,
)
QUALITY = Param(
    "quality_factor",
    "Longitudinal weld joint quality factor E (1.0 seamless, 0.85 ERW; mechanical/P-126). No default.",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
WELD_REDUCTION = Param(
    "weld_strength_reduction",
    "Weld joint strength reduction factor W.",
    symbol="W",
    default=1.0,
    default_reason="W is 1.0 below the creep range of the weld (up to 427 °C for Cr-Mo, 510 °C for "
    "austenitic stainless steel, at all temperatures for carbon steel); above that take it from mechanical/P-126",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
COEFFICIENT_Y = Param(
    "coefficient_y",
    "Coefficient Y.",
    symbol="Y",
    default=0.4,
    default_reason="0.4 holds for ferritic steels up to 482 °C, austenitic steels up to 566 °C and other "
    "ductile metals; for hotter service take it from mechanical/P-126",
    hard_min=0.0,
    hard_max=1.0,
)
ALLOWANCES = Param(
    "allowances",
    "Sum of mechanical allowances c: corrosion, erosion, and thread or groove depth. Give 0 if there are none; "
    "there is no default.",
    unit="mm",
    symbol="c",
    hard_min=0.0,
)
MILL_TOLERANCE = Param(
    "mill_tolerance",
    "Manufacturing under-tolerance on wall thickness, as a fraction of the nominal wall.",
    symbol="u",
    default=0.125,
    default_reason="12.5 % is the under-tolerance of seamless and welded pipe to ASTM A106, A53 and A312; "
    "plate-rolled pipe has a smaller, absolute tolerance",
    hard_min=0.0,
    hard_max=0.5,
)


def thin_wall_checks(t: float, od: float, p: float, s: float, e: float, calc_id: str, ctx) -> None:
    if t >= od / 6.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: the pressure design thickness ({t:.2f} mm) is not less "
            f"than D/6 ({od / 6.0:.2f} mm). The code asks for special consideration of failure theory, fatigue "
            "and thermal stress in this range. No result is returned.",
            hint="Use mechanical/P-209 (Lamé thick-cylinder stresses) as a starting point.",
        )
    if p / (s * e) > 0.385:
        ctx.warn(
            "high_pressure_ratio",
            f"P/(S·E) = {p / (s * e):.3f} is above 0.385; the code asks for special consideration in this range.",
        )


def _formula(v, ctx):
    p, od, s, e, w, y = (
        v["design_pressure"],
        v["outside_diameter"],
        v["allowable_stress"],
        v["quality_factor"],
        v["weld_strength_reduction"],
        v["coefficient_y"],
    )
    t = p * od / (2.0 * (s * e * w + p * y))
    thin_wall_checks(t, od, p, s, e, CALC_ID, ctx)
    tm = t + v["allowances"]
    nominal = tm / (1.0 - v["mill_tolerance"])
    out = {
        "pressure_design_thickness": t,
        "minimum_required_thickness": tm,
        "minimum_nominal_thickness": nominal,
    }
    size = v["nominal_size"]
    if size is not None:
        key = size if size in SIZES else None
        if key is None or abs(SIZES[key][1] * 25.4 - od) > 0.2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nominal_size {size} does not match the outside diameter of {od:g} mm.",
                hint="Give the NPS designation whose outside diameter was entered, for example 4 with 114.3 mm.",
            )
        walls = sorted((wall * 25.4, name) for name, wall in WALLS[key].items())
        fit = [(wall, name) for wall, name in walls if wall >= nominal]
        if not fit:
            ctx.warn(
                "no_schedule_thick_enough",
                f"No tabulated schedule of NPS {key} has a wall of at least {nominal:.2f} mm "
                f"(the heaviest is {walls[-1][0]:.2f} mm).",
            )
        else:
            out["selected_wall_thickness"] = fit[0][0]
            ctx.warn(
                "selected_schedule",
                f"Lightest wall in the table of mechanical/P-101 that is thick enough: NPS {key} schedule "
                f"{fit[0][1]} ({fit[0][0]:.2f} mm). That table holds the walls with a schedule number or weight "
                "class from schedule 10 up. ASME B36.10M also lists schedule 5 and walls without a schedule "
                "number between them, so a thinner standard wall may be enough: compare "
                "minimum_nominal_thickness with the full table of the standard.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 straight pipe wall thickness for internal pressure",
        version="1.1.0",
        summary=(
            "Wall thickness of straight pipe under internal pressure by ASME B31.3 para. 304.1.2: the pressure "
            "design thickness t = P·D/(2·(S·E·W + P·Y)), the minimum required thickness with corrosion and other "
            "allowances, and the nominal thickness to order once the mill under-tolerance is allowed for. Given "
            "the NPS size, the lightest schedule in the table of mechanical/P-101 that is thick enough is named."
        ),
        keywords=(
            "pipe wall thickness",
            "B31.3 304.1.2",
            "pressure design thickness",
            "minimum required thickness",
            "schedule selection",
            "corrosion allowance",
            "mill tolerance",
            "管道壁厚计算",
            "直管壁厚",
            "内压壁厚",
            "腐蚀裕量",
            "选壁厚号",
        ),
        inputs=(
            PRESSURE,
            OUTSIDE_DIAMETER,
            ALLOWABLE,
            QUALITY,
            ALLOWANCES,
            WELD_REDUCTION,
            COEFFICIENT_Y,
            MILL_TOLERANCE,
            Param(
                "nominal_size",
                "NPS designation of the pipe (for example 4, 1-1/2), to pick a schedule from the "
                "mechanical/P-101 table. Optional.",
                kind="choice",
                choices=tuple(SIZES),
                required=False,
            ),
        ),
        outputs=(
            Output("minimum_required_thickness", "Minimum required thickness including allowances.", "mm", "t_m"),
            Output("minimum_nominal_thickness", "Smallest nominal wall to order, t_m/(1 − u).", "mm", "T_min"),
            Output("pressure_design_thickness", "Pressure design thickness.", "mm", "t"),
            Output(
                "selected_wall_thickness",
                "Nominal wall of the lightest schedule in the table of mechanical/P-101 that is thick enough (when nominal_size is given).",
                "mm",
            ),
        ),
        formulas=(
            "t = P·D/(2·(S·E·W + P·Y))",
            "t_m = t + c",
            "T_min = t_m/(1 − u)",
        ),
        assumptions=(
            "Internal pressure only, t < D/6.",
            "S, E, W and Y are for the design temperature and the governing edition of the code.",
            "The mill under-tolerance is a fraction of the nominal wall.",
        ),
        limitations=(
            "Not for external pressure, bends (mechanical/P-211), branches or other components.",
            "Does not check sustained, occasional or expansion stresses, which can require a thicker wall.",
            "Equation restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_304,),
        related=("mechanical/P-202", "mechanical/P-126", "mechanical/P-101", "mechanical/P-211"),
        formula=_formula,
    )
)
