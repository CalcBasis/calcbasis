"""mechanical/N-6108 — underfloor air supply."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_AIR, MEASURES_FLOOR, scope_error
from ._smoke import AIR

CALC_ID = "mechanical/N-6108"


def _formula(v, ctx):
    room, outlet, heat = v["zone_temperature"], v["outlet_temperature"], 1.01 * v["air_density"]
    if outlet >= room:
        raise scope_error(CALC_ID, "the supply air is not colder than the occupied zone.", "Check the temperatures.")
    flow = 3.6 * v["zone_load"] / (heat * (room - outlet))
    rise = v["rise_per_metre"] * v["plenum_distance"]
    out = {
        "flow": flow,
        "return_temperature": room + 3.6 * v["upper_load"] / (heat * flow),
        "plenum_temperature": outlet - rise,
        "plenum_rise": rise,
    }
    if out["return_temperature"] > 60.0:
        raise scope_error(CALC_ID, "the return air would be above 60 °C.", "Check how the load is split.")
    if v["floor_area"] is not None:
        out["specific_flow"] = flow / v["floor_area"]
    if v["plenum_distance"] > 18.0:
        ctx.warn("long_plenum", "The way in the plenum should not be longer than 18 m.")
    if out["plenum_temperature"] < 16.0 - 1e-9:
        ctx.warn("cold_plenum", "The air would have to enter below 16 °C: shorten the way or add inlets.")
    if outlet < 17.0 - 1e-9:
        ctx.warn("cold_outlet", "The measures ask for 17 to 18 °C at the outlets.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Underfloor air supply: air flow, plenum and return temperature",
        version="1.0.0",
        summary=(
            "Supply air of a room with floor outlets from the sensible load of the occupied zone, the temperature "
            "of the return air above it, and the temperature that must enter the floor plenum, after the Chinese "
            "technical measures of 2009."
        ),
        keywords=(
            "underfloor air distribution",
            "UFAD",
            "raised floor supply",
            "floor plenum",
            "return air temperature",
            "floor diffuser",
            "地板送风",
            "架空地板",
            "地板静压箱",
            "下送风",
            "地板送风量",
        ),
        inputs=(
            Param(
                "zone_load",
                "Sensible cooling load of the occupied zone.",
                unit="W",
                symbol="Q_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_load",
                "Sensible cooling load above the occupied zone.",
                unit="W",
                symbol="Q_f",
                hard_min=0.0,
                default=0.0,
                default_reason="all heat in the occupied zone",
            ),
            Param(
                "zone_temperature",
                "Mean temperature of the occupied zone.",
                unit="degC",
                symbol="t_n",
                hard_min=10.0,
                hard_max=35.0,
            ),
            Param(
                "outlet_temperature",
                "Temperature of the air at the floor outlets.",
                unit="degC",
                symbol="t_o",
                hard_min=10.0,
                hard_max=30.0,
                default=17.0,
                default_reason="lower end of 17 to 18 °C in the measures",
            ),
            Param(
                "plenum_distance",
                "Distance from the inlet of the plenum to the last outlet.",
                unit="m",
                symbol="l_p",
                hard_min=0.0,
                default=0.0,
                default_reason="no warming in the plenum",
            ),
            Param(
                "rise_per_metre",
                "Warming of the air in the plenum per metre: 0.1 to 0.3 K/m.",
                unit="K/m",
                symbol="g_p",
                hard_min=0.0,
                hard_max=1.0,
                soft_min=0.1,
                soft_max=0.3,
                range_reason="range of the measures",
                default=0.3,
                default_reason="safe side",
            ),
            Param(
                "floor_area",
                "Floor area.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            AIR,
        ),
        outputs=(
            Output("flow", "Supply air.", "m**3/h", "V"),
            Output("return_temperature", "Temperature of the return air.", "degC", "t_h"),
            Output("plenum_temperature", "Temperature that must enter the plenum.", "degC", "t_p"),
            Output("plenum_rise", "Warming in the plenum.", "delta_degC", "Δt_p"),
            Output("specific_flow", "Supply air per floor area.", "m**3/(h*m**2)", "q_f"),
        ),
        formulas=(
            "V = 3.6·Q_z/(c_p·ρ·(t_n − t_o)), c_p = 1.01 kJ/(kg·K)",
            "t_h = t_n + 3.6·Q_f/(c_p·ρ·V)",
            "Δt_p = g_p·l_p",
            "t_p = t_o − Δt_p",
            "q_f = V/A_f",
        ),
        assumptions=(
            "Only the heat of the occupied zone counts for the supply air; the rest rises to the return air.",
            "The last outlet, with the longest way in the plenum, sets the temperature.",
        ),
        limitations=(
            "The way in the plenum should not be longer than 18 m.",
            (
                "The air should enter the plenum with 16 to 18 °C and leave the outlets with 17 to 18 °C; GB 50736 "
                "asks for at least 16 °C."
            ),
            "Outlets near the inlet blow colder air than the last one.",
            "Keep the difference between head and feet within 3 °C.",
        ),
        sources=(
            MEASURES_FLOOR,
            GB_50736_AIR,
        ),
        related=(
            "mechanical/N-6107",
            "mechanical/N-6104",
        ),
        formula=_formula,
    )
)
