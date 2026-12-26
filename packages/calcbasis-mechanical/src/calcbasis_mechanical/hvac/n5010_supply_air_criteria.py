"""mechanical/N-5010 — supply air that meets every criterion."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-5010"


def _formula(v, ctx):
    swing = v["room_temperature"] - v["supply_temperature"]
    out = {"supply_difference": swing}
    ways = {}
    if v["sensible_load"] is not None:
        if swing <= 0.0:
            raise scope_error(CALC_ID, "the supply air is not colder than the room.", "It carries no sensible load.")
        ways["load_flow"] = 3600.0 * v["sensible_load"] / (v["air_density"] * v["air_heat"] * swing)
    wet = (v["moisture_load"], v["room_humidity"], v["supply_humidity"])
    if any(x is not None for x in wet):
        if any(x is None for x in wet):
            raise missing(
                CALC_ID,
                "the moisture is not fully described.",
                "Give moisture_load, room_humidity and supply_humidity together.",
            )
        lift = v["room_humidity"] - v["supply_humidity"]
        if lift <= 0.0:
            raise scope_error(CALC_ID, "the supply air is not drier than the room.", "It carries no moisture away.")
        ways["moisture_flow"] = v["moisture_load"] / (v["air_density"] * lift)
    if v["fresh_air"] is not None:
        ways["fresh_flow"] = v["fresh_air"] / (v["effectiveness"] * v["fresh_share"])
    if v["minimum_changes"] is not None:
        if v["volume"] is None:
            raise missing(CALC_ID, "the air changes need the volume.", "Give volume.")
        ways["change_flow"] = v["minimum_changes"] * v["volume"]
    pressure = v["exhaust"] + v["leakage"]
    if pressure > 0.0:
        ways["pressure_flow"] = pressure
    if not ways:
        raise missing(
            CALC_ID, "no criterion was given.", "Give at least one of the loads, the fresh air or the changes."
        )
    out.update(ways)
    design = max(ways.values())
    out["design_flow"] = design
    if "load_flow" in ways and ways["load_flow"] > 0.0:
        out["margin"] = design / ways["load_flow"]
        extra = design - ways["load_flow"]
        out["reheat"] = v["air_density"] * v["air_heat"] * extra * swing / 3600.0
        if out["margin"] > 1.5:
            ctx.warn("not_the_load", "Another criterion asks for more than half as much air again as the load does.")
    if v["volume"] is not None:
        out["design_changes"] = design / v["volume"]
    if v["fresh_air"] is not None:
        out["fresh_at_design"] = v["fresh_air"] / design
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Supply air of an all-air system: the largest of load, fresh air, air changes, moisture and pressure",
        version="1.0.0",
        summary=(
            "Air an all-air system has to deliver: the flow the sensible load asks for, the flow the moisture "
            "asks for, the fresh air, the least air changes and the air that keeps the room above its neighbours, "
            "with the largest of them."
        ),
        keywords=(
            "supply air flow criteria",
            "governing air flow",
            "minimum air changes",
            "fresh air requirement",
            "room pressurisation air",
            "all air system sizing",
            "送风量取大",
            "多准则送风量",
            "最小换气次数",
            "新风量",
            "压差风量",
            "全空气系统",
        ),
        inputs=(
            Param(
                "sensible_load",
                "Sensible cooling load of the room at the design point.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "room_temperature", "Temperature in the room.", unit="degC", symbol="t_i", hard_min=5.0, hard_max=45.0
            ),
            Param(
                "supply_temperature",
                "Temperature of the supply air.",
                unit="degC",
                symbol="t_s",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "moisture_load",
                "Water the room gives off, for the flow the moisture asks for.",
                unit="kg/h",
                symbol="W",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "room_humidity", "Humidity ratio in the room.", unit="kg/kg", symbol="W_i", hard_min=0.0, required=False
            ),
            Param(
                "supply_humidity",
                "Humidity ratio of the supply air.",
                unit="kg/kg",
                symbol="W_s",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "fresh_air",
                "Fresh air the room needs, from the people, the area or the make-up of an exhaust.",
                unit="m**3/h",
                symbol="V_o",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "fresh_share",
                "Largest share of fresh air the system can take at the design point, 1.0 for a once through system.",
                symbol="f_o",
                hard_min=0.05,
                hard_max=1.0,
                default=1.0,
                default_reason="the supply air may be all fresh",
            ),
            Param(
                "volume",
                "Volume of the room, for the least air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "minimum_changes",
                "Least air changes an hour that the room must have.",
                unit="1/h",
                symbol="n_min",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "exhaust",
                "Air that is taken out of the room on purpose.",
                unit="m**3/h",
                symbol="V_e",
                hard_min=0.0,
                default=0.0,
                default_reason="nothing is exhausted",
            ),
            Param(
                "leakage",
                "Air that has to leak out through the gaps so that the room stays above the rooms around it. Work it out with mechanical/N-3112.",
                unit="m**3/h",
                symbol="V_l",
                hard_min=0.0,
                default=0.0,
                default_reason="the room needs no overpressure",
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
                "effectiveness",
                "Ventilation effectiveness of the way the air is brought in: 1.0 for mixing, above 1 for displacement, below 1 where the air short circuits. The fresh air is divided by it.",
                symbol="E_v",
                hard_min=0.3,
                hard_max=2.0,
                default=1.0,
                default_reason="air that mixes well",
            ),
        ),
        outputs=(
            Output("load_flow", "Flow that the sensible load asks for.", "m**3/h", "L_Q"),
            Output("moisture_flow", "Flow that the moisture asks for.", "m**3/h", "L_W"),
            Output("fresh_flow", "Flow that the fresh air asks for.", "m**3/h", "L_o"),
            Output("change_flow", "Flow that the least air changes ask for.", "m**3/h", "L_n"),
            Output("pressure_flow", "Flow that the exhaust and the leaks ask for.", "m**3/h", "L_p"),
            Output("design_flow", "Flow to design for: the largest of them.", "m**3/h", "L"),
            Output("margin", "How far the design flow lies over the flow the load asks for.", "1", "k"),
            Output("design_changes", "Air changes an hour at the design flow.", "1/h", "n"),
            Output("fresh_at_design", "Share of fresh air at the design flow.", "1", "f"),
            Output(
                "supply_difference", "Temperature difference between the room and the supply air.", "delta_degC", "Δt"
            ),
            Output(
                "reheat",
                (
                    "Heat that has to be put back in when the largest flow is blown in at the supply temperature and the "
                    "room would then be overcooled."
                ),
                "kW",
                "Q_r",
            ),
        ),
        formulas=(
            "L_Q = 3600·Q_s/(ρ·c_p·(t_i − t_s))",
            "L_W = W/(ρ·(W_i − W_s))",
            "L_o = V_o/(E_v·f_o)",
            "L_n = n_min·V",
            "L_p = V_e + V_l",
            "L = max of them, k = L/L_Q",
            "Q_r = ρ·c_p·(L − L_Q)·(t_i − t_s)/3600",
        ),
        assumptions=(
            "The room is fully mixed at the design point unless the effectiveness says otherwise.",
            "The supply air leaves at the supply temperature and the supply humidity that were given.",
            "Every criterion is worked out for the same room at the same hour.",
        ),
        limitations=(
            (
                "Only the criteria that were given are compared. A criterion whose inputs are left out does not take "
                "part."
            ),
            (
                "The reheat is what it costs to blow more air than the load needs at the same supply temperature. "
                "Raising the supply temperature instead is usually cheaper, and then the flow has to be worked out "
                "again."
            ),
            (
                "The least air changes and the ventilation effectiveness come from the rules that hold for the "
                "building. They are inputs, not part of the calculation."
            ),
            (
                "Where the flow is decided by the fresh air, a dedicated outdoor air unit is often the better answer "
                "than a larger all-air system."
            ),
        ),
        sources=(
            own(
                "The largest of the criteria for the supply air",
                "Each criterion is its own definition: a sensible heat balance, a moisture balance, the fresh air over the ventilation effectiveness, the air changes and the balance of the flows. The largest of them decides. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-5001",
            "mechanical/N-1201",
            "mechanical/N-2110",
            "mechanical/N-3112",
            "mechanical/N-5209",
        ),
        formula=_formula,
    )
)
