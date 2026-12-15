"""mechanical/P-107 — basic allowable stress of pipe materials on the ASME B31.3 basis."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-107"

B313_BASIS = Source(
    title="ASME B31.3 Process Piping, para. 302.3.2 (bases for design stresses) and Table A-1",
    license_status="method_cited",
    note="The time-independent basis (one third of tensile strength, two thirds of yield strength, at room "
    "temperature and at temperature, with 90 % of yield at temperature allowed for austenitic stainless steel) "
    "is written here from general knowledge of the code. The current edition was not read; paragraph numbers and "
    "any change to the factors should be checked against the edition that governs the job. The creep and "
    "rupture criteria of the same paragraph are not implemented.",
)

SPEC_MINIMUMS = Source(
    title="Specified minimum tensile and yield strengths of ASTM A53, A106, A333, A312, A335 and API 5L pipe",
    license_status="method_cited",
    note="The strength minimums stored here are quoted from general knowledge of the specifications, in ksi as "
    "listed in ASME B31.3 Table A-1. The specifications themselves were not read. Check the certificate or the "
    "current specification before relying on a value.",
)

GRADE_B_TABLE = Source(
    title="Allowable stress of Grade B carbon steel pipe against temperature per ASME B31.3, as given by The "
    "Engineering ToolBox, 'Carbon Steel Pipes - Pressure and Temperature Ratings, Metric Units'",
    license_status="method_cited",
    note="The page gives 137.8, 137.8, 130.2, 117.1, 115.7, 89.6, 74.4 and 59.9 MPa at -29 to 38, 205, 260, 350, "
    "370, 400, 430 and 450 °C. These are 20.0, 20.0, 18.9, 17.0, 16.8, 13.0, 10.8 and 8.7 ksi, which this "
    "project takes to be the code's values at 100, 400, 500, 650, 700, 750, 800 and 850 °F (an inference from "
    "the rounding; the page does not say so). The page does not name the code edition, and newer editions may "
    "differ slightly. Table A-1 itself was not read. Because the page skips some of the code's temperature "
    "columns, no interpolation is done: the value at the next higher listed temperature is returned.",
    url="https://www.engineeringtoolbox.com/astm-steel-pipes-pressure-temperature-d_742.html",
)

KSI_TO_MPA = 6.894757293

# (specified minimum tensile, specified minimum yield) in ksi; austenitic flag.
MATERIALS = {
    "a106_grade_a": (48.0, 30.0, False),
    "a106_grade_b": (60.0, 35.0, False),
    "a106_grade_c": (70.0, 40.0, False),
    "a53_grade_b": (60.0, 35.0, False),
    "api_5l_grade_b": (60.0, 35.0, False),
    "api_5l_x42": (60.0, 42.0, False),
    "api_5l_x52": (66.0, 52.0, False),
    "api_5l_x60": (75.0, 60.0, False),
    "api_5l_x65": (77.0, 65.0, False),
    "a333_grade_6": (60.0, 35.0, False),
    "a335_p11": (60.0, 30.0, False),
    "a335_p22": (60.0, 30.0, False),
    "a335_p91": (85.0, 60.0, False),
    "a312_tp304": (75.0, 30.0, True),
    "a312_tp304l": (70.0, 25.0, True),
    "a312_tp316": (75.0, 30.0, True),
    "a312_tp316l": (70.0, 25.0, True),
    "a312_tp321": (75.0, 30.0, True),
}
CUSTOM = ("custom_ferritic", "custom_austenitic")

GRADE_B = ("a106_grade_b", "a53_grade_b", "api_5l_grade_b")
MIN_TEMPERATURE_F = -20.0
# (upper temperature in °F, allowable stress in ksi) for Grade B carbon steel.
GRADE_B_STRESS_KSI = (
    (400.0, 20.0),
    (500.0, 18.9),
    (650.0, 17.0),
    (700.0, 16.8),
    (750.0, 13.0),
    (800.0, 10.8),
    (850.0, 8.7),
)
GRAPHITIZATION_F = 800.0


def grade_b_stress_ksi(temp_f: float) -> float:
    """Tabulated allowable stress at the next higher listed temperature."""
    if not MIN_TEMPERATURE_F - 1e-9 <= temp_f <= GRADE_B_STRESS_KSI[-1][0] + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: {(temp_f - 32) / 1.8:.0f} °C is outside the tabulated "
            "range for Grade B carbon steel, -29 to 454 °C. No result is returned.",
            hint="Read the allowable stress from Table A-1 of the governing edition of the code.",
        )
    for upper, stress in GRADE_B_STRESS_KSI:
        if temp_f <= upper + 1e-9:
            return stress
    return GRADE_B_STRESS_KSI[-1][1]


def _strengths(v) -> tuple[float, float, bool]:
    material = v["material"]
    given = v["tensile_strength"] is not None, v["yield_strength"] is not None
    if material in CUSTOM:
        if not all(given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs tensile_strength and yield_strength for a custom material.",
                hint="Give the specified minimum tensile and yield strengths at room temperature.",
            )
        tensile, yield_ = v["tensile_strength"], v["yield_strength"]
        if yield_ > tensile:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: yield_strength ({yield_:g} MPa) is above tensile_strength ({tensile:g} MPa).",
                hint="Check that the two strengths are not swapped.",
            )
        return tensile, yield_, material == "custom_austenitic"
    if any(given):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tensile_strength and yield_strength are only accepted for a custom material; "
            f"{material} uses the specified minimums stored with this calculation.",
            hint="Leave both out, or choose custom_ferritic or custom_austenitic.",
        )
    tensile_ksi, yield_ksi, austenitic = MATERIALS[material]
    return tensile_ksi * KSI_TO_MPA, yield_ksi * KSI_TO_MPA, austenitic


def _formula(v, ctx):
    tensile, yield_, austenitic = _strengths(v)
    limits = {"tensile_limit": tensile / 3.0, "yield_limit": 2.0 * yield_ / 3.0}
    hot_tensile, hot_yield = v["tensile_at_temperature"], v["yield_at_temperature"]
    if hot_tensile is not None:
        limits["hot_tensile_limit"] = hot_tensile / 3.0
    if hot_yield is not None:
        limits["hot_yield_limit"] = (0.9 if austenitic else 2.0 / 3.0) * hot_yield
        if austenitic:
            ctx.warn(
                "ninety_percent_yield",
                "The limit at temperature uses 90 % of the yield strength at temperature, which the code allows "
                "for austenitic stainless steel. It can give permanent strain of about 0.1 % and should not be "
                "used for flanges or other parts where slight distortion causes leakage; use two thirds there.",
            )
    governing = min(limits, key=limits.get)
    out = {"allowable_stress": limits[governing], "tensile_strength_used": tensile, "yield_strength_used": yield_}
    out.update(limits)
    ctx.warn(
        "governing_limit",
        f"Governing limit: {governing}. Creep and rupture criteria are not checked; in the creep range the code "
        "table value is lower than this result.",
    )

    temperature = v["temperature"]
    if temperature is not None:
        if v["material"] not in GRADE_B:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: a tabulated stress against temperature is stored "
                f"only for Grade B carbon steel ({', '.join(GRADE_B)}), not for {v['material']}. "
                "No result is returned.",
                hint="Leave temperature out and give yield_at_temperature and tensile_at_temperature, or read "
                "Table A-1 of the governing code.",
            )
        temp_f = temperature * 1.8 + 32.0
        tabulated = grade_b_stress_ksi(temp_f) * KSI_TO_MPA
        out["tabulated_stress"] = tabulated
        out["allowable_stress"] = min(out["allowable_stress"], tabulated)
        if temp_f > GRAPHITIZATION_F + 1e-9:
            ctx.warn(
                "graphitization",
                "Above about 427 °C (800 °F) carbon steel can graphitize in long service; the code notes this "
                "against these materials.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stress of pipe materials (ASME B31.3 basis)",
        version="1.0.0",
        summary=(
            "Basic allowable stress S for metallic pipe on the time-independent ASME B31.3 basis: the lowest of "
            "one third of tensile strength and two thirds of yield strength, at room temperature and at "
            "temperature. Specified minimum strengths are stored for common A106, A53, API 5L, A333, A335 and "
            "A312 grades, and a tabulated stress against temperature for Grade B carbon steel."
        ),
        keywords=(
            "allowable stress",
            "B31.3 Table A-1",
            "basic allowable stress S",
            "A106 Grade B allowable stress",
            "SMYS SMTS pipe",
            "许用应力",
            "管道材料许用应力",
            "基本许用应力",
        ),
        inputs=(
            Param(
                "material",
                "Pipe material: ASTM A106 Grade A, B or C; A53 Grade B; API 5L Grade B, X42, X52, X60 or X65; "
                "A333 Grade 6; A335 P11, P22 or P91; A312 TP304, TP304L, TP316, TP316L or TP321; or a custom "
                "ferritic or austenitic material with strengths given.",
                kind="choice",
                choices=(*MATERIALS, *CUSTOM),
            ),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength at room temperature. Custom materials only.",
                unit="MPa",
                symbol="S_T",
                hard_min=0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "yield_strength",
                "Specified minimum yield strength at room temperature. Custom materials only.",
                unit="MPa",
                symbol="S_y",
                hard_min=0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "tensile_at_temperature",
                "Tensile strength at the design temperature. Optional; adds the limit of one third of it.",
                unit="MPa",
                symbol="S_Th",
                hard_min=0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "yield_at_temperature",
                "Yield strength at the design temperature. Optional; adds the limit of two thirds of it, or "
                "90 % for austenitic stainless steel.",
                unit="MPa",
                symbol="S_yh",
                hard_min=0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "temperature",
                "Design temperature. Optional and only for Grade B carbon steel (A106, A53, API 5L): returns "
                "the tabulated stress at that temperature.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
                required=False,
            ),
        ),
        outputs=(
            Output("allowable_stress", "Basic allowable stress: the lowest limit that applies.", "MPa", "S"),
            Output("tensile_limit", "One third of the room-temperature tensile strength.", "MPa", intermediate=True),
            Output("yield_limit", "Two thirds of the room-temperature yield strength.", "MPa", intermediate=True),
            Output(
                "hot_tensile_limit",
                "One third of the tensile strength at temperature, when it is given.",
                "MPa",
                intermediate=True,
            ),
            Output(
                "hot_yield_limit",
                "Two thirds (90 % for austenitic steel) of the yield strength at temperature, when it is given.",
                "MPa",
                intermediate=True,
            ),
            Output(
                "tabulated_stress",
                "Tabulated allowable stress of Grade B carbon steel at the given temperature.",
                "MPa",
                intermediate=True,
            ),
            Output("tensile_strength_used", "Room-temperature tensile strength used.", "MPa", "S_T", intermediate=True),
            Output("yield_strength_used", "Room-temperature yield strength used.", "MPa", "S_y", intermediate=True),
        ),
        formulas=(
            "S = min(S_T/3, S_Th/3, 2/3*S_y, f*S_yh)",
            "f = 2/3; 0.9 for austenitic stainless steel",
            "Grade B carbon steel with T given: S = min(S, tabulated value at the next higher listed temperature)",
        ),
        assumptions=(
            "Time-independent basis only: the material is below its creep range.",
            "Stored strengths are the specified minimums of the pipe specification at room temperature.",
            "Without strengths at temperature the result is the room-temperature value, which the code table "
            "also gives up to roughly 200 °C for carbon steel and less for stainless steel.",
        ),
        limitations=(
            "Creep-rate and stress-rupture criteria are not implemented, so at high temperature the result is "
            "above the code table value. Use the code table there.",
            "Stress against temperature is tabulated only for Grade B carbon steel, from a public web page that "
            "does not name the code edition; no interpolation, the next higher listed temperature is used.",
            "Strength minimums and the basis were not checked against the specifications or the current code.",
            "Weld joint quality factor E and weld strength reduction factor W are applied elsewhere "
            "(mechanical/P-126); structural-grade, cast and bolting materials have other bases.",
        ),
        sources=(B313_BASIS, SPEC_MINIMUMS, GRADE_B_TABLE),
        related=("mechanical/P-126", "mechanical/P-201", "mechanical/P-202", "mechanical/P-604"),
        formula=_formula,
    )
)
