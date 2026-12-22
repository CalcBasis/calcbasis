"""mechanical/F-6102 — accumulator volume needed to store a given oil volume."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._accumulator import HIGH, LOW, PRECHARGE, check_precharge, yield_ratio
from ._common import MECHANICS
from ._oil import ATMOSPHERE, EXPONENT, SALHYDRO, SULLIVAN_12, positive

CALC_ID = "mechanical/F-6102"


def _formula(v, ctx):
    need = v["usable_volume"]
    ratio = yield_ratio(CALC_ID, v, v["polytropic_exponent"])
    check_precharge(v, ctx)
    return {
        "accumulator_volume": need / ratio,
        "isothermal_size": need / yield_ratio(CALC_ID, v, 1.0),
        "usable_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic accumulator size for a stored oil volume",
        version="1.0.0",
        summary=(
            "Gas volume an accumulator must have to give a wanted oil volume between the highest and the lowest "
            "working pressure, V_0 = ΔV/((p_0/p_1)^(1/n) − (p_0/p_2)^(1/n)) in absolute pressures. A fast discharge "
            "needs a larger accumulator than a slow one."
        ),
        keywords=(
            "accumulator size",
            "accumulator sizing",
            "accumulator volume",
            "energy storage",
            "bladder accumulator",
            "precharge",
            "nitrogen",
            "蓄能器",
            "蓄能器容积",
            "蓄能器选型",
            "囊式蓄能器",
            "预充压力",
        ),
        inputs=(
            positive("usable_volume", "Oil wanted between the two pressures.", "L", "ΔV"),
            PRECHARGE,
            LOW,
            HIGH,
            EXPONENT,
            ATMOSPHERE,
        ),
        outputs=(
            Output("accumulator_volume", "Gas volume of the accumulator.", "L", "V_0"),
            Output("isothermal_size", "The same for a slow change, n = 1.", "L", "V_0,iso"),
            Output("usable_ratio", "Usable volume over the gas volume.", "1", "k_V"),
        ),
        formulas=(
            "V_0 = ΔV/((p_0/p_1)^(1/n) − (p_0/p_2)^(1/n)), absolute pressures",
            "V_0,iso = ΔV/(p_0/p_1 − p_0/p_2)",
            "k_V = ΔV/V_0",
        ),
        assumptions=(
            "Ideal gas with one exponent for the whole change from the precharge on.",
            "The precharge is taken at the working temperature.",
        ),
        limitations=(
            "At high pressure nitrogen departs from the ideal gas and a larger accumulator is needed; makers give "
            "correction factors.",
            "The largest compression ratio p_2/p_0 the type allows is not checked; take it from the maker.",
            "The accumulator is a pressure vessel; its strength and the rules for it are not covered.",
        ),
        sources=(SALHYDRO, SULLIVAN_12, MECHANICS),
        related=("mechanical/F-6101",),
        formula=_formula,
    )
)
