"""mechanical/N-8003 — two-stage compression with a flash intercooler."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-8003"


def _formula(v, ctx):
    low, high = v["evaporator_pressure"], v["condenser_pressure"]
    if high <= low:
        raise scope_error(CALC_ID, "the condenser is not above the evaporator.", "Check the two pressures.")
    middle = v["intermediate_pressure"]
    if middle is None:
        middle = math.sqrt(low * high)
    elif not low < middle < high:
        raise scope_error(
            CALC_ID, "the intermediate pressure is outside the two.", "It must lie between them, or leave it out."
        )
    out = {
        "intermediate_pressure": middle,
        "low_ratio": middle / low,
        "high_ratio": high / middle,
        "overall_ratio": high / low,
    }
    names = (
        "suction_enthalpy",
        "low_discharge_enthalpy",
        "intermediate_enthalpy",
        "high_discharge_enthalpy",
        "liquid_enthalpy",
        "intermediate_liquid_enthalpy",
    )
    given = [v[n] for n in names]
    if all(x is None for x in given):
        return out
    if any(x is None for x in given):
        raise missing(CALC_ID, "the cycle is half given.", "Give all six enthalpies, or none of them.")
    h1, h2, h3, h4, h5, h7 = given
    if h3 <= h5:
        raise scope_error(CALC_ID, "the vapour of the intercooler is not above its liquid.", "Check h_3 and h_5.")
    if h1 <= h7:
        raise scope_error(CALC_ID, "the evaporator takes up no heat.", "h_1 must be above h_7.")
    if h2 <= h7:
        raise scope_error(CALC_ID, "the low stage gives off nothing in the intercooler.", "Check h_2 and h_7.")
    ratio = (h2 - h7) / (h3 - h5)
    out["flow_ratio"] = ratio
    out["flash_share"] = max(0.0, (ratio - 1.0) / ratio)
    if ratio < 1.0:
        ctx.warn("no_flash", "The high stage carries less than the low stage. Check the enthalpies.")
    if v["cooling_load"] is not None:
        mass = v["cooling_load"] / (h1 - h7)
        upper = ratio * mass
        work = mass * (h2 - h1) + upper * (h4 - h3)
        if work <= 0.0:
            raise scope_error(CALC_ID, "the compressors need no work.", "Check the discharge enthalpies.")
        out.update(
            {
                "low_flow": mass,
                "high_flow": upper,
                "low_power": mass * (h2 - h1),
                "high_power": upper * (h4 - h3),
                "power": work,
                "cop": v["cooling_load"] / work,
                "heat_rejected": upper * (h4 - h5),
            }
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-stage compression: intermediate pressure, flash intercooler and coefficient of performance",
        version="1.0.0",
        summary=(
            "Intermediate pressure of a two-stage refrigeration cycle as the geometric mean of the two pressures, "
            "the flow through both compressors from the balance of a flash intercooler, and the power and "
            "coefficient of performance of the cycle."
        ),
        keywords=(
            "two stage compression",
            "intermediate pressure",
            "flash intercooler",
            "geometric mean pressure",
            "booster compressor",
            "economizer vessel",
            "interstage",
            "双级压缩",
            "中间压力",
            "中间冷却器",
            "闪发器",
            "低温制冷",
            "中间完全冷却",
        ),
        inputs=(
            Param(
                "evaporator_pressure",
                "Absolute pressure in the evaporator.",
                unit="kPa",
                symbol="p_e",
                hard_min=1.0,
                hard_max=20000.0,
            ),
            Param(
                "condenser_pressure",
                "Absolute pressure in the condenser.",
                unit="kPa",
                symbol="p_c",
                hard_min=1.0,
                hard_max=20000.0,
            ),
            Param(
                "intermediate_pressure",
                "Intermediate pressure, if it is set instead of the geometric mean.",
                unit="kPa",
                symbol="p_i",
                hard_min=1.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "cooling_load",
                "Refrigeration capacity.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "suction_enthalpy",
                "Enthalpy of the vapour that enters the low stage.",
                unit="kJ/kg",
                symbol="h_1",
                required=False,
            ),
            Param(
                "low_discharge_enthalpy", "Enthalpy after the low stage.", unit="kJ/kg", symbol="h_2", required=False
            ),
            Param(
                "intermediate_enthalpy",
                "Enthalpy of the vapour that enters the high stage, saturated at the intermediate pressure.",
                unit="kJ/kg",
                symbol="h_3",
                required=False,
            ),
            Param(
                "high_discharge_enthalpy", "Enthalpy after the high stage.", unit="kJ/kg", symbol="h_4", required=False
            ),
            Param(
                "liquid_enthalpy",
                "Enthalpy of the liquid that leaves the condenser.",
                unit="kJ/kg",
                symbol="h_5",
                required=False,
            ),
            Param(
                "intermediate_liquid_enthalpy",
                "Enthalpy of the liquid that leaves the intercooler, saturated at the intermediate pressure.",
                unit="kJ/kg",
                symbol="h_7",
                required=False,
            ),
        ),
        outputs=(
            Output("intermediate_pressure", "Intermediate pressure.", "kPa", "p_i"),
            Output("low_ratio", "Pressure ratio of the low stage.", "1", "r_L"),
            Output("high_ratio", "Pressure ratio of the high stage.", "1", "r_H"),
            Output("overall_ratio", "Pressure ratio of the whole cycle.", "1", "r"),
            Output("low_flow", "Refrigerant through the low stage.", "kg/s", "m_L"),
            Output("high_flow", "Refrigerant through the high stage.", "kg/s", "m_H"),
            Output("flow_ratio", "Flow of the high stage over that of the low stage.", "1", "f_m"),
            Output("low_power", "Power of the low stage.", "kW", "W_L"),
            Output("high_power", "Power of the high stage.", "kW", "W_H"),
            Output("power", "Power of both compressors.", "kW", "W"),
            Output("cop", "Coefficient of performance on the shaft power.", "1", "COP"),
            Output("heat_rejected", "Heat given off by the condenser.", "kW", "Q_c"),
            Output("flash_share", "Share of the high stage flow that the flash gas is.", "1", "x_f"),
        ),
        formulas=(
            "p_i = √(p_e·p_c) if it is not given",
            "r_L = p_i/p_e, r_H = p_c/p_i, r = p_c/p_e",
            "m_L = Q_e/(h_1 − h_7)",
            "m_H·(h_3 − h_5) = m_L·(h_2 − h_7), so f_m = m_H/m_L = (h_2 − h_7)/(h_3 − h_5)",
            "W = m_L·(h_2 − h_1) + m_H·(h_4 − h_3)",
            "Q_c = m_H·(h_4 − h_5)",
            "COP = Q_e/W",
            "x_f = (m_H − m_L)/m_H",
        ),
        assumptions=(
            (
                "The intercooler is a vessel at the intermediate pressure in which the discharge of the low stage and "
                "the liquid of the condenser meet. The vapour leaves it saturated and the liquid leaves it saturated."
            ),
            "The vessel gives off no heat and the expansion into it keeps the enthalpy.",
            (
                "The geometric mean gives both stages the same pressure ratio, which is the least work for an ideal "
                "gas with equal inlet temperatures."
            ),
        ),
        limitations=(
            (
                "With a real refrigerant the best intermediate pressure is a little above the geometric mean. Take "
                "the result as a start and check the cycle on both sides of it."
            ),
            "All enthalpies must come from the same table or program.",
            (
                "The flow of the high stage carries the flash gas. Size its compressor and the suction line for m_H, "
                "not for m_L."
            ),
            "Pressure losses and heat taken up in the lines are not in the result.",
            "For a single-stage cycle use mechanical/N-8001.",
        ),
        sources=(
            own(
                "Equal pressure ratios in both stages and the balance of mass and energy of the intercooler",
                "d(r_L + p_c/(p_e·r_L))/dr_L = 0 gives p_i = √(p_e·p_c); the vessel balance gives the flow of the high stage.",
            ),
        ),
        related=(
            "mechanical/N-8001",
            "mechanical/N-8004",
            "mechanical/N-8005",
        ),
        formula=_formula,
    )
)
