"""mechanical/V-1302 — pneumatic test pressure of a pressure vessel, ASME VIII-1 UG-100."""

from __future__ import annotations

from calcbasis import Calculation, Source, register

from .v1301_hydrostatic_test_pressure import MAWP, OUTPUTS, STRESS_DESIGN, STRESS_TEST, evaluate

CALC_ID = "mechanical/V-1302"

UG100 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-100 (pneumatic test)",
    license_status="method_cited",
    note="UG-100(b): the test pressure is at least 1.1 times the MAWP multiplied by the lowest stress ratio, "
    "as for the hydrostatic test. A pneumatic test is allowed where the vessel cannot safely be filled with "
    "water or traces of the test liquid cannot be tolerated. On 2026-12-16 the factor and the conditions "
    "were checked against two public summaries (Engineers Edge, hydrostatic pressure tests; EPCLand, hydrotest "
    "of pressure vessels). The code text itself was not read against the current edition.",
    url="https://www.engineersedge.com/pressure,045vessel/hydrostatic_pressure_tests_13917.htm",
)

register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic test pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum pneumatic test pressure of a pressure vessel by ASME VIII-1 UG-100: 1.1 times the MAWP "
            "times the lowest ratio of allowable stress at test temperature to allowable stress at design "
            "temperature."
        ),
        keywords=(
            "pneumatic test pressure",
            "gas pressure test",
            "UG-100",
            "ASME VIII-1",
            "lowest stress ratio",
            "气压试验压力",
            "气压试验",
            "耐压试验",
        ),
        inputs=(MAWP, STRESS_TEST, STRESS_DESIGN),
        outputs=OUTPUTS,
        formulas=("LSR = S_t/S_d", "P_T = 1.1·P_MAWP·LSR"),
        assumptions=(
            "The stress ratio given is the lowest of all pressure-boundary materials of the vessel (bolting excluded).",
            "The pneumatic test is used in place of the hydrostatic test, not in addition to it.",
        ),
        limitations=(
            "A gas under pressure stores far more energy than water: the stepwise pressurisation, the "
            "additional weld examination the code requires and the exclusion distance are not covered here "
            "(for the stored energy see mechanical/P-228).",
            "The code text sets a limit on the stress during the test in some cases; that check is not part "
            "of this calculation.",
        ),
        sources=(UG100,),
        related=("mechanical/V-1301", "mechanical/P-228", "mechanical/V-1002"),
        formula=lambda v, ctx: evaluate(v, ctx, CALC_ID, 1.1),
    )
)
