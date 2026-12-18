"""mechanical/V-1312 — design pressure of a vessel or part from a proof burst test (GB/T 150.1 annex C)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1312"
SHAPES = ("membrane", "bending")
EXPONENT = {"membrane": 1.0, "bending": 2.0}
BURST_FACTOR = 4.0
TOL = 1e-9

GB1501 = Source(
    title="GB/T 150.1-2024, Pressure vessels, Part 1: General requirements, annex C",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: clauses C.4.1 and C.4.2 with formulas (C.1) to (C.4), the shape exponent of "
    "C.4.1 b), and the limits of C.1.5 and C.3.2. The verification cases are separate arithmetic on these "
    "formulas; no published worked example was found to compare with. ASME VIII-1 UG-101, which has "
    "comparable proof-test rules, was not read and is not covered. The standard's text is not reproduced here.",
)


def _formula(v, ctx):
    p_b, phi, r_m = v["burst_pressure"], v["joint_efficiency"], v["tensile_strength_minimum"]
    r_ave, r_max = v["specimen_tensile_strength"], v["tensile_strength_maximum"]
    t_min, c2 = v["minimum_thickness"], v["corrosion_allowance"]
    if r_ave is None and r_max is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give specimen_tensile_strength or tensile_strength_maximum.",
            hint="Use the mean of three specimens cut from the test vessel's material, or else the upper limit "
            "of the tensile strength in the material standard.",
        )
    if c2 >= t_min:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the corrosion allowance {c2:g} mm is not below the "
            f"thickness at the weakest place, {t_min:g} mm.",
            hint="Check the two values.",
        )
    reference = r_ave if r_ave is not None else r_max
    if reference < r_m * (1.0 - TOL):
        if r_ave is not None:
            ctx.warn(
                "specimen_strength_below_minimum",
                f"The specimens' mean tensile strength {r_ave:g} MPa is below the minimum of the material "
                f"standard, {r_m:g} MPa: the material does not meet its standard.",
            )
        else:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: tensile_strength_maximum ({r_max:g} MPa) is below tensile_strength_minimum ({r_m:g} MPa).",
                hint="Give the lower and upper limits of the tensile strength in the material standard.",
            )
    strength_ratio = r_m / reference
    p_test = p_b * strength_ratio * phi / BURST_FACTOR
    n = EXPONENT[v["stress_type"]]
    thickness_factor = ((t_min - c2) / t_min) ** n
    p_corroded = p_test * thickness_factor
    s_design, s_test = v["allowable_stress_design"], v["allowable_stress_test"]
    if (s_design is None) != (s_test is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: allowable_stress_design and allowable_stress_test have to be given together.",
            hint="Give both to convert to the design temperature, or neither when the two temperatures agree.",
        )
    temperature_factor = 1.0 if s_design is None else s_design / s_test
    p_max = p_corroded * temperature_factor
    out = {
        "maximum_allowable_pressure": p_max,
        "test_temperature_pressure": p_test,
        "corroded_pressure": p_corroded,
        "strength_ratio": strength_ratio,
        "thickness_factor": thickness_factor,
        "temperature_factor": temperature_factor,
    }
    if r_ave is None:
        ctx.warn(
            "upper_strength_limit_used",
            "No specimen strength was given, so the upper limit of the tensile strength in the material standard "
            "is used, which gives a lower pressure.",
        )
    p_design = v["design_pressure"]
    if p_design is not None:
        out["design_pressure_ratio"] = p_design / p_max
        out["maximum_prior_test_pressure"] = 1.25 * p_design
        out["required_burst_pressure"] = p_design * p_b / p_max
        if p_design > p_max * (1.0 + TOL):
            ctx.warn(
                "design_pressure_above_proof",
                f"The intended design pressure {p_design:g} MPa is above the pressure this test supports, "
                f"{p_max:.4g} MPa.",
            )
    return out


def _stress(name, text, symbol, required=True):
    return Param(name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Design pressure from a proof burst test (GB/T 150.1)",
        version="1.0.0",
        summary=(
            "Maximum allowable working pressure of a pressure vessel or pressure part that cannot be calculated, "
            "from the pressure reached in a proof burst test, to GB/T 150.1-2024 annex C: a factor of 4 on the "
            "burst pressure, corrected for the strength of the tested material, the weld joint efficiency, the "
            "corrosion allowance and the design temperature."
        ),
        keywords=(
            "proof test",
            "burst test",
            "proof burst test",
            "maximum allowable working pressure",
            "GB/T 150.1 annex C",
            "验证性爆破试验",
            "爆破试验",
            "验证性试验",
            "最高允许工作压力",
            "设计压力确定",
        ),
        inputs=(
            Param(
                "burst_pressure",
                "Pressure at which the test vessel burst, or the pressure at which the test was stopped.",
                unit="MPa",
                symbol="p_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_efficiency",
                "Weld joint efficiency of the part. No default.",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _stress("tensile_strength_minimum", "Lower limit of the tensile strength in the material standard.", "R_m"),
            _stress(
                "specimen_tensile_strength",
                "Mean room-temperature tensile strength of three specimens machined from the material of the test "
                "vessel. Give this or tensile_strength_maximum.",
                "R_mave",
                required=False,
            ),
            _stress(
                "tensile_strength_maximum",
                "Upper limit of the tensile strength in the material standard, used when no specimens were tested.",
                "R_mh",
                required=False,
            ),
            Param(
                "minimum_thickness",
                "Material thickness at the weakest place of the tested part.",
                unit="mm",
                symbol="t_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corrosion_allowance",
                "Corrosion allowance of the vessel to be built; 0 when there is none. No default.",
                unit="mm",
                symbol="C_2",
                hard_min=0.0,
            ),
            Param(
                "stress_type",
                "membrane: cylinders, spheres, cones with a half apex angle up to 60° and parts whose bending "
                "stress is at most 2/3 of the total stress (exponent 1). bending: flat or nearly flat parts such "
                "as flat covers and flanges, cones above 60° and parts with more bending (exponent 2). No default.",
                kind="choice",
                choices=SHAPES,
            ),
            _stress(
                "allowable_stress_design",
                "Allowable stress of the material at the design temperature. Give it with allowable_stress_test.",
                "[σ]^t",
                required=False,
            ),
            _stress(
                "allowable_stress_test",
                "Allowable stress of the material at the test temperature.",
                "[σ]^T",
                required=False,
            ),
            _stress(
                "design_pressure",
                "Intended design pressure (optional): compared with the result, and gives the highest pressure "
                "test allowed before the burst test.",
                "p",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "maximum_allowable_pressure",
                "Maximum allowable working pressure at the design temperature.",
                "MPa",
                "p_max",
            ),
            Output("design_pressure_ratio", "Intended design pressure over p_max; 1 or less passes.", "1", "p/p_max"),
            Output(
                "test_temperature_pressure",
                "Maximum allowable working pressure at the test temperature, new.",
                "MPa",
                "p''",
            ),
            Output("corroded_pressure", "The same with the corrosion allowance taken off.", "MPa", "p'"),
            Output(
                "required_burst_pressure",
                "Burst or stop pressure that would just support the intended design pressure.",
                "MPa",
                "p_b,req",
            ),
            Output(
                "maximum_prior_test_pressure",
                "Highest pressure test of the test vessel before the burst test.",
                "MPa",
                "p_T,max",
            ),
            Output(
                "strength_ratio",
                "Minimum tensile strength over the strength used for the test vessel.",
                "1",
                "k_R",
                True,
            ),
            Output("thickness_factor", "Reduction for the corrosion allowance.", "1", "k_C", True),
            Output(
                "temperature_factor",
                "Allowable stress at design temperature over that at test temperature.",
                "1",
                "k_t",
                True,
            ),
        ),  # fmt: skip
        formulas=(
            "p'' = p_b·R_m·φ/(4·R_mave)   (specimens tested);   p'' = p_b·R_m·φ/(4·R_mh)   (otherwise)",
            "p' = p''·[(t_min − C_2)/t_min]^n,   n = 1 (membrane) or 2 (bending)",
            "p_max = p'·[σ]^t/[σ]^T",
            "p_T,max = 1.25·p",
        ),
        assumptions=(
            "The vessel to be built has the same design, shape, material standard, grade and heat treatment, "
            "nominal thickness and dimensions as the test vessel, as the annex requires.",
            "Without the two allowable stresses the design temperature is taken as the test temperature.",
        ),
        limitations=(
            "Only for vessels and parts whose thickness cannot be calculated by GB/T 150.3; parts that can be "
            "calculated are not to be designed this way.",
            "Not for vessels holding extremely or highly toxic media.",
            "The test procedure itself (medium, pressure steps, holding times, witnessing, the test report) is "
            "in the annex and is not checked here.",
            "When only some parts of a vessel are proof tested, the design pressure of the vessel follows from "
            "all its parts.",
        ),
        sources=(GB1501,),
        related=("mechanical/V-1305", "mechanical/V-1309", "mechanical/V-1311"),
        formula=_formula,
    )
)
