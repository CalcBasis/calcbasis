"""mechanical/D-3003 — yield of a crystallizer cooled by its own evaporation."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IF97, latent_heat, one_of, positive, scope_error, share

CALC_ID = "mechanical/D-3003"

WATER_MOLAR_MASS = 18.015


def _formula(v, ctx):
    feed, s, end = v["feed_mass"], v["solubility"], v["final_temperature"]
    if end > v["feed_temperature"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final temperature lies above that of the feed.",
            hint="The vacuum cools the solution to its boiling point.",
        )
    if one_of(CALC_ID, v, ("feed_fraction", "feed_ratio")) == "feed_fraction":
        x = v["feed_fraction"]
    else:
        x = v["feed_ratio"] / (1.0 + v["feed_ratio"])
    salt, water = feed * x, feed * (1.0 - x)
    ratio = 1.0
    if v["hydration_water"] > 0.0:
        if v["salt_molar_mass"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a hydrate needs salt_molar_mass, the molar mass without water.",
                hint="Magnesium sulfate has 120.37 g/mol.",
            )
        ratio += v["hydration_water"] * WATER_MOLAR_MASS / v["salt_molar_mass"]
    latent = latent_heat(end)
    sensible = feed * v["feed_specific_heat"] * (v["feed_temperature"] - end) / 1000.0
    left = 1.0 - s * (ratio - 1.0)
    # crystals = first + slope·W, and sensible + crystals·h_c = W·latent
    crystals = 0.0
    evaporated = sensible / latent
    dry = salt > s * (water - evaporated)
    if dry:
        if left <= 0.0:
            raise scope_error(CALC_ID, "the hydrate would bind all the water.", "Check the solubility and the hydrate.")
        first, slope = ratio * (salt - s * water) / left, ratio * s / left
        rest = latent - slope * v["crystallization_heat"]
        if rest <= 0.0:
            raise scope_error(
                CALC_ID, "the heat of crystallization would evaporate all the water.", "Check the solubility."
            )
        evaporated = (sensible + first * v["crystallization_heat"]) / rest
        crystals = first + slope * evaporated
    liquor = feed - evaporated - crystals
    if evaporated >= water or liquor <= 0.0:
        raise scope_error(CALC_ID, "no mother liquor would be left.", "Check the temperatures and the solubility.")
    if not dry:
        ctx.warn("no_crystals", "The solution is not saturated at the end: nothing crystallizes.")
    return {
        "crystal_mass": crystals,
        "water_evaporated": evaporated,
        "mother_liquor": liquor,
        "salt_yield": crystals / ratio / salt if salt > 0.0 else 0.0,
        "solids_share": crystals / (crystals + liquor),
        "evaporated_share": evaporated / feed,
        "hydrate_ratio": ratio,
        "latent_heat": latent,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum cooling crystallizer: yield and evaporation",
        version="1.0.0",
        summary=(
            "Crystals and evaporated water when a hot solution is fed into a vessel under vacuum and cools itself "
            "by boiling, from the balances of salt, water and heat solved together. Works for salts without water "
            "and for hydrates."
        ),
        keywords=(
            "vacuum crystallizer",
            "adiabatic cooling crystallization",
            "flash cooling crystallizer",
            "crystal yield",
            "evaporation by vacuum cooling",
            "hydrate",
            "真空结晶",
            "绝热冷却结晶",
            "真空冷却结晶器",
            "结晶收率",
            "自蒸发",
        ),
        inputs=(
            positive("feed_mass", "Mass of the solution. Masses can also be read as kg/h.", "kg", "F"),
            share(
                "feed_fraction",
                "Mass fraction of the salt in the feed, without water of hydration. Give this or the ratio.",
                "x_F",
                required=False,
            ),
            Param(
                "feed_ratio",
                "Salt without water of hydration in the feed, kg per kg of water.",
                unit="1",
                symbol="X_F",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=300.0
            ),
            Param(
                "final_temperature",
                "Temperature in the crystallizer, set by the vacuum.",
                unit="degC",
                symbol="t_P",
                hard_min=0.01,
                hard_max=300.0,
            ),
            Param(
                "solubility",
                "Solubility at the final temperature: salt without water of hydration, kg per kg of water.",
                unit="1",
                symbol="s",
                hard_min=0.0,
            ),
            positive("feed_specific_heat", "Specific heat of the feed.", "J/(kg*K)", "c_F"),
            Param(
                "crystallization_heat",
                "Heat set free per kg of crystals; negative if crystallizing takes up heat.",
                unit="kJ/kg",
                symbol="h_c",
                required=False,
                default=0.0,
                default_reason="no heat of crystallization given",
                hard_min=-2000.0,
                hard_max=2000.0,
            ),
            Param(
                "hydration_water",
                "Molecules of water bound in the crystal per molecule of salt.",
                unit="1",
                symbol="n_h",
                required=False,
                default=0.0,
                default_reason="crystals without water",
                hard_min=0.0,
                hard_max=30.0,
            ),
            positive(
                "salt_molar_mass",
                "Molar mass of the salt without water, needed for a hydrate.",
                "g/mol",
                "M_s",
                required=False,
            ),
        ),
        outputs=(
            Output("crystal_mass", "Crystals formed, with their bound water.", "kg", "C"),
            Output("water_evaporated", "Water that evaporates.", "kg", "W"),
            Output("mother_liquor", "Saturated solution left.", "kg", "L"),
            Output("salt_yield", "Share of the salt that crystallizes.", "1", "y"),
            Output("solids_share", "Mass share of crystals in the slurry.", "1", "x_c"),
            Output("evaporated_share", "Water evaporated over the feed.", "1", "f_W"),
            Output("hydrate_ratio", "Mass of the crystal over that of its salt.", "1", "R_h"),
            Output("latent_heat", "Latent heat at the final temperature.", "kJ/kg", "r"),
        ),
        formulas=(
            "m_s = F·x_F, x_F = X_F/(1 + X_F), R_h = 1 + 18.015·n_h/M_s",
            "C = R_h·[m_s − s·(F − m_s − W)]/[1 − s·(R_h − 1)]",
            "F·c_F·(t_F − t_P)/1000 + C·h_c = W·r(t_P)",
            "L = F − W − C, y = C/(R_h·m_s)",
            "x_c = C/(C + L), f_W = W/F",
        ),
        assumptions=(
            ("The vessel exchanges no heat with its surroundings, and its stirrer adds none."),
            (
                "The mother liquor is saturated at the end; the vapour has the latent heat of water at the final "
                "temperature."
            ),
        ),
        limitations=(
            (
                "The pressure for a given temperature is lower than for water because of the boiling point rise, "
                "see mechanical/D-1204."
            ),
            ("A real batch stays somewhat supersaturated, so it yields a little less."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3301",
        ),
        formula=_formula,
    )
)
