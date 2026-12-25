"""mechanical/H-8105 — fuel saved by preheated combustion air."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._combustion import (
    AIR,
    DOE_HEATING,
    FUEL,
    NASA_GAS,
    OXYGEN_READING,
    STOICHIOMETRY,
    Combustion,
    excess,
    heat_of,
    need_warm,
)
from ._common import positive, scope_error, temperature

CALC_ID = "mechanical/H-8105"


def _formula(v, ctx):
    fire = Combustion(CALC_ID, v)
    e = fire.excess_from(v)
    flue, cold = v["flue_temperature"], v["air_in"]
    if (v["preheated_to"] is None) == (v["effectiveness"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: give preheated_to or effectiveness.", hint="Give one of the two.")
    if flue <= cold:
        raise scope_error(CALC_ID, "the flue gas is not hotter than the air.", "Check the temperatures.")
    hot = v["preheated_to"] if v["preheated_to"] is not None else cold + v["effectiveness"] * (flue - cold)
    for name, t in (("flue_temperature", flue), ("air_in", cold), ("preheated_to", hot)):
        need_warm(CALC_ID, name, t)
    if not cold <= hot <= flue:
        raise scope_error(CALC_ID, "the air cannot pass the temperature of the flue gas.", "Check preheated_to.")
    before, after = (fire.available(e, flue, t) / fire.lower for t in (cold, hot))
    if before <= 0.0:
        raise scope_error(
            CALC_ID, "without preheating no heat is left in the furnace.", "There is nothing to compare with."
        )
    saving = 1.0 - before / after
    power = v["fuel_power"] * (1.0 - saving)
    gained = fire.air(e) * (heat_of(AIR, hot) - heat_of(AIR, cold))
    gas = fire.flue(e)
    rest = heat_of(gas, flue) - gained
    low, high = -60.0, flue
    if rest < heat_of(gas, cold):
        raise scope_error(CALC_ID, "the flue gas does not hold this much heat.", "Lower preheated_to.")
    for _ in range(100):
        middle = (low + high) / 2.0
        low, high = (middle, high) if heat_of(gas, middle) < rest else (low, middle)
    out = {
        "fuel_saving": saving,
        "fuel_power_after": power,
        "air_temperature_used": hot,
        "effectiveness_used": (hot - cold) / (flue - cold),
        "heat_exchanged": power * gained / fire.lower,
        "flue_after": (low + high) / 2.0,
        "available_before": before,
        "available_after": after,
    }
    if v["hours"] is not None:
        out["yearly_saving"] = v["fuel_power"] * saving * v["hours"] * 3.6e-3
        if v["fuel_price"] is not None:
            out["money_saved"] = out["yearly_saving"] * v["fuel_price"]
            if v["cost"] is not None and out["money_saved"] > 0.0:
                out["payback"] = v["cost"] / out["money_saved"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fuel saved by preheating the combustion air (recuperator, regenerator)",
        version="1.0.0",
        summary=(
            "Fuel that a furnace saves when its combustion air is heated by the flue gas, from the air "
            "temperature or the effectiveness of the recuperator, with the heat exchanged, the flue temperature "
            "behind it and the time to pay back."
        ),
        keywords=(
            "preheated combustion air savings",
            "recuperator fuel saving",
            "regenerative burner saving",
            "air preheater energy saving",
            "recuperator effectiveness",
            "空气预热节能",
            "助燃空气预热",
            "换热器节能率",
            "蓄热式燃烧节能",
            "空气预热器节油",
        ),
        inputs=(
            *FUEL,
            positive("fuel_power", "Fuel power without preheated air, by the lower heating value.", "kW", "P_0"),
            temperature("flue_temperature", "Temperature of the flue gas as it leaves the furnace.", "t_g"),
            excess(required=False),
            OXYGEN_READING,
            temperature(
                "air_in",
                "Temperature of the air before it is heated.",
                "t_0",
                default=25.0,
                default_reason="air of the room",
            ),
            temperature("preheated_to", "Temperature of the air at the burner.", "t_c", required=False),
            Param(
                "effectiveness",
                "Rise of the air over the largest possible, in place of preheated_to.",
                unit="1",
                symbol="ε_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive("hours", "Hours of running per year.", "hour", "τ", hard_max=8784.0, required=False),
            Param(
                "fuel_price",
                "Price of the fuel heat, by the lower heating value, in any currency.",
                unit="1/GJ",
                symbol="c_f",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "cost",
                "Cost of the equipment, in the same currency.",
                unit="1",
                symbol="C",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("fuel_saving", "Share of the fuel saved.", "1", "x_s"),
            Output("fuel_power_after", "Fuel power with preheated air.", "kW", "P_1"),
            Output("air_temperature_used", "Temperature of the air at the burner.", "degC", "t_u"),
            Output("effectiveness_used", "Effectiveness of the exchanger.", "1", "ε_u"),
            Output("heat_exchanged", "Heat that the air takes up.", "kW", "Q"),
            Output("flue_after", "Flue gas temperature behind the exchanger.", "degC", "t_2"),
            Output("available_before", "Available heat over the lower heating value without preheating.", "1", "η_0"),
            Output("available_after", "The same with preheating.", "1", "η_1"),
            Output("yearly_saving", "Fuel heat saved per year.", "GJ", "E"),
            Output("money_saved", "Money saved per year.", "1", "S"),
            Output("payback", "Years to pay back.", "year", "T_p"),
        ),
        formulas=(
            "η(t) = (H_u + n_a·i_a(t) − Σ n_j·i_j(t_g))/H_u, as in mechanical/H-8104",
            "t_u = t_c, or t_0 + ε_a·(t_g − t_0)",
            "x_s = 1 − η(t_0)/η(t_u), P_1 = P_0·(1 − x_s)",
            "Q = P_1/H_u·n_a·(i_a(t_u) − i_a(t_0))",
            "Σ n_j·i_j(t_2) = Σ n_j·i_j(t_g) − n_a·(i_a(t_u) − i_a(t_0))",
            "E = P_0·x_s·τ, S = c_f·E, T_p = C/S",
        ),
        assumptions=(
            "The furnace needs the same net heat, and the flue gas leaves it at the same temperature as before.",
            "The exchanger loses no heat, and all flue gas passes it.",
            "The air is dry and the fuel enters at 25 °C; complete combustion, no soot and no carbon monoxide.",
        ),
        limitations=(
            "Above about 1700 °C the gases split up, which is why the flue temperature ends there.",
            "A hotter flame makes more nitrogen oxides, and burners, valves and ducts have to stand the hot air.",
            "Hotter flames often let the flue gas leave a little cooler or the output rise; that is not counted.",
        ),
        sources=(
            STOICHIOMETRY,
            NASA_GAS,
            DOE_HEATING,
        ),
        related=(
            "mechanical/H-8104",
            "mechanical/H-8103",
            "mechanical/V-9006",
        ),
        formula=_formula,
    )
)
