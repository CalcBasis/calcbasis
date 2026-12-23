"""mechanical/D-4601 — water removal and regeneration heat of a desiccant dryer."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ASHRAE, DESICCANT, IF97, latent_heat, positive, scope_error, share

CALC_ID = "mechanical/D-4601"


def _formula(v, ctx):
    w1, w2 = v["inlet_humidity_ratio"], v["outlet_humidity_ratio"]
    if w2 >= w1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the air must leave the desiccant drier than it enters.",
            hint="Exchange the two humidity ratios.",
        )
    air, regeneration = v["dry_air_flow"], v["regeneration_flow"]
    t1, tr, t0 = v["inlet_temperature"], v["regeneration_temperature"], v["ambient_temperature"]
    if tr <= t0:
        raise scope_error(CALC_ID, "the regeneration air must be heated.", "Raise regeneration_temperature.")
    water = air * (w1 - w2)
    bound = v["sorption_heat"] * latent_heat(t1)  # kJ/kg set free
    carried = v["heat_carry_over"] * regeneration * 1.006 * (tr - t0)
    out_t = t1 + (water * bound + carried) / (air * (1.006 + 1.86 * w2))
    wr = v["ambient_humidity_ratio"]
    capacity = regeneration * (1.006 + 1.86 * wr)
    heat = capacity * (tr - t0)
    left = tr - (water * bound + carried) / capacity
    if left <= t0:
        raise scope_error(
            CALC_ID,
            "the regeneration air cools below the ambient temperature before it has driven out all of the water.",
            "Use more or hotter regeneration air.",
        )
    out = {
        "water_removed": water,
        "outlet_temperature": out_t,
        "regeneration_heat": heat / 3600.0,
        "heat_per_water": heat / water,
        "regeneration_outlet_temperature": left,
        "regeneration_outlet_humidity": wr + water / regeneration,
        "least_regeneration_flow": (water * bound + carried) / ((1.006 + 1.86 * wr) * (tr - t0)),
    }
    if v["working_capacity"] is not None:
        out["desiccant_mass"] = water * v["cycle_time"] / v["working_capacity"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Desiccant dehumidification and its regeneration heat",
        version="1.0.0",
        summary=(
            "Water that a desiccant wheel or bed takes from air, the rise of the air temperature, the heat of the "
            "regeneration air and the desiccant needed per cycle."
        ),
        keywords=(
            "desiccant wheel",
            "silica gel dryer",
            "rotary dehumidifier",
            "regeneration heat",
            "adsorption dehumidification",
            "转轮除湿",
            "除湿机",
            "再生热",
            "硅胶",
            "吸附除湿",
        ),
        inputs=(
            positive("dry_air_flow", "Air to be dried, as dry air.", "kg/h", "G"),
            Param(
                "inlet_temperature",
                "Temperature of that air.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=100.0,
            ),
            Param(
                "inlet_humidity_ratio",
                "Water in it, kg per kg of dry air.",
                unit="1",
                symbol="W_1",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "outlet_humidity_ratio",
                "Water left behind the desiccant, from the data of the maker.",
                unit="1",
                symbol="W_2",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("regeneration_flow", "Regeneration air, as dry air.", "kg/h", "G_r"),
            Param(
                "regeneration_temperature",
                "Temperature of the heated regeneration air.",
                unit="degC",
                symbol="t_r",
                hard_min=0.01,
                hard_max=400.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature of this air before the heater.",
                unit="degC",
                symbol="t_0",
                hard_min=-40.0,
                hard_max=300.0,
            ),
            Param("ambient_humidity_ratio", "Water in this air.", unit="1", symbol="W_0", hard_min=0.0, hard_max=1.0),
            positive(
                "sorption_heat",
                "Heat of sorption over the latent heat of water.",
                "1",
                "f_s",
                required=False,
                default=1.0,
                default_reason="heat of condensation only",
                hard_max=5.0,
            ),
            share(
                "heat_carry_over",
                "Share of the regeneration heat that the desiccant carries into the dried air.",
                "y_h",
                required=False,
                default=0.0,
                default_reason="not counted",
            ),
            positive(
                "working_capacity",
                "Water taken up per kg of desiccant in one cycle.",
                "1",
                "X_d",
                required=False,
                hard_max=5.0,
            ),
            positive(
                "cycle_time",
                "Time that a bed adsorbs before it is regenerated.",
                "hour",
                "t_z",
                required=False,
                default=1.0,
                default_reason="one hour, only used for the mass of a bed",
            ),
        ),
        outputs=(
            Output("water_removed", "Water taken from the air.", "kg/h", "m_v"),
            Output("outlet_temperature", "Temperature of the dried air.", "degC", "t_2"),
            Output("regeneration_heat", "Heat for the regeneration air.", "kW", "Q_r"),
            Output("heat_per_water", "Regeneration heat per kg of water.", "kJ/kg", "e_r"),
            Output(
                "regeneration_outlet_temperature", "Temperature of the regeneration air that leaves.", "degC", "t_3"
            ),
            Output("regeneration_outlet_humidity", "Water in it.", "1", "W_3"),
            Output(
                "least_regeneration_flow",
                "Regeneration air that would leave with the ambient temperature.",
                "kg/h",
                "G_m",
            ),
            Output("desiccant_mass", "Desiccant in one bed.", "kg", "m_b"),
        ),
        formulas=(
            "m_v = G·(W_1 − W_2)",
            "G·(1.006 + 1.86·W_2)·(t_2 − t_1) = m_v·f_s·r(t_1) + y_h·1.006·G_r·(t_r − t_0)",
            "Q_r = G_r·(1.006 + 1.86·W_0)·(t_r − t_0)/3600, e_r = 3600·Q_r/m_v",
            "t_3 = t_r − [m_v·f_s·r(t_1) + y_h·1.006·G_r·(t_r − t_0)]/[G_r·(1.006 + 1.86·W_0)], W_3 = W_0 + m_v/G_r",
            "G_m = G_r·(t_r − t_3)/(t_r − t_0)",
            "m_b = m_v·t_z/X_d",
        ),
        assumptions=(
            ("Steady operation: the water taken up equals the water driven out."),
            ("No leakage between the two air streams."),
        ),
        limitations=(
            ("The humidity behind the desiccant comes from the maker; it is not calculated here."),
            ("Real wheels need more regeneration air than the least amount, because the hot front breaks through."),
        ),
        sources=(
            DESICCANT,
            ASHRAE,
            IF97,
        ),
        related=(
            "mechanical/D-1009",
            "mechanical/D-4106",
            "mechanical/S-6304",
            "mechanical/D-1001",
        ),
        formula=_formula,
    )
)
