"""mechanical/X-7004 — load of the vacuum system of a column."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7004"


SUCTION = own(
    "Gas saturated with vapour at the suction",
    "Law of Dalton behind the condenser and the ideal gas equation.",
)


def _formula(v, ctx):
    p, rows = v["pressure"], v["vapors"]
    vapor = sum(row["partial_pressure"] for row in rows)
    if vapor >= p:
        raise scope_error(CALC_ID, "the vapour does not condense at this pressure.", "Cool deeper.")
    gas = v["air_leakage"] / 28.96 + v["process_gas"] / v["process_gas_mass"]
    if gas <= 0.0:
        raise value_error(CALC_ID, "without gas nothing has to be pumped.", "Give the leakage of air.")
    moles = gas * vapor / (p - vapor)
    carried = moles * sum(row["partial_pressure"] * row["molar_mass"] for row in rows) / vapor
    total = v["air_leakage"] + v["process_gas"] + carried
    if vapor > 0.7 * p:
        ctx.warn("mostly_vapor", "More than 70 % of the load is vapour: cool the condenser deeper.")
    return {
        "gas_moles": gas,
        "vapor_moles": moles,
        "vapor_flow": carried,
        "total_flow": total,
        "suction_volume": (gas + moles) * R_GAS * (v["temperature"] + ZERO) / p,
        "mean_molar_mass": total / (gas + moles),
        "vapor_share": vapor / p,
        "volume_factor": p / (p - vapor),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum column: gas and vapour that the vacuum system must take",
        version="1.0.0",
        summary=(
            "Flow at the suction of the vacuum pump or ejector of a column: air that leaks in, gas from the "
            "process, and the vapour that they carry out of the last condenser."
        ),
        keywords=(
            "vacuum system load distillation",
            "ejector suction load column",
            "air leakage vapour saturated load",
            "vacuum pump sizing column",
            "减压塔 抽气量",
            "真空系统 负荷",
            "漏气 夹带蒸气",
            "真空泵 抽气负荷 精馏",
            "喷射器 负荷",
        ),
        inputs=(
            positive("pressure", "Absolute pressure behind the last condenser.", "kPa", "P"),
            temperature("temperature", "Temperature of the gas behind the condenser.", "t"),
            Param("air_leakage", "Air that leaks in.", unit="kg/h", symbol="m_L", hard_min=0.0),
            Param(
                "process_gas",
                "Gas from the process that does not condense.",
                unit="kg/h",
                symbol="m_G",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            positive(
                "process_gas_mass", "Molar mass of that gas.", "g/mol", "M_G", default=28.96, default_reason="as air"
            ),
            Param(
                "vapors",
                "The substances whose vapour leaves the condenser with the gas.",
                kind="table",
                min_rows=1,
                max_rows=6,
                fields=(
                    positive(
                        "partial_pressure",
                        "Partial pressure behind the condenser: vapour pressure times mole fraction in the condensate.",
                        "kPa",
                        "p_i",
                    ),
                    positive("molar_mass", "Molar mass.", "g/mol", "M_i"),
                ),
            ),
        ),
        outputs=(
            Output("gas_moles", "Gas that does not condense.", "kmol/h", "n_G"),
            Output("vapor_moles", "Vapour carried along.", "kmol/h", "n_V"),
            Output("vapor_flow", "Vapour carried along.", "kg/h", "m_V"),
            Output("total_flow", "Load by mass.", "kg/h", "m_T"),
            Output("suction_volume", "Load by volume at the suction.", "m**3/h", "Q_S"),
            Output("mean_molar_mass", "Mean molar mass at the suction.", "g/mol", "M_m"),
            Output("vapor_share", "Mole fraction of vapour at the suction.", "1", "y_V"),
            Output("volume_factor", "Volume over that of the gas alone.", "1", "r_Q"),
        ),
        formulas=(
            "n_G = m_L/28.96 + m_G/M_G",
            "n_V = n_G·Σp_i/(P − Σp_i)",
            "m_V = n_V·Σ(p_i·M_i)/Σp_i",
            "m_T = m_L + m_G + m_V, M_m = m_T/(n_G + n_V)",
            "Q_S = (n_G + n_V)·R·T/P",
            "y_V = Σp_i/P, r_Q = P/(P − Σp_i)",
        ),
        assumptions=(
            "The gas leaves the condenser saturated with every vapour.",
            "Ideal gas.",
        ),
        limitations=(
            "The leakage is the least certain value: measure the rise of pressure with the valves shut.",
            "A few degrees of cooling water decide when the vapour is most of the load.",
            "A vapour that condenses in the pump or the ejector is not covered.",
        ),
        sources=(SUCTION,),
        related=(
            "mechanical/X-2309",
            "mechanical/X-6306",
            "mechanical/X-7003",
        ),
        formula=_formula,
    )
)
