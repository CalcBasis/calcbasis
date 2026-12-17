"""mechanical/V-1301 — hydrostatic test pressure of a pressure vessel, ASME VIII-1 UG-99(b)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1301"

UG99 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-99 (standard hydrostatic test)",
    license_status="method_cited",
    note="UG-99(b): the test pressure at the top of the vessel is at least 1.3 times the MAWP multiplied by "
    "the lowest stress ratio, the ratio of the allowable stress at the test temperature to that at the design "
    "temperature, taken over the materials of which the vessel is built. On 2026-12-16 the factor and the "
    "stress ratio were checked against two public summaries (Engineers Edge, hydrostatic pressure tests; "
    "EPCLand, hydrotest of pressure vessels). The factor has been 1.3 since the 1999 addenda; it was 1.5 "
    "before. The code text itself was not read against the current edition.",
    url="https://www.engineersedge.com/pressure,045vessel/hydrostatic_pressure_tests_13917.htm",
)

MAWP = Param(
    "maximum_allowable_working_pressure",
    "Maximum allowable working pressure of the vessel (at its top); the design pressure may be used when the "
    "MAWP was not calculated.",
    unit="MPa",
    symbol="P_MAWP",
    hard_min=0.0,
    hard_min_exclusive=True,
)
STRESS_TEST = Param(
    "allowable_stress_test",
    "Allowable stress at the test temperature of the material that gives the lowest ratio.",
    unit="MPa",
    symbol="S_t",
    hard_min=0.0,
    hard_min_exclusive=True,
)
STRESS_DESIGN = Param(
    "allowable_stress_design",
    "Allowable stress at the design temperature of the same material.",
    unit="MPa",
    symbol="S_d",
    hard_min=0.0,
    hard_min_exclusive=True,
)
OUTPUTS = (
    Output("test_pressure", "Minimum test pressure at the top of the vessel.", "MPa", "P_T"),
    Output("stress_ratio", "Ratio of the allowable stresses at test and design temperature.", "1", "LSR"),
)


def evaluate(v, ctx, calc_id: str, factor: float) -> dict:
    """Shared by the hydrostatic and the pneumatic test (mechanical/V-1302)."""
    ratio = v["allowable_stress_test"] / v["allowable_stress_design"]
    if ratio < 1.0 - 1e-12:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the allowable stress at the test temperature is lower than at the design temperature.",
            hint="The test is made near ambient temperature, where the allowable stress is the higher of the "
            "two; check that the two values are not exchanged.",
        )
    if ratio > 3.0:
        ctx.warn(
            "high_stress_ratio",
            f"A stress ratio of {ratio:.3g} is unusually high; when the design temperature is in the creep "
            "range the test pressure can overstress the cold vessel. Check the membrane stress at the test "
            "pressure against the yield strength.",
        )
    return {"test_pressure": factor * v["maximum_allowable_working_pressure"] * ratio, "stress_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Hydrostatic test pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum hydrostatic test pressure of a pressure vessel by ASME VIII-1 UG-99(b): 1.3 times the "
            "MAWP times the lowest ratio of allowable stress at test temperature to allowable stress at "
            "design temperature."
        ),
        keywords=(
            "hydrostatic test pressure",
            "hydrotest",
            "UG-99",
            "ASME VIII-1",
            "lowest stress ratio",
            "pressure test",
            "水压试验压力",
            "耐压试验",
            "液压试验",
            "试验压力",
        ),
        inputs=(MAWP, STRESS_TEST, STRESS_DESIGN),
        outputs=OUTPUTS,
        formulas=("LSR = S_t/S_d", "P_T = 1.3·P_MAWP·LSR"),
        assumptions=(
            "The stress ratio given is the lowest of all pressure-boundary materials of the vessel (bolting "
            "excluded): calculate it for each material and enter the pair with the lowest ratio.",
            "The pressure is that at the top of the vessel in its test position.",
        ),
        limitations=(
            "The alternative of UG-99(c), a test pressure calculated from the new and cold thicknesses, is not "
            "covered.",
            "The code sets no upper limit on the test pressure but lets the inspector reject a vessel that is "
            "visibly distorted; the stress in each component at the test pressure, including the static head "
            "of the test water (mechanical/V-1002), is not checked here.",
            "Metal temperature during the test and the pressure at which the vessel is inspected are not covered.",
        ),
        sources=(UG99,),
        related=("mechanical/V-1302", "mechanical/V-1002", "mechanical/V-2002", "mechanical/P-227"),
        formula=lambda v, ctx: evaluate(v, ctx, CALC_ID, 1.3),
    )
)
