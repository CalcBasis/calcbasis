"""mechanical/N-3208 — air of a boiler room and of its burners."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_BOILER

CALC_ID = "mechanical/N-3208"


_CHANGES = {
    "ground_floor_oil": (3.0, 6.0),
    "ground_floor_gas": (6.0, 12.0),
    "semi_basement": (6.0, 12.0),
    "basement": (12.0, 12.0),
}
_TABLE = {
    "grate": (1270.0, {150.0: 2210.0, 200.0: 2460.0, 250.0: 2800.0}),
    "oil_or_gas": (1000.0, {150.0: 1800.0, 200.0: 2000.0, 250.0: 2230.0}),
}


def _interpolate(points, x):
    keys = sorted(points)
    if x <= keys[0]:
        return points[keys[0]]
    if x >= keys[-1]:
        return points[keys[-1]]
    for index in range(len(keys) - 1):
        low, high = keys[index], keys[index + 1]
        if low <= x <= high:
            share = (x - low) / (high - low)
            return points[low] + share * (points[high] - points[low])
    return points[keys[-1]]


def _formula(v, ctx):
    normal, emergency = _CHANGES[v["place"]]
    volume, pressure = v["room_volume"], v["pressure"]
    air_per_unit, gas_points = _TABLE[v["boiler_type"]]
    rated_air = v["rated_air"] if v["rated_air"] is not None else air_per_unit * v["capacity"]
    rated_gas = (
        v["rated_flue_gas"]
        if v["rated_flue_gas"] is not None
        else _interpolate(gas_points, v["flue_temperature"]) * v["capacity"]
    )
    combustion = 1.1 * rated_air * (273.0 + v["air_temperature"]) / 273.0 * 101.32 / pressure
    flue = 1.1 * rated_gas * (273.0 + v["flue_temperature"]) / 273.0 * 101.32 / pressure
    if v["place"] == "basement":
        ctx.warn(
            "basement",
            "The clause gives no emergency rate for a boiler room in a basement; the normal 12 air changes an hour are reported for both.",
        )
    if not 150.0 <= v["flue_temperature"] <= 250.0 and v["rated_flue_gas"] is None:
        ctx.warn(
            "outside_table",
            "The flue temperature is outside the 150 °C to 250 °C of table 8.3.2-2, so the nearest column is used.",
        )
    return {
        "normal_exhaust": normal * volume,
        "emergency_exhaust": emergency * volume,
        "supply": normal * volume + combustion,
        "combustion_air": combustion,
        "flue_flow": flue,
        "fan_pressure": 1.2 * (v["grate_loss"] + v["duct_loss"]) * 101.32 / pressure,
        "normal_changes": normal,
        "emergency_changes": emergency,
        "rated_air_used": rated_air,
    }


register(
    Calculation(
        id=CALC_ID,
        name=("Ventilation of a boiler room and the air its burners need, with the draught fans (technical measures)"),
        version="1.0.0",
        summary=(
            "Air of a boiler room after clause 4.4.4 and clause 8.3.2 of the technical measures: the air changes "
            "that belong to the fuel and to where the room is, the air the burners need, the supply that is the "
            "exhaust and the combustion air together, and the flow and the pressure of the forced and the induced "
            "draught fan with the corrections for the temperature and for the pressure of the place."
        ),
        keywords=(
            "boiler room ventilation",
            "combustion air",
            "forced draught fan",
            "induced draught fan",
            "air changes of a boiler room",
            "锅炉房通风",
            "燃烧空气量",
            "鼓风机风量",
            "引风机风量",
            "事故通风",
        ),
        inputs=(
            Param(
                "place",
                "Where the boiler room is and what it burns, which decides the air changes of clause 4.4.4.",
                kind="choice",
                choices=["ground_floor_oil", "ground_floor_gas", "semi_basement", "basement"],
                default="ground_floor_gas",
                default_reason="a gas fired boiler room on the ground floor",
            ),
            Param(
                "room_volume",
                "Volume of the boiler room.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "capacity",
                "Rated output of the boilers in the room: the steam in t/h, or the heat in units of 0.7 MW, as table 8.3.2-2 counts it.",
                unit="1",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "boiler_type",
                "Kind of boiler, for the air and the flue gas that table 8.3.2-2 gives for each t/h of steam or each 0.7 MW of heat.",
                kind="choice",
                choices=["grate", "oil_or_gas"],
                default="oil_or_gas",
                default_reason="a boiler that burns oil or gas",
            ),
            Param(
                "rated_air",
                "Air the maker gives for the boilers at the rated condition, which takes the place of table 8.3.2-2.",
                unit="m**3/h",
                symbol="V_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "rated_flue_gas",
                "Flue gas the maker gives for the boilers at the rated condition.",
                unit="m**3/h",
                symbol="V_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_temperature",
                "Temperature of the air that goes to the burners.",
                unit="degC",
                symbol="t_k",
                hard_min=-40.0,
                hard_max=60.0,
                default=20.0,
                default_reason="air from inside the room",
            ),
            Param(
                "flue_temperature",
                "Temperature of the flue gas that leaves. Table 8.3.2-2 holds flows for 150 °C, 200 °C and 250 °C.",
                unit="degC",
                symbol="t_py",
                hard_min=50.0,
                hard_max=400.0,
                default=200.0,
                default_reason="the middle column of table 8.3.2-2",
            ),
            Param(
                "pressure",
                "Air pressure of the place. 101.32 kPa is sea level; it falls with the height above it.",
                unit="kPa",
                symbol="b",
                hard_min=50.0,
                hard_max=110.0,
                default=101.32,
                default_reason="sea level",
            ),
            Param(
                "grate_loss",
                "Resistance of the grate or of the burner, for the pressure of the forced draught fan.",
                unit="Pa",
                symbol="Δh_1",
                hard_min=0.0,
                hard_max=10000.0,
                default=800.0,
                default_reason="a usual burner",
            ),
            Param(
                "duct_loss",
                "Resistance of the air duct.",
                unit="Pa",
                symbol="Δh_2",
                hard_min=0.0,
                hard_max=10000.0,
                default=300.0,
                default_reason="a short duct",
            ),
        ),
        outputs=(
            Output("normal_exhaust", "Exhaust air of the room in normal running.", "m**3/h", "L_n"),
            Output("emergency_exhaust", "Exhaust air of the room in an emergency.", "m**3/h", "L_e"),
            Output("supply", "Supply air: the exhaust and the air the burners need together.", "m**3/h", "L_s"),
            Output(
                "combustion_air",
                "Air the burners need, at the temperature and the pressure of the place.",
                "m**3/h",
                "Q_g",
            ),
            Output("flue_flow", "Flue gas the induced draught fan carries.", "m**3/h", "Q_y"),
            Output("fan_pressure", "Pressure of the forced draught fan.", "Pa", "H_g"),
            Output("normal_changes", "Air changes of the room in normal running.", "1/h", "n_n"),
            Output("emergency_changes", "Air changes of the room in an emergency.", "1/h", "n_e"),
            Output("rated_air_used", "Air at the rated condition that the flow was worked out from.", "m**3/h", "V_r"),
        ),
        formulas=(
            "L_n = n_n·V, L_e = n_e·V, with the air changes of clause 4.4.4",
            "L_s = L_n + Q_g",
            "Q_g = 1.1·V_g·(273 + t_k)/273·101.32/b",
            "Q_y = 1.1·V_y·(273 + t_py)/273·101.32/b",
            "H_g = 1.2·(Δh_1 + Δh_2)·101.32/b",
        ),
        assumptions=(
            (
                "The air changes of clause 4.4.4 are the least the room needs. A room that gives off much heat may "
                "need more, worked out from the heat balance."
            ),
            "The 1.1 on the flow and the 1.2 on the pressure are the margins the clause asks for.",
            (
                "Table 8.3.2-2 counts the air and the flue gas for each t/h of steam or each 0.7 MW of heat, with an "
                "excess air factor of 1.3 to 1.4 at the furnace for a grate boiler and 1.05 to 1.10 for one that "
                "burns oil or gas."
            ),
        ),
        limitations=(
            (
                "The numbers of table 8.3.2-2 are an estimate for when the maker gives nothing. Where the maker gives "
                "the air and the flue gas, those are used instead."
            ),
            (
                "Only the normal and the emergency air changes of a boiler room are here. The oil store, the oil pump "
                "room, the day tank room and the gas metering room have their own rates in the same clause."
            ),
            (
                "The emergency ventilation has to start from the gas alarm at a quarter of the lower explosive limit, "
                "and its fan has to be of a kind that cannot spark. That is a rule of the clause, not a number this "
                "calculation can check."
            ),
            (
                "The pressure of the induced draught fan needs the resistance of the boiler, of the cleaning plant "
                "and of the flue, and the draught of the chimney. They are not inputs here; use the formula of the "
                "clause with them."
            ),
        ),
        sources=(MEASURES_BOILER,),
        related=(
            "mechanical/N-3207",
            "mechanical/N-3113",
            "mechanical/N-3001",
            "mechanical/Q-1001",
        ),
        formula=_formula,
    )
)
