"""mechanical/P-205 — ASME B31.8 gas pipeline design pressure and wall thickness."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import OUTSIDE_DIAMETER
from .p204_b314_wall_thickness import JOINT_FACTOR, SMYS, one_of

CALC_ID = "mechanical/P-205"

# Basic design factor F by location class. Restated from general knowledge of ASME B31.8.
DESIGN_FACTORS = {
    "class_1_division_1": 0.80,
    "class_1_division_2": 0.72,
    "class_2": 0.60,
    "class_3": 0.50,
    "class_4": 0.40,
}

# Temperature derating factor T for steel pipe: (temperature in °C, factor). 250, 300, 350, 400 and 450 °F.
DERATING_POINTS = tuple(
    ((deg_f - 32.0) / 1.8, factor)
    for deg_f, factor in ((250.0, 1.000), (300.0, 0.967), (350.0, 0.933), (400.0, 0.900), (450.0, 0.867))
)

B318_841 = Source(
    title="ASME B31.8, Gas Transmission and Distribution Piping Systems, para. 841.1.1, steel pipe design formula",
    license_status="method_cited",
    note="P = (2·S·t/D)·F·E·T with S the specified minimum yield strength. Basic design factors F of 0.80, "
    "0.72, 0.60, 0.50 and 0.40 for location classes 1 (division 1 and 2), 2, 3 and 4; temperature derating "
    "factor T of 1.000 up to 250 °F, then 0.967, 0.933, 0.900 and 0.867 at 300, 350, 400 and 450 °F, linear "
    "in between. Values restated from general knowledge of the code, not read against the current edition.",
)


def derating(temp: float) -> float:
    if temp <= DERATING_POINTS[0][0]:
        return 1.0
    for (t0, f0), (t1, f1) in zip(DERATING_POINTS, DERATING_POINTS[1:], strict=False):
        if temp <= t1 + 1e-9:
            return f0 + (f1 - f0) * (temp - t0) / (t1 - t0)
    raise CalcError(
        "out_of_scope",
        f"{CALC_ID} does not apply to these inputs: the design temperature ({temp:.0f} °C) is above "
        f"{DERATING_POINTS[-1][0]:.0f} °C (450 °F), the end of the temperature derating table. No result is "
        "returned.",
        hint="Hotter gas piping is outside the tabulated range; a process or power piping code may apply.",
    )


def _formula(v, ctx):
    od, smys, e = v["outside_diameter"], v["specified_minimum_yield_strength"], v["joint_factor"]
    f = v["design_factor"]
    if f is None:
        f = DESIGN_FACTORS[v["location_class"]]
    elif f > DESIGN_FACTORS[v["location_class"]]:
        ctx.warn(
            "design_factor_above_class",
            f"The design factor given ({f:g}) is higher than the basic factor of {v['location_class']} "
            f"({DESIGN_FACTORS[v['location_class']]:g}).",
        )
    temp_factor = derating(v["design_temperature"])
    p, t = v["design_pressure"], v["nominal_thickness"]
    one_of(p, t, CALC_ID)
    capacity = 2.0 * smys * f * e * temp_factor / od  # pressure per unit wall thickness
    if p is not None:
        t = p / capacity
    else:
        p = capacity * t
    if 2.0 * t >= od:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall ({2 * t:.2f} mm) is not smaller than "
            f"the outside diameter ({od:g} mm). No result is returned.",
            hint="Check the pressure, the yield strength and their units.",
        )
    if od / t < 20.0:
        ctx.warn(
            "low_diameter_to_thickness",
            f"D/t = {od / t:.1f} is below 20; the thin-wall formula on the outside diameter is conservative here.",
        )
    return {
        "design_pressure": p,
        "nominal_thickness": t,
        "design_factor": f,
        "temperature_derating_factor": temp_factor,
        "hoop_stress_fraction": f * e * temp_factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.8 gas pipeline design pressure and wall thickness",
        version="1.0.0",
        summary=(
            "Design pressure of a steel gas pipeline by ASME B31.8, P = (2·S·t/D)·F·E·T, or the nominal wall "
            "thickness for a design pressure. The design factor F follows from the location class, the "
            "temperature derating factor T from the design temperature."
        ),
        keywords=(
            "B31.8 design pressure",
            "gas pipeline wall thickness",
            "location class design factor",
            "gas transmission MAOP",
            "temperature derating factor",
            "输气管道壁厚",
            "地区等级设计系数",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            SMYS,
            JOINT_FACTOR,
            Param(
                "location_class",
                "Location class of the pipeline section, set by the number of buildings near the line: class 1 "
                "is open country (division 1 needs a higher test pressure), class 4 is city centres with "
                "multi-storey buildings. No default.",
                kind="choice",
                choices=tuple(DESIGN_FACTORS),
            ),
            Param(
                "design_pressure",
                "Design gauge pressure. Give this to get the wall thickness.",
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
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_temperature",
                "Design temperature of the gas.",
                unit="degC",
                symbol="T_d",
                default=50.0,
                default_reason="buried gas lines run well below 121 °C (250 °F), where the derating factor is 1",
                hard_min=-273.15,
            ),
            Param(
                "design_factor",
                "Design factor F, to override the basic factor of the location class. The code sets lower "
                "factors for road and railway crossings, fabricated assemblies and compressor stations.",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.80,
            ),
        ),
        outputs=(
            Output("design_pressure", "Design gauge pressure: from the formula, or as given.", "MPa", "P"),
            Output("nominal_thickness", "Nominal wall thickness: from the formula, or as given.", "mm", "t"),
            Output("design_factor", "Design factor used.", "1", "F"),
            Output("temperature_derating_factor", "Temperature derating factor.", "1", "T"),
            Output(
                "hoop_stress_fraction",
                "Hoop stress at design pressure as a fraction of the specified minimum yield strength, F·E·T.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "P = (2·S·t/D)·F·E·T",
            "t = P·D/(2·S·F·E·T)",
            "F: look-up by location class",
            "T: look-up by design temperature, linear between tabulated temperatures",
        ),
        assumptions=(
            "Steel pipe; S is the specified minimum yield strength, t the nominal wall.",
            "No corrosion allowance in the formula; add one to the result if the gas is corrosive.",
        ),
        limitations=(
            "The basic design factor only. Crossings, parallel encroachments, fabricated assemblies and "
            "stations have lower factors; give design_factor for those.",
            "Does not check fracture control, combined stresses, external loads or the code's least nominal "
            "wall thicknesses.",
            "Factor tables restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B318_841,),
        related=("mechanical/P-204", "mechanical/P-208", "mechanical/P-201"),
        formula=_formula,
    )
)
