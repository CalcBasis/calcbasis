"""mechanical/F-6101 — oil volume a gas-charged accumulator gives between two pressures."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._accumulator import HIGH, LOW, PRECHARGE, check_precharge, yield_ratio
from ._common import MECHANICS
from ._oil import ATMOSPHERE, EXPONENT, SALHYDRO, SULLIVAN_12, positive

CALC_ID = "mechanical/F-6101"


def _formula(v, ctx):
    volume = v["accumulator_volume"]
    ratio = yield_ratio(CALC_ID, v, v["polytropic_exponent"])
    check_precharge(v, ctx)
    patm = v["atmospheric_pressure"]
    stored = volume * (
        1.0 - ((v["precharge_pressure"] + patm) / (v["maximum_pressure"] + patm)) ** (1.0 / v["polytropic_exponent"])
    )
    return {
        "usable_volume": volume * ratio,
        "isothermal_volume": volume * yield_ratio(CALC_ID, v, 1.0),
        "usable_ratio": ratio,
        "stored_volume": stored,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Usable oil volume of a hydraulic accumulator",
        version="1.0.0",
        summary=(
            "Oil that a bladder, diaphragm or piston accumulator gives between its highest and lowest working "
            "pressure, from its gas volume and precharge with the polytropic gas law in absolute pressures. The "
            "slow (isothermal) volume is given next to it for comparison."
        ),
        keywords=(
            "accumulator",
            "usable volume",
            "bladder accumulator",
            "piston accumulator",
            "precharge",
            "nitrogen",
            "fluid delivery",
            "蓄能器",
            "有效容积",
            "有效排油量",
            "囊式蓄能器",
            "预充压力",
            "充氮压力",
        ),
        inputs=(
            positive("accumulator_volume", "Gas volume of the empty accumulator.", "L", "V_0"),
            PRECHARGE,
            LOW,
            HIGH,
            EXPONENT,
            ATMOSPHERE,
        ),
        outputs=(
            Output("usable_volume", "Oil given between the two pressures.", "L", "ΔV"),
            Output("isothermal_volume", "The same for a slow change, n = 1.", "L", "ΔV_iso"),
            Output("usable_ratio", "Usable volume over the gas volume.", "1", "k_V"),
            Output("stored_volume", "Oil in the accumulator at the highest pressure.", "L", "V_oil"),
        ),
        formulas=(
            "ΔV = V_0·((p_0/p_1)^(1/n) − (p_0/p_2)^(1/n)), absolute pressures",
            "ΔV_iso = V_0·(p_0/p_1 − p_0/p_2)",
            "k_V = ΔV/V_0",
            "V_oil = V_0·(1 − (p_0/p_2)^(1/n))",
        ),
        assumptions=(
            "Ideal gas with one exponent for the whole change from the precharge on.",
            "The precharge is taken at the working temperature.",
        ),
        limitations=(
            "At high pressure nitrogen departs from the ideal gas and the real volume is smaller; makers give "
            "correction factors.",
            "The largest compression ratio p_2/p_0 the type allows is not checked; take it from the maker.",
        ),
        sources=(SALHYDRO, SULLIVAN_12, MECHANICS),
        related=("mechanical/F-6102",),
        formula=_formula,
    )
)
