"""mechanical/U-8108 — emergency cooling with cold liquid."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, nonnegative, one_of, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-8108"


def _formula(v, ctx):
    hot = v["mass"] * v["specific_heat"] + v["vessel_heat"]
    c2, t1, t2 = v["quench_specific_heat"], v["temperature"], v["quench_temperature"]
    if t2 >= t1:
        raise scope_error(CALC_ID, "the liquid is not colder than the content.", "Check quench_temperature.")
    boil = 0.0
    if v["evaporated_share"] > 0.0:
        if v["evaporation_heat"] is None:
            raise missing(CALC_ID, "boiling needs the heat of evaporation.", "Give evaporation_heat.")
        boil = v["evaporated_share"] * v["evaporation_heat"]
    if one_of(CALC_ID, v, ("quench_mass", "wanted_temperature")) == "quench_mass":
        mass = v["quench_mass"]
        mixed = (hot * t1 + mass * c2 * t2 + v["reaction_heat"] - mass * boil) / (hot + mass * c2)
        if mixed < t2:
            raise scope_error(CALC_ID, "there is not enough heat to boil off this share.", "Lower evaporated_share.")
    else:
        mixed = v["wanted_temperature"]
        if not t2 < mixed < t1:
            raise scope_error(CALC_ID, "the wanted temperature must lie between both.", "Check wanted_temperature.")
        mass = (hot * (t1 - mixed) + v["reaction_heat"]) / (c2 * (mixed - t2) + boil)
    out = {
        "mixture_temperature": mixed,
        "drop": t1 - mixed,
        "quench_result": mass,
        "quench_volume": mass / v["quench_density"],
        "mass_ratio": mass / v["mass"],
    }
    if v["density"] is not None:
        out["filled_volume"] = v["mass"] / v["density"] + mass * (1.0 - v["evaporated_share"]) / v["quench_density"]
    if mixed > t1:
        ctx.warn("still_hotter", "The reaction heats the content more than the liquid cools it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Emergency quench: cold liquid needed and temperature after mixing",
        version="1.0.0",
        summary=(
            "Temperature of a hot reactor content after cold liquid is added, or after it is dumped into a cold "
            "liquid, the amount of liquid for a wanted temperature, part of it boiling off if wanted, and the "
            "filled volume."
        ),
        keywords=(
            "quench",
            "emergency cooling reactor",
            "cold dump",
            "mixing temperature",
            "quench water amount",
            "runaway stop",
            "紧急冷却",
            "淬冷",
            "倒料",
            "加冷水降温",
            "混合温度",
            "急冷液量",
        ),
        inputs=(
            positive("mass", "Mass of the hot content.", "kg", "m_1"),
            positive("specific_heat", "Specific heat capacity of the content.", "kJ/(kg*K)", "c_1"),
            temperature("temperature", "Temperature of the content.", "t_1"),
            nonnegative(
                "vessel_heat",
                "Heat capacity of the vessel parts that cool down too.",
                "kJ/K",
                "C_v",
                required=False,
                default=0.0,
                default_reason="left out",
            ),
            nonnegative(
                "reaction_heat",
                "Heat still released by the reaction until it stops.",
                "kJ",
                "Q_r",
                required=False,
                default=0.0,
                default_reason="the reaction stops at once",
            ),
            temperature("quench_temperature", "Temperature of the cold liquid.", "t_2"),
            positive(
                "quench_specific_heat",
                "Specific heat capacity of the cold liquid.",
                "kJ/(kg*K)",
                "c_2",
                required=False,
                default=4.18,
                default_reason="water",
            ),
            positive(
                "quench_mass",
                "Mass of the cold liquid. Give this or the wanted temperature.",
                "kg",
                "m_2",
                required=False,
            ),
            temperature("wanted_temperature", "Wanted temperature after mixing.", "t_w", required=False),
            Param(
                "evaporated_share",
                "Share of the cold liquid that boils off and leaves.",
                unit="1",
                symbol="x_v",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
                default=0.0,
                default_reason="nothing boils",
            ),
            positive("evaporation_heat", "Heat of evaporation of the cold liquid.", "kJ/kg", "r_v", required=False),
            positive("density", "Density of the content.", "kg/m**3", "ρ_1", required=False),
            positive(
                "quench_density",
                "Density of the cold liquid.",
                "kg/m**3",
                "ρ_2",
                required=False,
                default=1000.0,
                default_reason="water",
            ),
        ),
        outputs=(
            Output("mixture_temperature", "Temperature after mixing.", "degC", "t_x"),
            Output("drop", "Drop of the temperature.", "delta_degC", "Δ t"),
            Output("quench_result", "Mass of the cold liquid.", "kg", "m_q"),
            Output("quench_volume", "Volume of the cold liquid.", "m**3", "V_q"),
            Output("filled_volume", "Volume of content and cold liquid together.", "m**3", "V_f"),
            Output("mass_ratio", "Cold liquid over content.", "1", "r_q"),
        ),
        formulas=(
            "t_x = [(m_1·c_1 + C_v)·t_1 + m_q·c_2·t_2 + Q_r − x_v·m_q·r_v]/(m_1·c_1 + C_v + m_q·c_2)",
            "m_q = [(m_1·c_1 + C_v)·(t_1 − t_w) + Q_r]/[c_2·(t_w − t_2) + x_v·r_v]",
            "V_q = m_q/ρ_2, V_f = m_1/ρ_1 + (1 − x_v)·V_q",
        ),
        assumptions=(
            (
                "Ideal mixing, no heat of mixing or dilution, the volumes add up. The vapour leaves at the "
                "temperature of the mixture."
            ),
        ),
        limitations=(
            "Do not add a liquid that reacts with the content or boils violently at its temperature.",
            "The vessel needs the free volume and, if the liquid boils, a vent.",
            ("Dumping into a cold vessel is the same balance: take the liquid in the dump tank as the cold liquid."),
        ),
        sources=(
            own(
                "Heat balance of mixing",
                "Heat given off by the content and the reaction equals the heat taken up by the cold liquid; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-8107",
            "mechanical/U-8002",
            "mechanical/U-1106",
        ),
        formula=_formula,
    )
)
