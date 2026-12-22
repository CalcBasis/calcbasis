"""mechanical/F-9006 — temperature of air when a tank is filled or emptied."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR, gauge
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9006"

KAPPA = 1.4

TANK_HEAT = Source(
    title="CalcBasis derivation: energy balance of a tank without heat exchange",
    license_status="own_derivation",
    note="Air flowing in brings its enthalpy with it; the air that stays in an emptying tank expands along the "
    "isentrope.",
)


def _temperature(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description,
        unit="degC",
        symbol=symbol,
        hard_min=-KELVIN,
        hard_min_exclusive=True,
        soft_min=-40.0,
        soft_max=80.0,
        range_reason="usual limits of compressed air systems; check the unit",
        **kwargs,
    )


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    p1, p2 = v["start_pressure"] + patm, v["end_pressure"] + patm
    room = v["room_temperature"] + KELVIN
    supply = room if v["supply_temperature"] is None else v["supply_temperature"] + KELVIN
    if p2 >= p1:
        # m₂/m₁ from energy: p₂ − p₁ = κ·R·T_s·(m₂ − m₁)/V
        ratio = 1.0 + (p2 / p1 - 1.0) * room / (KAPPA * supply)
        temperature = room * (p2 / p1) / ratio
    else:
        temperature = room * (p2 / p1) ** ((KAPPA - 1.0) / KAPPA)
        ratio = p2 / p1 * room / temperature
    settled = p2 * room / temperature
    out = {
        "end_temperature": temperature - KELVIN,
        "settled_pressure": settled - patm,
        "pressure_change": settled - p2,
        "mass_ratio": ratio,
    }
    if v["tank_volume"] is not None:
        start = p1 * 1e5 * v["tank_volume"] / 1000.0 * M_AIR / (GAS_CONSTANT * room)
        out["air_moved"] = 1000.0 * abs(ratio - 1.0) * start
    if temperature < 273.15:
        ctx.warn("freezing", "The air gets colder than 0 °C: water in it can freeze in valves and silencers.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of an air tank after fast filling or emptying",
        version="1.0.0",
        summary=(
            "How hot the air in a tank gets when it is filled fast and how cold when it is emptied fast, and the "
            "pressure it settles at once the temperature has evened out again."
        ),
        keywords=(
            "tank filling temperature",
            "air gets hot when filling",
            "blowdown temperature",
            "pressure settles after filling",
            "adiabatic filling",
            "充气温升",
            "放气降温",
            "快速充气温度",
            "充气后压力回落",
            "绝热充气",
        ),
        inputs=(
            gauge("start_pressure", "Pressure in the tank before.", "p_1"),
            gauge(
                "end_pressure",
                "Pressure at the moment the valve closes. Above the start pressure the tank is filled, "
                "below it is emptied.",
                "p_2",
            ),
            _temperature(
                "room_temperature",
                "Temperature of the tank and its air before, and long after.",
                "T_1",
                required=False,
                default=20.0,
                default_reason="usual room",
            ),
            _temperature(
                "supply_temperature",
                "Temperature of the air that flows in, if it is not that of the room.",
                "T_s",
                required=False,
            ),
            positive("tank_volume", "Volume of the tank, to get the mass of air.", "L", "V", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("end_temperature", "Temperature of the air when the valve closes.", "degC", "T_2"),
            Output("settled_pressure", "Pressure once the air is back at room temperature.", "bar", "p_3"),
            Output("pressure_change", "Change of the pressure while the temperature evens out.", "bar", "Δp"),
            Output("mass_ratio", "Mass of air after over before.", "1", "r_m"),
            Output("air_moved", "Mass of air that flowed in or out.", "g", "Δm"),
        ),
        formulas=(
            "P_i = p_i + p_atm",
            "fill: r_m = 1 + (P_2/P_1 − 1)·T_1/(1.4·T_s), T_2 = T_1·(P_2/P_1)/r_m",
            "empty: T_2 = T_1·(P_2/P_1)^(0.4/1.4), r_m = (P_2/P_1)^(1/1.4)",
            "P_3 = P_2·T_1/T_2, Δp = P_3 − P_2",
            "Δm = |r_m − 1|·P_1·V·M/(R·T_1)",
        ),
        assumptions=(
            ("No heat passes to the wall while the air flows: the limit of very fast filling and emptying."),
            ("Dry air as an ideal gas, evenly mixed in the tank."),
        ),
        limitations=(
            ("Real tanks give off heat at once, so temperatures and the pressure change stay below these values."),
            ("Water vapour that condenses or freezes gives off heat too; it is left out."),
        ),
        sources=(TANK_HEAT,),
        related=(
            "mechanical/F-9210",
            "mechanical/F-9303",
            "mechanical/F-9001",
            "mechanical/F-9308",
        ),
        formula=_formula,
    )
)
