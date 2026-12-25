"""mechanical/Q-7111 — capacity and COP of a refrigeration compressor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import KELVIN, VAPOUR_CYCLE, scope_error

CALC_ID = "mechanical/Q-7111"


def _formula(v, ctx):
    h1, h2s, h3 = v["suction_enthalpy"], v["isentropic_enthalpy"], v["liquid_enthalpy"]
    h0 = h1 if v["evaporator_outlet_enthalpy"] is None else v["evaporator_outlet_enthalpy"]
    if not h3 < h0 <= h1 < h2s:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the enthalpies must rise from the liquid over the evaporator outlet and the inlet to the discharge.",
            hint="Take all of them from one table; the zero of enthalpy differs between tables.",
        )
    mass = v["volumetric_efficiency"] * v["displacement"] / v["suction_volume"]  # kg/h
    h2 = h1 + (h2s - h1) / v["isentropic_efficiency"]
    cooling = mass / 3600.0 * (h0 - h3)
    shaft = mass / 3600.0 * (h2 - h1) / v["mechanical_efficiency"]
    electric = shaft / v["motor_efficiency"]
    rejected = mass / 3600.0 * (h2 - h3)
    out = {
        "cooling_capacity": cooling,
        "shaft_power": shaft,
        "electric_power": electric,
        "cop": cooling / electric,
        "heating_cop": rejected / electric,
        "condenser_duty": rejected,
        "mass_flow": mass,
        "discharge_enthalpy": h2,
        "volumetric_capacity": (h0 - h3) / v["suction_volume"],
    }
    if (v["evaporating_temperature"] is None) != (v["condensing_temperature"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the ideal cycle needs both temperatures.", hint="Give both or none."
        )
    if v["evaporating_temperature"] is not None:
        cold = v["evaporating_temperature"] + KELVIN
        lift = v["condensing_temperature"] - v["evaporating_temperature"]
        if lift <= 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the condensing temperature must be the higher one.", hint="Check both."
            )
        out["carnot_share"] = out["cop"] * lift / cold
        if out["carnot_share"] > 1.0:
            raise scope_error(
                CALC_ID, "the cycle would beat the ideal one.", "The enthalpies do not belong to these temperatures."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and COP of a refrigeration compressor",
        version="1.0.0",
        summary="Cooling capacity, shaft power, condenser duty and coefficients of performance of a vapour compression cycle from the displacement of the compressor and the enthalpies of the refrigerant, with the share of the ideal cycle.",
        keywords=(
            "refrigeration compressor capacity",
            "COP",
            "coefficient of performance",
            "condenser duty",
            "vapour compression cycle",
            "制冷压缩机",
            "制冷量",
            "能效比",
            "性能系数",
            "冷凝负荷",
        ),
        inputs=(
            Param(
                "displacement",
                "Volume swept by the compressor per time.",
                unit="m**3/h",
                symbol="V_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volumetric_efficiency",
                "Volume drawn in over the volume swept.",
                symbol="η_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "suction_volume",
                "Specific volume of the vapour at the inlet of the compressor.",
                unit="m**3/kg",
                symbol="v_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("suction_enthalpy", "Enthalpy at the inlet of the compressor.", unit="kJ/kg", symbol="h_1"),
            Param(
                "isentropic_enthalpy",
                "Enthalpy at the discharge pressure and the entropy of the inlet.",
                unit="kJ/kg",
                symbol="h_2s",
            ),
            Param("liquid_enthalpy", "Enthalpy of the liquid before the expansion valve.", unit="kJ/kg", symbol="h_3"),
            Param(
                "evaporator_outlet_enthalpy",
                "Enthalpy of the vapour at the outlet of the evaporator, when useful superheat ends there.",
                unit="kJ/kg",
                symbol="h_0",
                required=False,
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the compression.",
                symbol="η_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "mechanical_efficiency",
                "Mechanical efficiency.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="power given to the gas",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of motor and drive.",
                symbol="η_e",
                required=False,
                default=1.0,
                default_reason="power at the shaft",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "evaporating_temperature",
                "Evaporating temperature, for the ideal cycle.",
                unit="degC",
                symbol="t_0",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "condensing_temperature",
                "Condensing temperature, for the ideal cycle.",
                unit="degC",
                symbol="t_c",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cooling_capacity", "Cooling capacity.", "kW", "Q_0"),
            Output("shaft_power", "Power at the shaft.", "kW", "P"),
            Output("electric_power", "Power from the mains.", "kW", "P_e"),
            Output("cop", "Cooling capacity over electric power.", "1", "COP"),
            Output("heating_cop", "Condenser duty over electric power, as a heat pump.", "1", "COP_h"),
            Output("condenser_duty", "Heat given off in the condenser.", "kW", "Q_c"),
            Output("mass_flow", "Mass flow of the refrigerant.", "kg/hour", "m"),
            Output("discharge_enthalpy", "Enthalpy behind the compressor.", "kJ/kg", "h_2"),
            Output("volumetric_capacity", "Cooling capacity per volume drawn in.", "kJ/m**3", "q_v"),
            Output("carnot_share", "COP over that of the ideal cycle.", "1", "η_C"),
        ),
        formulas=(
            "m = η_v·V_h/v_1, Q_0 = m·(h_0 − h_3)",
            "h_2 = h_1 + (h_2s − h_1)/η_s, P = m·(h_2 − h_1)/η_m, P_e = P/η_e",
            "Q_c = m·(h_2 − h_3), COP = Q_0/P_e, COP_h = Q_c/P_e",
            "η_C = COP·(T_c − T_0)/T_0",
        ),
        assumptions=(
            "One stage of compression without injection or economizer.",
            "The compressor gives no heat to the room.",
        ),
        limitations=(
            "Property data are not included: take them from the tables of the refrigerant.",
            "Power of fans, pumps and controls is not counted in the COP.",
        ),
        sources=(VAPOUR_CYCLE,),
        related=(
            "mechanical/D-4106",
            "mechanical/Q-8002",
            "mechanical/Q-7001",
        ),
        formula=_formula,
    )
)
