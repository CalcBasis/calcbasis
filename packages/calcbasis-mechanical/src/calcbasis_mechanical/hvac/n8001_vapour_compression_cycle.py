"""mechanical/N-8001 — single-stage vapour compression cycle."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_COMPRESSOR, NPTEL_COMPRESSOR_ACTUAL, scope_error

CALC_ID = "mechanical/N-8001"


def _formula(v, ctx):
    out_of_evaporator, liquid = v["evaporator_enthalpy"], v["liquid_enthalpy"]
    inlet = out_of_evaporator if v["suction_enthalpy"] is None else v["suction_enthalpy"]
    effect, ideal = out_of_evaporator - liquid, v["isentropic_enthalpy"] - inlet
    if effect <= 0.0:
        raise scope_error(
            CALC_ID, "the liquid has more enthalpy than the vapour.", "Check evaporator_enthalpy and liquid_enthalpy."
        )
    if ideal <= 0.0:
        raise scope_error(
            CALC_ID, "the compression needs no work.", "isentropic_enthalpy must exceed that at the inlet."
        )
    if inlet < out_of_evaporator:
        raise scope_error(
            CALC_ID,
            "the vapour loses heat in the suction line.",
            "suction_enthalpy must not be below evaporator_enthalpy.",
        )
    mass = v["cooling_load"] / effect
    work = ideal / v["isentropic_efficiency"]
    shaft = mass * work
    power = shaft / v["drive_efficiency"]
    rejected = mass * (inlet + work - liquid)
    out = {
        "mass_flow": mass,
        "power": shaft,
        "input_power": power,
        "heat_rejected": rejected,
        "cop": v["cooling_load"] / power,
        "heating_cop": rejected / power,
        "effect": effect,
        "work": work,
        "discharge_enthalpy": inlet + work,
    }
    if v["suction_volume"] is not None:
        out["suction_flow"] = mass * v["suction_volume"]
        out["volumetric_effect"] = effect / v["suction_volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single-stage vapour compression cycle from its enthalpies",
        version="1.0.0",
        summary=(
            "Refrigerant flow, compressor power, heat rejected and coefficient of performance of a single-stage "
            "refrigeration or heat pump cycle with superheat, subcooling and the isentropic efficiency of the "
            "compressor, from the enthalpies of the refrigerant."
        ),
        keywords=(
            "vapour compression cycle",
            "refrigerant mass flow",
            "isentropic efficiency",
            "refrigeration effect",
            "pressure enthalpy diagram",
            "superheat and subcooling",
            "volumetric refrigeration effect",
            "蒸气压缩循环",
            "制冷剂质量流量",
            "单位质量制冷量",
            "等熵效率",
            "过热过冷",
            "压焓图",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Refrigeration capacity, taken up in the evaporator.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "evaporator_enthalpy", "Enthalpy of the vapour that leaves the evaporator.", unit="kJ/kg", symbol="h_e"
            ),
            Param(
                "suction_enthalpy",
                "Enthalpy at the inlet of the compressor, if the suction line adds superheat that does not cool.",
                unit="kJ/kg",
                symbol="h_1",
                required=False,
            ),
            Param(
                "isentropic_enthalpy",
                "Enthalpy at the discharge pressure with the entropy of the compressor inlet.",
                unit="kJ/kg",
                symbol="h_2s",
            ),
            Param(
                "liquid_enthalpy",
                "Enthalpy of the liquid before the expansion valve, with its subcooling.",
                unit="kJ/kg",
                symbol="h_3",
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the compressor.",
                symbol="η_s",
                hard_min=0.1,
                hard_max=1.0,
                default=1.0,
                default_reason="ideal compression",
            ),
            Param(
                "drive_efficiency",
                "Efficiency of motor and drive.",
                symbol="η_m",
                hard_min=0.1,
                hard_max=1.0,
                default=1.0,
                default_reason="power at the shaft",
            ),
            Param(
                "suction_volume",
                "Specific volume at the inlet of the compressor.",
                unit="m**3/kg",
                symbol="v_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("mass_flow", "Flow of the refrigerant.", "kg/s", "m_r"),
            Output("power", "Power at the shaft of the compressor.", "kW", "W"),
            Output("input_power", "Electric power.", "kW", "P"),
            Output("heat_rejected", "Heat given off by the condenser and the discharge line.", "kW", "Q_c"),
            Output("cop", "Coefficient of performance for cooling, on electric power.", "1", "COP"),
            Output("heating_cop", "Coefficient of performance for heating, on electric power.", "1", "COP_h"),
            Output("effect", "Refrigeration effect per kg.", "kJ/kg", "q_e"),
            Output("work", "Work of the compressor per kg.", "kJ/kg", "w"),
            Output("discharge_enthalpy", "Enthalpy at the outlet of the compressor.", "kJ/kg", "h_2"),
            Output("suction_flow", "Volume flow at the inlet of the compressor.", "m**3/s", "V_1"),
            Output("volumetric_effect", "Refrigeration capacity per volume drawn in.", "kJ/m**3", "q_v"),
        ),
        formulas=(
            "q_e = h_e − h_3",
            "m_r = Q_e/q_e",
            "w = (h_2s − h_1)/η_s",
            "h_2 = h_1 + w",
            "W = m_r·w, P = W/η_m",
            "Q_c = m_r·(h_2 − h_3)",
            "COP = Q_e/P, COP_h = Q_c/P",
            "V_1 = m_r·v_1",
            "q_v = q_e/v_1",
        ),
        assumptions=(
            "Steady flow. The compressor gives off no heat, so all its work goes into the refrigerant.",
            "The expansion valve keeps the enthalpy.",
            "Without h_1 the vapour enters the compressor as it leaves the evaporator.",
        ),
        limitations=(
            (
                "All enthalpies must come from the same table or program, because the zero point differs from one to "
                "the other."
            ),
            "Pressure losses of evaporator, condenser and lines must be in the states that you read.",
            "Fans and pumps are not in the coefficients of performance.",
            "For the size of the compressor use mechanical/N-8006, or mechanical/Q-7111 from its displacement.",
        ),
        sources=(
            NPTEL_COMPRESSOR,
            NPTEL_COMPRESSOR_ACTUAL,
        ),
        related=(
            "mechanical/N-8002",
            "mechanical/N-8006",
            "mechanical/N-8101",
            "mechanical/Q-7111",
        ),
        formula=_formula,
    )
)
