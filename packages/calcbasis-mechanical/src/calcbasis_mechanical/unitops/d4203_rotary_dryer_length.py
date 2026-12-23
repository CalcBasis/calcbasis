"""mechanical/D-4203 — length of a rotary dryer in three zones."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ASHRAE, ROTARY_DRYER, WATER_HEAT, enthalpy, positive, scope_error

CALC_ID = "mechanical/D-4203"


def _mean(a: float, b: float) -> float:
    return a if abs(a - b) < 1e-9 * abs(a) else (a - b) / math.log(a / b)


def _formula(v, ctx):
    x1, x2 = v["inlet_moisture"], v["outlet_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet moisture must be lower than the inlet moisture.",
            hint="Both are on dry basis: water over dry solid.",
        )
    s1, s2, wet = v["solid_inlet_temperature"], v["solid_outlet_temperature"], v["drying_temperature"]
    t2, w2 = v["gas_inlet_temperature"], v["gas_inlet_humidity"]
    if not s1 <= wet <= s2 < t2:
        raise scope_error(
            CALC_ID,
            "the temperatures must rise from the feed over the drying material to the product and the hot gas.",
            "In counter flow the product leaves where the hot gas enters.",
        )
    solid, gas = v["dry_solid_flow"], v["dry_gas_flow"]
    cp = v["solid_specific_heat"] / 1000.0
    w1 = w2 + solid * (x1 - x2) / gas

    def content(x: float, t: float) -> float:
        return (cp + WATER_HEAT * x) * t

    def gas_temperature(h: float, w: float) -> float:
        return (h - 2501.0 * w) / (1.006 + 1.86 * w)

    # from the hot end: warming of the dry material, evaporation, warming of the wet material
    hot = enthalpy(t2, w2)
    after_heating = hot - solid * (content(x2, s2) - content(x2, wet)) / gas
    after_drying = after_heating - solid * (content(x2, wet) - content(x1, wet)) / gas
    exit_ = after_drying - solid * (content(x1, wet) - content(x1, s1)) / gas
    tb, ta, t1 = gas_temperature(after_heating, w2), gas_temperature(after_drying, w1), gas_temperature(exit_, w1)
    gaps = (t2 - s2, tb - wet, ta - wet, t1 - s1)
    if min(gaps) <= 0.0:
        raise scope_error(
            CALC_ID,
            f"the gas would cool to {ta:.4g} °C in the drying zone, below what the heat transfer needs.",
            "Take more gas or hotter gas.",
        )
    units = (
        (t2 - tb) / _mean(gaps[0], gaps[1]),
        (tb - ta) / _mean(gaps[1], gaps[2]),
        (ta - t1) / _mean(gaps[2], gaps[3]),
    )
    total = sum(units)
    if not 1.5 <= total <= 2.0:
        ctx.warn("transfer_units", "Rotary dryers usually have 1.5 to 2 transfer units; change the gas flow.")
    out = {
        "transfer_units": total,
        "length": total * v["transfer_unit_length"],
        "heating_units": units[0],
        "drying_units": units[1],
        "preheating_units": units[2],
        "gas_after_heating": tb,
        "gas_after_drying": ta,
        "gas_outlet_temperature": t1,
        "gas_outlet_humidity": w1,
        "evaporation": solid * (x1 - x2),
    }
    if v["diameter"] is not None:
        out["length_ratio"] = out["length"] / v["diameter"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotary dryer length from three heating zones",
        version="1.0.0",
        summary=(
            "Length of a counter flow rotary dryer from the transfer units of its three zones: warming of the "
            "feed, drying and heating of the dry product."
        ),
        keywords=(
            "rotary dryer length",
            "number of heat transfer units dryer",
            "counter current rotary dryer design",
            "NTU dryer",
            "转筒干燥器长度",
            "传热单元数",
            "逆流干燥",
            "分段计算",
            "回转干燥机设计",
        ),
        inputs=(
            positive("dry_solid_flow", "Flow of dry solid.", "kg/h", "L_s"),
            positive("solid_specific_heat", "Specific heat of the dry solid.", "J/(kg*K)", "c_s"),
            positive("inlet_moisture", "Moisture of the feed, kg of water per kg of dry solid.", "1", "X_1"),
            Param(
                "outlet_moisture", "Moisture of the product on the same basis.", unit="1", symbol="X_2", hard_min=0.0
            ),
            Param(
                "solid_inlet_temperature",
                "Temperature of the feed.",
                unit="degC",
                symbol="t_S1",
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param(
                "solid_outlet_temperature",
                "Temperature of the product.",
                unit="degC",
                symbol="t_S2",
                hard_min=0.0,
                hard_max=500.0,
            ),
            Param(
                "drying_temperature",
                "Temperature of the material while it dries, near the wet bulb temperature of the gas.",
                unit="degC",
                symbol="t_w",
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive("dry_gas_flow", "Flow of dry gas.", "kg/h", "G"),
            Param(
                "gas_inlet_temperature",
                "Temperature of the drying gas at its inlet.",
                unit="degC",
                symbol="t_G2",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "gas_inlet_humidity",
                "Water in the gas at its inlet, kg per kg of dry gas.",
                unit="1",
                symbol="W_2",
                hard_min=0.0,
                hard_max=5.0,
            ),
            positive("transfer_unit_length", "Length of one transfer unit, from mechanical/D-4202.", "m", "L_T"),
            positive("diameter", "Inside diameter of the shell, for the ratio.", "m", "D", required=False),
        ),
        outputs=(
            Output("length", "Length of the shell.", "m", "L"),
            Output("transfer_units", "Transfer units of all zones.", "1", "n_T"),
            Output("heating_units", "Those where the dry material heats up.", "1", "n_3"),
            Output("drying_units", "Those where the water evaporates.", "1", "n_2"),
            Output("preheating_units", "Those where the feed warms up.", "1", "n_1"),
            Output("gas_after_heating", "Gas temperature between heating and drying.", "degC", "t_B"),
            Output("gas_after_drying", "Gas temperature between drying and warming.", "degC", "t_A"),
            Output("gas_outlet_temperature", "Gas temperature at the outlet.", "degC", "t_G1"),
            Output("gas_outlet_humidity", "Water in the gas at the outlet.", "1", "W_1"),
            Output("evaporation", "Water evaporated.", "kg/h", "m_v"),
            Output("length_ratio", "Length over diameter.", "1", "R_L"),
        ),
        formulas=(
            "m_v = L_s·(X_1 − X_2), W_1 = W_2 + m_v/G",
            "h_S(X, t) = (c_s/1000 + 4.186·X)·t, h_G(t, W) = 1.006·t + W·(2501 + 1.86·t)",
            "h_G(t_B, W_2) = h_G(t_G2, W_2) − (L_s/G)·[h_S(X_2, t_S2) − h_S(X_2, t_w)]",
            "h_G(t_A, W_1) = h_G(t_B, W_2) − (L_s/G)·[h_S(X_2, t_w) − h_S(X_1, t_w)]",
            "h_G(t_G1, W_1) = h_G(t_A, W_1) − (L_s/G)·[h_S(X_1, t_w) − h_S(X_1, t_S1)]",
            "n_3 = (t_G2 − t_B)/Δt_3, n_2 = (t_B − t_A)/Δt_2, n_1 = (t_A − t_G1)/Δt_1, with the logarithmic mean differences to the material",
            "n_T = n_1 + n_2 + n_3, L = L_T·n_T, R_L = L/D",
        ),
        assumptions=(
            ("Gas and material flow against each other, and the shell loses no heat."),
            ("All water is unbound and evaporates in the middle zone at one temperature."),
        ),
        limitations=(
            ("Materials that hold their last water firmly need a test; the falling rate is not counted."),
            ("Heat losses of the shell cool the gas in addition; the margin for them is not included."),
        ),
        sources=(
            ROTARY_DRYER,
            ASHRAE,
        ),
        related=(
            "mechanical/D-4201",
            "mechanical/D-4202",
            "mechanical/D-4204",
            "mechanical/D-1004",
        ),
        formula=_formula,
    )
)
