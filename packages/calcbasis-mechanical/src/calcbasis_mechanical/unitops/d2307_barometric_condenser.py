"""mechanical/D-2307 — cooling water of a direct contact (barometric) condenser."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, IF97, WATER_HEAT, boiling_temperature, latent_heat, positive, scope_error

CALC_ID = "mechanical/D-2307"


def _formula(v, ctx):
    condensing = boiling_temperature(CALC_ID, v["absolute_pressure"])
    warm = condensing - v["approach"]
    cold = v["water_temperature"]
    if warm <= cold:
        raise scope_error(
            CALC_ID,
            f"the water would have to leave at {warm:.4g} °C but enters at {cold:.4g} °C.",
            "Use colder water, a smaller approach or a higher pressure.",
        )
    vapor = v["vapor_flow"]
    heat = latent_heat(condensing) + WATER_HEAT * v["approach"]
    water = vapor * heat / (WATER_HEAT * (warm - cold))
    if v["approach"] < 2.0:
        ctx.warn(
            "small_approach", "An approach below 2 °C is hard to reach when gases that do not condense are present."
        )
    return {
        "condensing_temperature": condensing,
        "outlet_temperature": warm,
        "cooling_water": water,
        "water_ratio": water / vapor,
        "heat_duty": vapor * heat / 3600.0,
        "leg_flow": water + vapor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling water of a barometric condenser",
        version="1.0.0",
        summary=(
            "Cooling water that a direct contact condenser needs to condense the vapour of an evaporator at a "
            "given vacuum, with the outlet temperature, the heat and the flow in the barometric leg."
        ),
        keywords=(
            "barometric condenser",
            "direct contact condenser",
            "jet condenser",
            "cooling water vacuum evaporator",
            "condenser duty",
            "混合式冷凝器",
            "大气腿冷凝器",
            "冷却水量",
            "真空蒸发",
            "直接接触冷凝",
        ),
        inputs=(
            positive("vapor_flow", "Vapour to condense.", "kg/h", "V"),
            positive(
                "absolute_pressure",
                "Absolute pressure of the vapour in the condenser. With air in the vapour give the partial pressure of the vapour.",
                "kPa",
                "p",
            ),
            Param(
                "water_temperature",
                "Temperature of the cooling water at the inlet.",
                unit="degC",
                symbol="t_c",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "approach",
                "Condensing temperature minus outlet temperature of the water.",
                unit="delta_degC",
                symbol="Δt_a",
                required=False,
                default=3.0,
                default_reason="a common first value; ask the maker",
                hard_min=0.0,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("cooling_water", "Cooling water needed.", "kg/h", "m_c"),
            Output("outlet_temperature", "Temperature of the water in the leg.", "degC", "t_o"),
            Output("condensing_temperature", "Boiling temperature at the pressure.", "degC", "t_s"),
            Output("water_ratio", "Cooling water per kg of vapour.", "1", "R_w"),
            Output("heat_duty", "Heat taken up by the water.", "kW", "q"),
            Output("leg_flow", "Water and condensate that run down the leg.", "kg/h", "m_l"),
        ),
        formulas=(
            "t_s = t_sat(p), t_o = t_s − Δt_a",
            "m_c = V·[r(t_s) + 4.186·Δt_a]/[4.186·(t_o − t_c)]",
            "R_w = m_c/V, m_l = m_c + V",
            "q = V·[r(t_s) + 4.186·Δt_a]/3600",
        ),
        assumptions=(
            ("The vapour is saturated and condenses completely."),
            ("Liquid water carries 4.186 kJ/(kg·K) above 0 °C."),
        ),
        limitations=(
            ("Air that leaks in lowers the partial pressure of the vapour and the condensing temperature."),
            ("The vapour that leaves with the air follows from mechanical/D-2309."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2308",
            "mechanical/D-2309",
        ),
        formula=_formula,
    )
)
