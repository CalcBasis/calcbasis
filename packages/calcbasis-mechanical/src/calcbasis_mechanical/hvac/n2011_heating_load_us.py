"""mechanical/N-2011 — heating load of a building, steady state."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_CLTD, missing, scope_error

CALC_ID = "mechanical/N-2011"


def _formula(v, ctx):
    swing = v["room_temperature"] - v["outdoor_temperature"]
    if swing <= 0.0:
        raise scope_error(CALC_ID, "it is not colder outside.", "The room must be warmer than the outdoor air.")
    rows = v["parts"]
    conductance = sum(r["transmittance"] * r["area"] * r["temperature_factor"] for r in rows)
    if v["infiltration"] is not None and v["air_changes"] is not None:
        raise scope_error(CALC_ID, "the leaking air is given twice.", "Give infiltration or air_changes, not both.")
    if v["air_changes"] is not None:
        if v["volume"] is None:
            raise missing(CALC_ID, "the volume is needed for the air changes.", "Give volume.")
        leak = v["air_changes"] * v["volume"]
    elif v["infiltration"] is not None:
        leak = v["infiltration"]
    else:
        raise missing(CALC_ID, "the leaking air is not given.", "Give infiltration or air_changes with volume.")
    wet = v["indoor_humidity"] is not None and v["outdoor_humidity"] is not None
    if (v["indoor_humidity"] is None) != (v["outdoor_humidity"] is None):
        raise missing(CALC_ID, "only one humidity is given.", "Give both humidities or neither.")
    rise = v["indoor_humidity"] - v["outdoor_humidity"] if wet else 0.0
    if wet and rise < 0.0:
        ctx.warn("drier_inside", "The outdoor air holds more water than the room. The latent part is negative.")

    def parts_of(flow):
        mass = v["air_density"] * flow / 3600.0
        return 1000.0 * mass * v["air_heat"] * swing, 1000.0 * mass * v["latent_heat"] * rise

    leak_s, leak_l = parts_of(leak)
    vent_s, vent_l = parts_of(v["ventilation"])
    fabric = conductance * swing
    sensible = fabric + leak_s + vent_s
    latent = leak_l + vent_l
    load = sensible + latent
    out = {
        "fabric": fabric,
        "infiltration_sensible": leak_s,
        "infiltration_latent": leak_l,
        "ventilation_sensible": vent_s,
        "ventilation_latent": vent_l,
        "sensible": sensible,
        "latent": latent,
        "load": load,
        "design_load": v["safety"] * load,
        "conductance": load / swing,
        "infiltration_flow": leak,
        "balance_temperature": v["room_temperature"],
    }
    if v["floor_area"] is not None:
        out["load_per_area"] = v["safety"] * load / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heating load of a building: fabric, infiltration and ventilation at steady state",
        version="1.0.0",
        summary=(
            "Heat a building needs on the design day when the inside heat is left out of account: through the "
            "walls, roof, glass and floor with the design temperature difference, and for the air that leaks in "
            "and the air that is brought in."
        ),
        keywords=(
            "steady state heating load",
            "design heating load",
            "fabric heat loss",
            "infiltration heating load",
            "ventilation heating load",
            "heating load summary",
            "供暖热负荷汇总",
            "稳态热负荷",
            "渗透耗热量",
            "新风耗热量",
            "围护结构耗热量",
        ),
        inputs=(
            Param(
                "parts",
                "Walls, roof, glass, doors and floor that lose heat.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "transmittance",
                        "Heat transfer coefficient (U value) of the part.",
                        unit="W/(m**2*K)",
                        symbol="U",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("area", "Area of the part.", unit="m**2", symbol="A", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "temperature_factor",
                        "Share of the full temperature difference that this part really sees: 1.0 against outdoor air, less against an unheated space or the ground.",
                        symbol="f",
                        hard_min=0.0,
                        hard_max=1.0,
                        default=1.0,
                        default_reason="the part faces outdoor air",
                    ),
                ),
            ),
            Param(
                "room_temperature", "Design temperature inside.", unit="degC", symbol="t_i", hard_min=0.0, hard_max=40.0
            ),
            Param(
                "outdoor_temperature",
                "Design temperature outdoors for heating.",
                unit="degC",
                symbol="t_o",
                hard_min=-60.0,
                hard_max=25.0,
            ),
            Param(
                "infiltration",
                "Outdoor air that leaks in through gaps. Give this or air_changes.",
                unit="m**3/h",
                symbol="V_inf",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "air_changes",
                "Air changes an hour of the leaking air, with the volume of the room. 0.2 for a modern tight building, 0.5 for a tight one, up to 2.0 for a loose and poorly sealed one.",
                unit="1/h",
                symbol="ACH",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "volume",
                "Gross volume of the heated space, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "ventilation",
                "Outdoor air that the system brings in on purpose.",
                unit="m**3/h",
                symbol="V_vent",
                hard_min=0.0,
                default=0.0,
                default_reason="no mechanical ventilation",
            ),
            Param(
                "indoor_humidity",
                "Humidity ratio inside, for the latent part of the heating. Leave both humidities out for a sensible load only.",
                unit="kg/kg",
                symbol="W_i",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "outdoor_humidity", "Humidity ratio outdoors.", unit="kg/kg", symbol="W_o", hard_min=0.0, required=False
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ_a",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "air_heat",
                "Specific heat of the moist air.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.3,
                default=1.02,
                default_reason="moist air at the usual indoor humidity",
            ),
            Param(
                "latent_heat",
                "Latent heat of water at about room temperature.",
                unit="kJ/kg",
                symbol="h_fg",
                hard_min=2200.0,
                hard_max=2600.0,
                default=2450.0,
                default_reason="water at about 20 °C",
            ),
            Param(
                "safety",
                "Safety factor on the whole load, for what the method leaves out.",
                symbol="k",
                hard_min=1.0,
                hard_max=1.5,
                default=1.0,
                default_reason="no safety added",
            ),
            Param(
                "floor_area",
                "Floor area, for the load per area.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("fabric", "Heat lost through the parts.", "W", "Q_f"),
            Output("infiltration_sensible", "Sensible heat for the air that leaks in.", "W", "Q_si"),
            Output("infiltration_latent", "Latent heat for the air that leaks in.", "W", "Q_li"),
            Output("ventilation_sensible", "Sensible heat for the air brought in.", "W", "Q_sv"),
            Output("ventilation_latent", "Latent heat for the air brought in.", "W", "Q_lv"),
            Output("sensible", "Sensible heat in all.", "W", "Q_s"),
            Output("latent", "Latent heat in all.", "W", "Q_l"),
            Output("load", "Heating load before the safety factor.", "W", "Q"),
            Output("design_load", "Heating load with the safety factor.", "W", "Q_d"),
            Output("load_per_area", "Design load per m² of floor.", "W/m**2", "q"),
            Output(
                "conductance",
                "Heat loss coefficient of the building, the load over the temperature difference.",
                "W/K",
                "UA",
            ),
            Output("infiltration_flow", "Air that leaks in.", "m**3/h", "V_i"),
            Output(
                "balance_temperature",
                (
                    "Outdoor temperature at which the load becomes zero. It equals the room temperature, because no "
                    "inside heat is counted."
                ),
                "degC",
                "t_b",
            ),
        ),
        formulas=(
            "Q_f = Σ U·A·f·(t_i − t_o)",
            "V_i = ACH·V/1 h, when the air changes are given",
            "Q_s,inf = (ρ·V/3600)·c_p·(t_i − t_o)·1000",
            "Q_l,inf = (ρ·V/3600)·h_fg·(W_i − W_o)·1000",
            "Q = Q_f + Q_s,inf + Q_l,inf + Q_s,vent + Q_l,vent",
            "Q_d = k·Q",
        ),
        assumptions=(
            "Steady state: the walls store no heat and the design temperature holds long enough.",
            "The heat of people, lights and machines is left out, as the lecture says for heating.",
            "The air that leaks in leaves at room temperature and at room humidity.",
        ),
        limitations=(
            (
                "Because the inside heat is left out, the load and the plant that follows from it are larger than "
                "what the building really needs. The lecture says so and names it as the price of the simple method."
            ),
            (
                "The parts carry no addition for direction, wind or a tall room. For the Chinese way with those "
                "additions use mechanical/N-2001."
            ),
            (
                "The latent part is only worked out when both humidities are given. In a cold dry winter it is a "
                "heating and humidifying duty, not a loss."
            ),
            (
                "The ground is covered only through the temperature factor of its part. A floor on the ground loses "
                "heat in a way that depends on its size and shape."
            ),
        ),
        sources=(NPTEL_CLTD,),
        related=(
            "mechanical/N-2001",
            "mechanical/N-2003",
            "mechanical/N-2206",
            "mechanical/N-2110",
            "mechanical/N-1007",
        ),
        formula=_formula,
    )
)
