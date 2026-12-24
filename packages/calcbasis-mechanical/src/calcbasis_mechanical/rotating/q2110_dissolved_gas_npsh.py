"""mechanical/Q-2110 — net positive suction head of a liquid with dissolved gas."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DISSOLVED, KELVIN, G, scope_error

CALC_ID = "mechanical/Q-2110"


def _formula(v, ctx):
    source, inlet, vapour, share = (
        v["source_pressure"],
        v["inlet_pressure"],
        v["vapour_pressure"],
        v["allowed_gas_share"],
    )
    if share >= 1.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a pump cannot run on gas alone.", hint="Give a share such as 0.02."
        )
    if source <= vapour:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the source pressure must be above the vapour pressure.",
            hint="Give absolute pressures.",
        )
    if inlet <= vapour:
        raise scope_error(CALC_ID, "the liquid boils at the pump inlet.", "Raise the pressure at the inlet.")
    beta = v["solubility"] * (v["temperature"] + KELVIN) / KELVIN
    gas = source - vapour
    artificial = vapour + gas / (1.0 + share / ((1.0 - share) * beta))
    free = max(0.0, beta * (gas / (inlet - vapour) - 1.0))
    weight = v["density"] * G / 1000.0
    if inlet < artificial:
        ctx.warn(
            "too_much_gas", "More gas is free at the inlet than allowed: the head of the pump drops or it loses prime."
        )
    return {
        "effective_suction_head": (inlet - artificial) / weight,
        "plain_suction_head": (inlet - vapour) / weight,
        "artificial_vapour_pressure": artificial,
        "gas_share_at_inlet": free / (1.0 + free),
        "dissolved_volume": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Net positive suction head of a liquid with dissolved gas",
        version="1.0.0",
        summary="Pressure at which a liquid saturated with gas sets free a given share of gas by volume, used in place of the vapour pressure, and the suction head that is left with it.",
        keywords=(
            "NPSH dissolved gas",
            "artificial vapour pressure",
            "gas entrainment pump suction",
            "Bunsen coefficient",
            "溶解气体",
            "汽蚀余量",
            "人工汽化压力",
            "气体析出",
            "含气率",
        ),
        inputs=(
            Param(
                "source_pressure",
                "Absolute pressure at which the liquid is saturated with the gas, usually that in the vessel.",
                unit="kPa",
                symbol="p_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure at the pump inlet, with the velocity head.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("vapour_pressure", "Vapour pressure of the liquid.", unit="kPa", symbol="p_v", hard_min=0.0),
            Param(
                "solubility",
                "Bunsen coefficient: gas volume at 0 °C and 101.325 kPa that one volume of liquid takes up at 101.325 kPa of that gas.",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the liquid.",
                unit="degC",
                symbol="t",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_gas_share",
                "Free gas that the pump may take, as a share of the volume of the mixture.",
                symbol="y",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output(
                "effective_suction_head", "Suction head above the pressure with the allowed gas share.", "m", "NPSH_g"
            ),
            Output(
                "plain_suction_head", "Suction head above the vapour pressure, without regard to the gas.", "m", "NPSH"
            ),
            Output(
                "artificial_vapour_pressure",
                "Absolute pressure at which the allowed share of gas is free.",
                "kPa",
                "p_g",
            ),
            Output("gas_share_at_inlet", "Share of free gas in the volume at the inlet.", "1", "y_1"),
            Output("dissolved_volume", "Gas volume at the source conditions in one volume of liquid.", "1", "β"),
        ),
        formulas=(
            "β = α·T/273.15",
            "V_g/V_l = β·[(p_0 − p_v)/(p − p_v) − 1]",
            "p_g = p_v + (p_0 − p_v)/{1 + y/[(1 − y)·β]}",
            "NPSH_g = (p_1 − p_g)/(ρ·g)",
        ),
        assumptions=(
            "The liquid is saturated at the source and the free gas is in balance with it at each point.",
            "The solubility follows Henry's law and the gas the ideal gas law.",
            "The bubbles also hold vapour at its full pressure.",
        ),
        limitations=(
            "Gas leaves a liquid slowly, so a short suction line sets less free than this.",
            "Gas that is already in bubbles at the source is not included.",
        ),
        sources=(DISSOLVED,),
        related=(
            "mechanical/P-337",
            "mechanical/Q-2102",
        ),
        formula=_formula,
    )
)
