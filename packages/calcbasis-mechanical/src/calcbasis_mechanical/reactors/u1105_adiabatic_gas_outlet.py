"""mechanical/U-1105 — adiabatic outlet temperature of a gas reaction."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ZERO, bisect, scope_error, temperature
from ._thermo import HIGH, LOW, NASA, check_temperature, enthalpy, reaction_enthalpy, reaction_rows, species_params

CALC_ID = "mechanical/U-1105"


def _formula(v, ctx):
    rows = reaction_rows(CALC_ID, v, 8)
    t0 = v["inlet_temperature"] + ZERO
    check_temperature(CALC_ID, t0)
    feed = {name: v[f"feed_{i}"] for i, name, _ in rows}
    first, name, nu = rows[0]
    if first != 1 or nu >= 0.0 or feed[name] <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: gas 1 must be used in the reaction and be in the feed.",
            hint="Put the gas that the conversion refers to first.",
        )
    most = min(feed[n] / -c for _, n, c in rows if c < 0.0) * -nu / feed[name]
    if v["conversion"] > most * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: another gas runs out at a conversion of {most:.4g}.",
            hint="Lower the conversion or feed more of the other gas.",
        )
    extent = v["conversion"] * feed[name] / -nu
    after = {n: max(feed[n] + c * extent, 0.0) for _, n, c in rows}
    target = sum(f * enthalpy(n, t0) for n, f in feed.items()) - 3600.0 * v["heat_removed"]

    def miss(t):
        return sum(f * enthalpy(n, t) for n, f in after.items()) - target

    if miss(LOW) > 0.0 or miss(HIGH) < 0.0:
        raise scope_error(CALC_ID, "the outlet temperature lies outside 200 K to 6000 K.", "Check feed and conversion.")
    t1 = bisect(miss, LOW, HIGH)
    heat = reaction_enthalpy(rows, t0)
    return {
        "outlet_temperature": t1 - ZERO,
        "temperature_rise": t1 - t0,
        "heat_released": -extent * heat / 3600.0,
        "reaction_heat": heat / -nu / 1000.0,
        "flow_out": sum(after.values()),
        "conversion_max": min(most, 1.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic outlet temperature of a gas reaction",
        version="1.0.0",
        summary=(
            "Outlet temperature and temperature rise of a gas-phase reactor from the feed, the equation and the "
            "conversion, by an enthalpy balance with heat capacities that change with the temperature; heat can "
            "also be removed or added."
        ),
        keywords=(
            "adiabatic temperature rise gas",
            "adiabatic reactor outlet temperature",
            "enthalpy balance reactor",
            "catalyst bed temperature rise",
            "heat released gas reaction",
            "绝热温升",
            "绝热出口温度",
            "焓平衡",
            "催化床层温升",
            "气相反应热平衡",
        ),
        inputs=(
            *species_params(8, 2, amount=True),
            Param(
                "conversion",
                "Conversion of gas 1, which must be used in the reaction.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_max=1.0,
            ),
            temperature("inlet_temperature", "Temperature of the feed.", "t_0"),
            Param(
                "heat_removed",
                "Heat taken out by cooling; negative if heat is added.",
                unit="kW",
                symbol="Q_c",
                required=False,
                default=0.0,
                default_reason="adiabatic",
            ),
        ),
        outputs=(
            Output("outlet_temperature", "Outlet temperature.", "degC", "t_1"),
            Output("temperature_rise", "Temperature rise.", "delta_degC", "Δ t"),
            Output("heat_released", "Heat released by the reaction at the temperature of the feed.", "kW", "Q_r"),
            Output(
                "reaction_heat", "Heat of reaction per mole of gas 1 at the temperature of the feed.", "kJ/mol", "Δ H_A"
            ),
            Output("flow_out", "Flow of all gases at the outlet.", "kmol/h", "F_t"),
            Output("conversion_max", "Highest conversion that the feed allows.", "1", "X_m"),
        ),
        formulas=(
            "ξ = X·F_1/|ν_1|, F_i,out = F_i + ν_i·ξ",
            "ΣF_i·H_i(T_0) = ΣF_i,out·H_i(T_1) + 3600·Q_c",
            "Q_r = −ξ·Σν_i·H_i(T_0)/3600",
        ),
        assumptions=(
            "Ideal gases: heat capacity, enthalpy and entropy of each gas do not depend on the pressure.",
            "One reaction, no loss of heat other than the heat removed.",
        ),
        limitations=(
            (
                "At high pressure real gases deviate; near the dew point or above about 10 bar with polar gases check "
                "with an equation of state."
            ),
            "Only the gases of the list are known, between 200 K and 6000 K.",
            (
                "The conversion is an input. Whether the equilibrium allows it at the outlet temperature is shown by "
                "mechanical/U-1205 or, for shift, by mechanical/U-1207."
            ),
        ),
        sources=(NASA,),
        related=(
            "mechanical/U-1101",
            "mechanical/U-1106",
            "mechanical/U-1205",
            "mechanical/U-5101",
        ),
        formula=_formula,
    )
)
