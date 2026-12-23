"""mechanical/D-4106 — energy of a heat pump dryer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    BALANCE,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    one_of,
    positive,
    saturated_humidity,
    scope_error,
    share,
)

CALC_ID = "mechanical/D-4106"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t2, w2 = humidity_from(CALC_ID, v, "exhaust_", pressure)
    cold = v["coil_temperature"]
    if cold >= t2:
        raise scope_error(CALC_ID, "the coil is not colder than the exhaust air.", "Check coil_temperature.")
    w_cold = saturated_humidity(cold, pressure)
    if w_cold >= w2:
        raise scope_error(CALC_ID, "the coil is above the dew point, so no water condenses.", "Use a colder coil.")
    if one_of(CALC_ID, v, ("cooling_cop", "carnot_share")) == "cooling_cop":
        cop = v["cooling_cop"]
    else:
        te, tc = v["evaporating_temperature"], v["condensing_temperature"]
        if te is None or tc is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: carnot_share needs evaporating_temperature and condensing_temperature.",
                hint="Take both from the refrigeration cycle, or give cooling_cop.",
            )
        if not te < tc or te > cold:
            raise scope_error(
                CALC_ID,
                "the refrigerant must evaporate no warmer than the coil and condense at a higher temperature.",
                "Check the temperatures of the cycle.",
            )
        cop = v["carnot_share"] * (te + 273.15) / (tc - te)
    over = v["coil_share"]
    taken = over * (w2 - w_cold)
    supply_w = w2 - taken
    cooling = over * (enthalpy(t2, w2) - enthalpy(cold, w_cold)) - taken * WATER_HEAT * cold  # kJ per kg of dry air
    compressor = cooling / cop
    supply_h = enthalpy(t2, w2) - taken * WATER_HEAT * v["material_temperature"]
    supply_t = (supply_h - 2501.0 * supply_w) / (1.006 + 1.86 * supply_w)
    air = v["evaporation"] / taken
    power = air * compressor / 3600.0
    surplus = power + v["fan_power"] + v["evaporation"] * WATER_HEAT * (v["material_temperature"] - cold) / 3600.0
    if surplus < 0.0:
        ctx.warn("heat_missing", "The heat pump alone does not keep the dryer warm: extra heat is needed.")
    if v["condensing_temperature"] is not None and supply_t > v["condensing_temperature"]:
        ctx.warn(
            "supply_too_hot",
            "The dryer needs hotter air than the condenser can give: circulate more air with a smaller coil share.",
        )
    return {
        "specific_extraction": v["evaporation"] / (power + v["fan_power"]),
        "energy_per_water": (power + v["fan_power"]) / v["evaporation"],
        "compressor_power": power,
        "cooling_duty": air * cooling / 3600.0,
        "cop_used": cop,
        "air_flow": air,
        "supply_temperature": supply_t,
        "supply_humidity": supply_w,
        "surplus_heat": surplus,
        "useful_cooling_share": taken * (2501.0 + 1.86 * cold - WATER_HEAT * cold) / cooling,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat pump dryer: water removed per kWh",
        version="1.0.0",
        summary=(
            "Water that a heat pump dryer with closed air circuit removes per kWh, from the state of the exhaust "
            "air, the temperature of the coil and the coefficient of performance, with the power, the air flow "
            "and the heat to be rejected."
        ),
        keywords=(
            "heat pump dryer",
            "SMER",
            "dehumidifying dryer",
            "specific moisture extraction rate",
            "closed loop dryer",
            "热泵干燥",
            "除湿能耗比",
            "热泵烘干机",
            "除湿干燥",
            "闭路循环",
        ),
        inputs=(
            positive("evaporation", "Water evaporated in the dryer.", "kg/h", "m_v"),
            *air_inputs("exhaust_", "air that leaves the dryer", "_2"),
            Param(
                "coil_temperature",
                "Temperature of the air behind the cooling coil, where it is saturated.",
                unit="degC",
                symbol="t_c",
                hard_min=0.0,
                hard_max=100.0,
            ),
            share(
                "coil_share",
                "Share of the air that passes the coil. The rest goes around it.",
                "y_b",
                required=False,
                default=1.0,
                default_reason="all air passes the coil",
                hard_min_exclusive=True,
            ),
            positive(
                "cooling_cop",
                "Cooling duty over the compressor power. Give this or the share of the Carnot value.",
                "1",
                "ε_c",
                required=False,
            ),
            share(
                "carnot_share",
                "Cooling coefficient of performance over that of the Carnot cycle.",
                "η_c",
                required=False,
                hard_min_exclusive=True,
            ),
            Param(
                "evaporating_temperature",
                "Evaporating temperature of the refrigerant.",
                unit="degC",
                symbol="t_v",
                required=False,
                hard_min=-100.0,
                hard_max=100.0,
            ),
            Param(
                "condensing_temperature",
                "Condensing temperature of the refrigerant.",
                unit="degC",
                symbol="t_k",
                required=False,
                hard_min=-100.0,
                hard_max=200.0,
            ),
            Param(
                "fan_power",
                "Power of the fans, all of which heats the air.",
                unit="kW",
                symbol="P_f",
                required=False,
                default=0.0,
                default_reason="fans not counted",
                hard_min=0.0,
            ),
            Param(
                "material_temperature",
                "Temperature at which the water enters with the material.",
                unit="degC",
                symbol="t_m",
                required=False,
                default=20.0,
                default_reason="material at room temperature",
                hard_min=0.0,
                hard_max=100.0,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("specific_extraction", "Water removed per kWh of electricity.", "kg/(kW*hour)", "S_E"),
            Output("energy_per_water", "Electricity per kg of water.", "kW*hour/kg", "e_w"),
            Output("compressor_power", "Power of the compressor.", "kW", "P_k"),
            Output("cooling_duty", "Duty of the coil.", "kW", "q_e"),
            Output("cop_used", "Cooling coefficient of performance.", "1", "ε_u"),
            Output("air_flow", "Dry air that circulates.", "kg/h", "G"),
            Output("supply_temperature", "Air temperature needed at the dryer inlet.", "degC", "t_1"),
            Output("supply_humidity", "Humidity of the air at the dryer inlet.", "1", "W_1"),
            Output("surplus_heat", "Heat that must leave the circuit.", "kW", "q_s"),
            Output("useful_cooling_share", "Share of the cooling that condenses water.", "1", "y_l"),
        ),
        formulas=(
            "ΔW = y_b·[W_2 − W_s(t_c)], G = m_v/ΔW, W_1 = W_2 − ΔW",
            "q_e = G·{y_b·[h(t_2, W_2) − h(t_c, W_s)] − ΔW·4.186·t_c}/3600",
            "ε_u = ε_c, or ε_u = η_c·(t_v + 273.15)/(t_k − t_v)",
            "P_k = q_e/ε_u",
            "S_E = m_v/(P_k + P_f), e_w = 1/S_E",
            "h(t_1, W_1) = h(t_2, W_2) − ΔW·4.186·t_m",
            "q_s = P_k + P_f + m_v·4.186·(t_m − t_c)/3600",
            "h(t, W) = 1.006·t + W·(2501 + 1.86·t)",
            "y_l = m_v·(2501 + 1.86·t_c − 4.186·t_c)/(3600·q_e)",
        ),
        assumptions=(
            ("The air circuit is closed and tight, and the dryer loses no heat."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
            ("The air leaves the coil saturated at the coil temperature."),
        ),
        limitations=(
            ("The coefficient of performance depends on the compressor and the refrigerant: take it from the maker."),
            ("The heat to warm up the dryer and the product at the start is not included."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            BALANCE,
        ),
        related=(
            "mechanical/D-4105",
            "mechanical/D-1009",
            "mechanical/D-4103",
        ),
        formula=_formula,
    )
)
