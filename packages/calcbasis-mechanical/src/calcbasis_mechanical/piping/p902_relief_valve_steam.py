"""mechanical/P-902 — required relief valve area for steam (API 520 Part I, Napier form)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p901_relief_valve_gas import (
    BACK_PRESSURE_FACTOR,
    COMBINATION_FACTOR,
    DISCHARGE_COEFFICIENT_GAS,
    MASS_FLOW,
    RELIEVING_PRESSURE,
)

CALC_ID = "mechanical/P-902"

API_520_STEAM = Source(
    title="API Standard 520 Part I: sizing for steam relief (Napier equation with corrections K_N and K_SH)",
    license_status="method_cited",
    note="A = 190.5·W/(P_1·K_d·K_b·K_c·K_N·K_SH) with W in kg/h, P_1 in kPa absolute and A in mm². K_N = 1 up to "
    "10,339 kPa and (0.02764·P_1 − 1000)/(0.03324·P_1 − 1061) above it, up to 22,057 kPa. The constant, the K_N "
    "expression and its limits were compared with the MIT-licensed 'fluids' library (fluids.safety_valve), which "
    "cites API 520; the standard itself was not read. The superheat table of the standard is not reproduced: "
    "K_SH is an input.",
)

NAPIER_SI = 190.5  # mm²·kPa·h/kg
KN_START = 10339.0  # kPa
KN_END = 22057.0  # kPa


def napier_correction(p1_kpa: float) -> float:
    if p1_kpa <= KN_START:
        return 1.0
    return (0.02764 * p1_kpa - 1000.0) / (0.03324 * p1_kpa - 1061.0)


def _formula(v, ctx):
    p1 = v["relieving_pressure"]
    if p1 > KN_END:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the relieving pressure ({p1:g} kPa) is above "
            f"{KN_END:g} kPa, the limit of the Napier correction K_N. No result is returned.",
            hint="Supercritical steam relief needs a real-fluid nozzle calculation.",
        )
    kn = napier_correction(p1)
    area = (
        NAPIER_SI
        * v["mass_flow"]
        / (
            p1
            * v["discharge_coefficient"]
            * v["back_pressure_factor"]
            * v["combination_factor"]
            * kn
            * v["superheat_correction"]
        )
    )
    return {"required_area": area, "napier_correction": kn}


register(
    Calculation(
        id=CALC_ID,
        name="Relief valve sizing for steam",
        version="1.0.0",
        summary=(
            "Required effective discharge area of a pressure relief valve for steam in critical flow, with the "
            "Napier equation as used in API 520 Part I. The high-pressure correction K_N is computed; the "
            "superheat correction is an input."
        ),
        keywords=(
            "steam relief valve sizing",
            "steam safety valve",
            "Napier equation",
            "API 520 steam",
            "蒸汽安全阀",
            "蒸汽泄放面积",
        ),
        inputs=(
            MASS_FLOW,
            RELIEVING_PRESSURE,
            Param(
                "superheat_correction",
                "Superheat correction K_SH from the table in API 520 or the valve maker, below 1 for superheated "
                "steam.",
                symbol="K_SH",
                default=1.0,
                default_reason="saturated steam at any pressure; superheated steam needs the tabulated value, "
                "which makes the area larger",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            DISCHARGE_COEFFICIENT_GAS,
            BACK_PRESSURE_FACTOR,
            COMBINATION_FACTOR,
        ),
        outputs=(
            Output("required_area", "Required effective discharge area.", "mm**2", "A"),
            Output("napier_correction", "High-pressure correction K_N.", "1", "K_N", intermediate=True),
        ),
        formulas=(
            "A = 190.5·W/(P_1·K_d·K_b·K_c·K_N·K_SH)   (W in kg/h, P_1 in kPa abs, A in mm²)",
            "K_N = 1 for P_1 ≤ 10,339 kPa;  K_N = (0.02764·P_1 − 1000)/(0.03324·P_1 − 1061) up to 22,057 kPa",
        ),
        assumptions=(
            "Dry saturated or superheated steam in critical flow, which holds when the back pressure is below "
            "about half the relieving pressure.",
            "The area is the API effective area, for use with the lettered orifice sizes (P-905).",
        ),
        limitations=(
            "Wet steam and flashing condensate are not covered.",
            "The K_N expression gives 0.9957, not 1, just above 10,339 kPa, so the area steps up by 0.4 % "
            "there; this is a property of the published correction.",
            "Boiler safety valves under ASME Section I follow that code's capacity rules, not this sizing.",
            "The superheat correction must be looked up; leaving it at 1 for superheated steam undersizes the valve.",
            "Final selection uses the maker's certified capacity and actual area.",
        ),
        sources=(API_520_STEAM,),
        related=("mechanical/P-901", "mechanical/P-905"),
        formula=_formula,
    )
)
